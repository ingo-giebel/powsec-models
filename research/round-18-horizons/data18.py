#!/usr/bin/env python3
"""Round 18: causal multi-asset data loader, 5-min bar-volume-weighted proxy,
multi-tier macro features, causal multi-scale window compression, multi-horizon
endpoint and path-excursion targets, unified step-local prefix-invariant fee and
wealth ledger, and overlap-aware statistical inference.

Data root resolution (zero hardcoded machine/home paths):
  1. Explicit --data-root CLI argument
  2. Environment variable POWSEC_DATA_ROOT
  3. Clean zero-data startup check via --check
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import warnings
from pathlib import Path
from typing import Any

for _env_var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd
from scipy.stats import rankdata

ASSETS = ("BTC", "MSCI", "TBILL")
COST = np.array([0.0020, 0.0005, 0.0002], dtype=np.float64)
FEE_MULTIPLIERS = (0.0, 1.0, 2.5, 5.0)
START_CAPITAL = 100_000.0
BASE_SEED = 20261227
SEEDS = tuple(range(9))

WINDOWS = (5, 21, 63, 126, 252, 504, 756)
HORIZONS = (1, 5, 21, 63, 126, 252)
SIX_COINS = ("btc", "eth", "ltc", "xrp", "bch", "xlm")

CORE_MACRO_COLS = (
    "RISK.stress",
    "RISK.stress21",
    "RISK.credit",
    "RISK.term",
    "RATES.dollar",
    "RATES.slope",
)

# Exact backward non-overlapping causal bucket partitions summing strictly to W
# Ordered from most-recent (adjacent to t) to oldest; reversed during tensor assembly
# so token index -1 is always current session t.
WINDOW_BUCKETS_RECENT_FIRST: dict[int, tuple[int, ...]] = {
    5: (1, 1, 1, 1, 1),
    21: (1,) * 7 + (2,) * 7,
    63: (1,) * 6 + (3,) * 7 + (6,) * 6,
    126: (1,) * 6 + (5,) * 6 + (10,) * 5 + (20,) * 2,
    252: (1,) * 6 + (5,) * 6 + (21,) * 5 + (37,) * 3,
    504: (1,) * 6 + (5,) * 6 + (21,) * 6 + (85, 85, 86, 86),
    756: (1,) * 6 + (5,) * 6 + (21,) * 6 + (118, 118, 118, 120, 120),
}


def resolve_data_root(cli_root: str | None = None) -> Path:
    """Resolve read-only cached research data directory from CLI or POWSEC_DATA_ROOT."""
    raw = (cli_root or os.environ.get("POWSEC_DATA_ROOT", "")).strip()
    if not raw:
        raise RuntimeError(
            "Data root is not configured. Pass --data-root <path> or set POWSEC_DATA_ROOT."
        )
    root = Path(raw).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Configured data root does not exist: {root}")
    return root


def idx_of(index: pd.DatetimeIndex, date_str: str, side: str = "left") -> int:
    pos = int(np.searchsorted(index.values, np.datetime64(date_str), side=side))
    return pos - (1 if side == "right" else 0)


# ---------------------------------------------------------------------------
# 1. Unified Step-Local Prefix-Invariant Fee & Wealth Ledger (Round 17 Audit Fix)
# ---------------------------------------------------------------------------

def pos_to_weights(pos: np.ndarray, n_assets: int = 3) -> np.ndarray:
    """Convert discrete asset indices {0..n_assets-1} to one-hot weight matrix [T, n_assets]."""
    pos_i = np.asarray(pos, dtype=np.int64)
    W = np.zeros((len(pos_i), n_assets), dtype=np.float64)
    W[np.arange(len(pos_i)), pos_i] = 1.0
    return W


def project_simplex(W: np.ndarray) -> np.ndarray:
    """Project rows onto the probability simplex Delta^{A-1}."""
    arr = np.asarray(W, dtype=np.float64)
    arr = np.maximum(arr, 0.0)
    s = arr.sum(axis=-1, keepdims=True)
    uniform = np.full_like(arr, 1.0 / arr.shape[-1])
    return np.where(s > 1e-12, arr / np.maximum(s, 1e-12), uniform)


def wealth_ledger(
    W_target: np.ndarray,
    R: np.ndarray,
    cost: np.ndarray = COST,
    capital: float = START_CAPITAL,
    rebal_mask: np.ndarray | None = None,
    hold_tol: float = 1e-12,
) -> dict[str, Any]:
    """Unified step-local self-financing portfolio wealth and turnover ledger.

    NEVER inspects future rows of W_target or branches on whole-array discreteness.
    At step t >= 1:
      - Computes drifted weights w_drift = held / sum(held) from end of step t-1.
      - If rebal_mask[t] is False (explicit HOLD) or one-way distance <= hold_tol,
        drifting asset units are kept unchanged at 0.0 fee and 0.0 turnover.
      - Otherwise charges step-local turnover fee sum_a cost[a] * |w_t[a] - w_drift[a]|
        and allocates post-fee equity V_t * max(1 - fee_t, 0) across w_t.
    """
    W = np.asarray(W_target, dtype=np.float64)
    if W.ndim == 1:
        W = pos_to_weights(W, n_assets=R.shape[1])
    W = project_simplex(W)
    R_arr = np.asarray(R, dtype=np.float64)
    cost_arr = np.asarray(cost, dtype=np.float64)
    T, A = W.shape
    if R_arr.shape != (T, A):
        raise ValueError(f"Shape mismatch: W={W.shape} vs R={R_arr.shape}")

    if rebal_mask is not None:
        rmask = np.asarray(rebal_mask, dtype=bool)
        if rmask.shape != (T,):
            raise ValueError(f"rebal_mask shape {rmask.shape} != ({T},)")
    else:
        rmask = None

    wealth = np.empty(T + 1, dtype=np.float64)
    realized_w = np.empty((T, A), dtype=np.float64)
    fees = np.zeros(T, dtype=np.float64)

    wealth[0] = float(capital)
    if T == 0:
        return {
            "wealth": wealth,
            "realized_weights": realized_w,
            "fees": fees,
            "ann_turnover": 0.0,
            "trades": 0,
        }

    # Initial entry at t = 0 from starting cash
    fee0 = float(np.dot(cost_arr, W[0]))
    fees[0] = fee0
    v0_after = float(capital) * max(1.0 - fee0, 0.0)
    held = v0_after * W[0]
    realized_w[0] = W[0]
    held = held * (1.0 + R_arr[0])
    wealth[1] = float(held.sum())

    total_oneway_turnover = 0.0
    trades = 0

    for t in range(1, T):
        v = float(held.sum())
        if v <= 0.0:
            realized_w[t] = W[t]
            wealth[t + 1] = 0.0
            continue
        w_drift = held / v
        do_hold = (rmask is not None) and (not bool(rmask[t]))
        if do_hold:
            realized_w[t] = w_drift
        else:
            diff = np.abs(W[t] - w_drift)
            oneway = 0.5 * float(diff.sum())
            if oneway <= hold_tol:
                realized_w[t] = w_drift
            else:
                fee_t = float(np.dot(cost_arr, diff))
                fees[t] = fee_t
                v_after = v * max(1.0 - fee_t, 0.0)
                held = v_after * W[t]
                realized_w[t] = W[t]
                total_oneway_turnover += oneway
                if oneway > 1e-4:
                    trades += 1
        held = held * (1.0 + R_arr[t])
        wealth[t + 1] = float(held.sum())

    years = max(T / 252.0, 1e-9)
    return {
        "wealth": wealth,
        "realized_weights": realized_w,
        "fees": fees,
        "ann_turnover": float(total_oneway_turnover / years),
        "trades": int(trades),
    }


def wealth_ledger_batch_terminal(
    W_batch: np.ndarray,
    R: np.ndarray,
    cost: np.ndarray = COST,
    capital: float = START_CAPITAL,
    rebal_mask_batch: np.ndarray | None = None,
    hold_tol: float = 1e-12,
) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized batch version of wealth_ledger returning (terminal_wealth [B], max_dd [B]).

    Executes the exact same step-local prefix-invariant equation across B paths simultaneously
    for fast circular-shift and 10,000-chimpanzee permutation benchmarks.
    """
    B, T, A = W_batch.shape
    cost_row = np.asarray(cost, dtype=np.float64).reshape(1, A)
    R_arr = np.asarray(R, dtype=np.float64)

    fee0 = (W_batch[:, 0, :] * cost_row).sum(axis=1, keepdims=True)
    held = (float(capital) * np.maximum(1.0 - fee0, 0.0)) * W_batch[:, 0, :]
    peak = np.full(B, float(capital), dtype=np.float64)
    held = held * (1.0 + R_arr[0].reshape(1, A))
    v = held.sum(axis=1)
    peak = np.maximum(peak, v)
    min_dd = np.minimum(0.0, v / np.maximum(peak, 1e-12) - 1.0)

    for t in range(1, T):
        v_col = v.reshape(B, 1)
        safe_v = np.where(v_col > 0.0, v_col, 1.0)
        w_drift = np.where(v_col > 0.0, held / safe_v, W_batch[:, t, :])
        wt = W_batch[:, t, :]
        diff = np.abs(wt - w_drift)
        oneway = 0.5 * diff.sum(axis=1)
        active = (v > 0.0) & (oneway > hold_tol)
        if rebal_mask_batch is not None:
            active = active & rebal_mask_batch[:, t]
        if np.any(active):
            fee_t = (diff * cost_row).sum(axis=1)
            v_after = v * np.maximum(1.0 - fee_t, 0.0)
            held = np.where(active.reshape(B, 1), v_after.reshape(B, 1) * wt, held)
        held = held * (1.0 + R_arr[t].reshape(1, A))
        v = held.sum(axis=1)
        peak = np.maximum(peak, v)
        dd_t = np.where(peak > 0.0, v / peak - 1.0, -1.0)
        min_dd = np.minimum(min_dd, dd_t)

    return v, min_dd


# ---------------------------------------------------------------------------
# 2. Honest 5-Minute OHLCV Bar-Volume-Weighted Proxy & Return Decomposition
# ---------------------------------------------------------------------------

def bar_volume_weighted_proxy(
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    volume: np.ndarray,
) -> tuple[float, int]:
    """Compute 5-min OHLCV bar-volume-weighted typical-price proxy over a bar slice.

    Explicitly named a bar-volume-weighted proxy:
      P_vw_proxy = sum_k(typical_price_k * vol_k) / sum_k(vol_k),
    where typical_price_k = (high_k + low_k + close_k) / 3.0.
    Falls back cleanly to equal-weighted mean(typical_price_k) when sum(vol_k) <= 0.
    """
    h = np.asarray(high, dtype=np.float64)
    l = np.asarray(low, dtype=np.float64)
    c = np.asarray(close, dtype=np.float64)
    v = np.maximum(np.asarray(volume, dtype=np.float64), 0.0)
    tp = (h + l + c) / 3.0
    zero_bars = int(np.sum(v <= 0.0))
    v_sum = float(np.sum(v))
    if len(tp) == 0:
        return float("nan"), 0
    if v_sum <= 0.0:
        return float(np.mean(tp)), zero_bars
    return float(np.dot(tp, v) / v_sum), zero_bars


def decompose_overnight_intraday(
    prev_close: np.ndarray | float,
    open_px: np.ndarray | float,
    close_px: np.ndarray | float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Multiplicative decomposition (1 + r_overnight)(1 + r_intraday) = 1 + r_cc."""
    pc = np.asarray(prev_close, dtype=np.float64)
    op = np.asarray(open_px, dtype=np.float64)
    cl = np.asarray(close_px, dtype=np.float64)
    r_on = op / pc - 1.0
    r_intra = cl / op - 1.0
    r_cc = cl / pc - 1.0
    return r_on, r_intra, r_cc


def ny_session_utc_timestamps(cal: pd.DatetimeIndex, hour: int, minute: int = 0) -> np.ndarray:
    """Convert (cal + hour:minute) in America/New_York to UTC epoch seconds (unit-safe across pandas 2/3)."""
    ny = (cal + pd.Timedelta(hours=hour, minutes=minute)).tz_localize("America/New_York")
    return ny.tz_convert("UTC").as_unit("s").asi8.astype(np.int64)


def build_btc_5min_session_table(
    z5_path_or_dict: Path | dict[str, np.ndarray],
    cal: pd.DatetimeIndex,
    fallback_close: np.ndarray,
    cut_date: str | None = None,
) -> dict[str, Any]:
    """Aggregate 1.575M 5-minute BTC OHLCV bars strictly within [16:00 NY_{t-1}, 16:00 NY_t).

    Guarantees:
      - Zero evening bars at or after 16:00 America/New_York on cal[t] ever enter session t.
      - Morning proxy [09:30 NY_t, 12:00 NY_t) excludes all bars >= 12:00 NY_t.
      - If cut_date is set, raw 5-min bars after 16:00 NY on cut_date are dropped first.
    """
    z5 = np.load(z5_path_or_dict) if isinstance(z5_path_or_dict, Path) else z5_path_or_dict
    ts = np.asarray(z5["ts"], dtype=np.int64)
    op = np.asarray(z5["open"], dtype=np.float64)
    hi = np.asarray(z5["high"], dtype=np.float64)
    lo = np.asarray(z5["low"], dtype=np.float64)
    cl = np.asarray(z5["close"], dtype=np.float64)
    vo = np.maximum(np.asarray(z5["volume"], dtype=np.float64), 0.0)

    if cut_date is not None:
        cut_ts = int(
            (pd.Timestamp(cut_date) + pd.Timedelta(hours=16))
            .tz_localize("America/New_York")
            .tz_convert("UTC")
            .timestamp()
        )
        keep = ts < cut_ts
        ts, op, hi, lo, cl, vo = ts[keep], op[keep], hi[keep], lo[keep], cl[keep], vo[keep]

    total_bars = int(len(ts))
    expected_grid = int((ts[-1] - ts[0]) // 300 + 1) if total_bars > 0 else 0
    missing_grid = max(0, expected_grid - total_bars)
    zero_vol_bars = int(np.sum(vo <= 0.0))
    nan_bars = int(np.sum(~np.isfinite(cl) | ~np.isfinite(vo)))

    n = len(cal)
    t_close = ny_session_utc_timestamps(cal, 16, 0)
    t_open = ny_session_utc_timestamps(cal, 9, 30)
    t_noon = ny_session_utc_timestamps(cal, 12, 0)

    # Bar [ts_k, ts_k+300) belongs to session j where t_close[j-1] <= ts_k < t_close[j]
    sess_idx = np.searchsorted(t_close, ts, side="right")
    in_range = (sess_idx > 0) & (sess_idx < n) & (ts >= t_close[0] - 86400 * 4)
    # Include session 0 if any bars fall in [t_close[0]-86400, t_close[0])
    in_range0 = (sess_idx == 0) & (ts >= t_close[0] - 86400)
    use = in_range | in_range0

    s_use = sess_idx[use]
    ts_u, op_u, hi_u, lo_u, cl_u, vo_u = ts[use], op[use], hi[use], lo[use], cl[use], vo[use]
    tp_u = (hi_u + lo_u + cl_u) / 3.0

    bar_counts = np.bincount(s_use, minlength=n)
    vol_sum = np.bincount(s_use, weights=vo_u, minlength=n)
    tp_vol_sum = np.bincount(s_use, weights=tp_u * vo_u, minlength=n)
    tp_mean_sum = np.bincount(s_use, weights=tp_u, minlength=n)

    has_bars = bar_counts > 0
    zero_vol_sessions = int(np.sum(has_bars & (vol_sum <= 0.0)))

    vw_full = np.asarray(fallback_close, dtype=np.float64).copy()
    pos_v = has_bars & (vol_sum > 0.0)
    zero_v = has_bars & (vol_sum <= 0.0)
    vw_full[pos_v] = tp_vol_sum[pos_v] / vol_sum[pos_v]
    vw_full[zero_v] = tp_mean_sum[zero_v] / bar_counts[zero_v]

    # Regular trading hours [09:30 NY_j, 16:00 NY_j) and morning [09:30 NY_j, 12:00 NY_j)
    is_rth = ts_u >= t_open[s_use]
    is_morn = is_rth & (ts_u < t_noon[s_use])

    def _agg_sub(mask: np.ndarray, fb: np.ndarray) -> np.ndarray:
        sj = s_use[mask]
        tpj = tp_u[mask]
        voj = vo_u[mask]
        cnt = np.bincount(sj, minlength=n)
        vs = np.bincount(sj, weights=voj, minlength=n)
        tvs = np.bincount(sj, weights=tpj * voj, minlength=n)
        tms = np.bincount(sj, weights=tpj, minlength=n)
        out = fb.copy()
        pv = (cnt > 0) & (vs > 0.0)
        zv = (cnt > 0) & (vs <= 0.0)
        out[pv] = tvs[pv] / vs[pv]
        out[zv] = tms[zv] / cnt[zv]
        return out

    vw_rth = _agg_sub(is_rth, vw_full)
    vw_morning = _agg_sub(is_morn, vw_full)

    # Exact 09:30 NY open and 16:00 NY close (15:55..16:00 bar close) per session
    close_1600 = np.asarray(fallback_close, dtype=np.float64).copy()
    open_0930 = close_1600.copy()

    # Since ts_u is sorted ascending, last index per session gives 15:55 NY bar close
    if len(s_use) > 0:
        last_pos = np.flatnonzero(np.r_[s_use[1:] != s_use[:-1], True])
        close_1600[s_use[last_pos]] = cl_u[last_pos]

    if np.any(is_rth):
        s_rth = s_use[is_rth]
        op_rth = op_u[is_rth]
        first_rth = np.flatnonzero(np.r_[True, s_rth[1:] != s_rth[:-1]])
        open_0930[s_rth[first_rth]] = op_rth[first_rth]

    return {
        "vw_proxy_full": vw_full,
        "vw_proxy_rth": vw_rth,
        "vw_proxy_morning": vw_morning,
        "open_0930": open_0930,
        "close_1600": close_1600,
        "vol_session": vol_sum,
        "bar_counts": bar_counts,
        "audit": {
            "total_5m_bars": total_bars,
            "expected_grid_bars": expected_grid,
            "missing_grid_bars": missing_grid,
            "nan_bars": nan_bars,
            "zero_vol_bars": zero_vol_bars,
            "zero_vol_bar_fraction": float(zero_vol_bars / max(total_bars, 1)),
            "sessions_with_5m_bars": int(has_bars.sum()),
            "zero_vol_sessions": zero_vol_sessions,
        },
    }


def load_yahoo_ohlcv(
    json_path: Path,
    cal: pd.DatetimeIndex,
    fallback_close: np.ndarray | None = None,
    cut_date: str | None = None,
) -> dict[str, np.ndarray]:
    """Load dividend/split-adjusted Yahoo daily OHLCV aligned to cal without look-ahead."""
    res = json.loads(json_path.read_text(encoding="utf-8"))["chart"]["result"][0]
    ts = res["timestamp"]
    dts = (
        pd.to_datetime(ts, unit="s", utc=True)
        .tz_convert("America/New_York")
        .normalize()
        .tz_localize(None)
    )
    q = res["indicators"]["quote"][0]
    df = pd.DataFrame(
        {
            "open": pd.to_numeric(q["open"], errors="coerce"),
            "high": pd.to_numeric(q["high"], errors="coerce"),
            "low": pd.to_numeric(q["low"], errors="coerce"),
            "close": pd.to_numeric(q["close"], errors="coerce"),
            "volume": np.nan_to_num(pd.to_numeric(q["volume"], errors="coerce"), nan=0.0),
        },
        index=dts,
    )
    adj_list = res["indicators"].get("adjclose", [])
    if adj_list and "adjclose" in adj_list[0]:
        adj = pd.to_numeric(adj_list[0]["adjclose"], errors="coerce")
        ratio = np.where((df["close"] > 0) & np.isfinite(adj), adj / df["close"], 1.0)
        for col in ("open", "high", "low", "close"):
            df[col] = df[col] * ratio

    df = df[~df.index.duplicated(keep="last")].sort_index()
    if cut_date is not None:
        df = df.loc[: pd.Timestamp(cut_date)]

    # Forward-fill internal Yahoo null-quote sessions on the series' own unit scale BEFORE
    # reindexing or applying any external fallback_close (prevents index vs ETF unit seams).
    for col in ("open", "high", "low", "close"):
        df[col] = df[col].ffill().bfill()

    sub = df.reindex(cal, method="ffill")
    if fallback_close is not None and sub["close"].isna().any():
        fb = pd.Series(fallback_close, index=cal)
        first_valid = sub["close"].first_valid_index()
        scale = (
            float(sub.loc[first_valid, "close"] / fb.loc[first_valid])
            if (first_valid is not None and fb.loc[first_valid] > 0)
            else 1.0
        )
        for col in ("open", "high", "low", "close"):
            sub[col] = sub[col].fillna(fb * scale)
    else:
        for col in ("open", "high", "low", "close"):
            sub[col] = sub[col].ffill().bfill()

    op = sub["open"].values.astype(np.float64)
    hi = sub["high"].values.astype(np.float64)
    lo = sub["low"].values.astype(np.float64)
    cl = sub["close"].values.astype(np.float64)
    vo = np.maximum(sub["volume"].fillna(0.0).values.astype(np.float64), 0.0)
    tp = (hi + lo + cl) / 3.0
    return {"open": op, "high": hi, "low": lo, "close": cl, "typical": tp, "volume": vo}


# ---------------------------------------------------------------------------
# 3. Six-Coin Causal Crypto Basket (BTC, ETH, LTC, XRP, BCH, XLM)
# ---------------------------------------------------------------------------

def load_six_coin_panel(
    data_root: Path,
    cal: pd.DatetimeIndex,
    btc_close_ref: np.ndarray,
    cut_date: str | None = None,
) -> dict[str, Any]:
    """Load 16:00 NY synchronized prices and causal equal-weight basket across 6 coins."""
    n = len(cal)
    need_utc = ny_session_utc_timestamps(cal, 16, 0) - 3600
    cut_ts = (
        int(
            (pd.Timestamp(cut_date) + pd.Timedelta(hours=16))
            .tz_localize("America/New_York")
            .tz_convert("UTC")
            .timestamp()
        )
        if cut_date is not None
        else None
    )

    prices = pd.DataFrame(index=cal)
    volumes = pd.DataFrame(index=cal)
    prices["btc"] = np.asarray(btc_close_ref, dtype=np.float64)

    for coin in SIX_COINS:
        z_path = data_root / "round4" / "shared-data" / f"{coin}-1h.npz"
        z = np.load(z_path)
        ts = np.asarray(z["ts"], dtype=np.int64)
        cl = np.asarray(z["close"], dtype=np.float64)
        vo = np.maximum(np.asarray(z["volume"], dtype=np.float64), 0.0)
        if cut_ts is not None:
            m_cut = ts < cut_ts
            ts, cl, vo = ts[m_cut], cl[m_cut], vo[m_cut]

        # Deduplicate and sort
        order = np.argsort(ts)
        ts, cl, vo = ts[order], cl[order], vo[order]
        uniq = np.r_[True, ts[1:] != ts[:-1]]
        ts, cl, vo = ts[uniq], cl[uniq], vo[uniq]

        pos = np.searchsorted(ts, need_utc, side="right") - 1
        valid = (pos >= 0) & ((need_utc - ts[np.maximum(pos, 0)]) <= 3 * 86400)
        px = np.where(valid, cl[np.maximum(pos, 0)], np.nan)

        # Session 1h volume sum strictly before 16:00 NY
        t_close = ny_session_utc_timestamps(cal, 16, 0)
        s_idx = np.searchsorted(t_close, ts, side="right")
        ok_s = s_idx < n
        v_day = np.bincount(s_idx[ok_s], weights=vo[ok_s], minlength=n)
        volumes[coin] = v_day

        # Pre-2017 Coin Metrics fallback (shifted +1d for causal availability, matching m7.py)
        cm_path = data_root / "round7" / "data" / f"cm_{coin}.json"
        if coin != "btc" and cm_path.exists():
            rows = json.loads(cm_path.read_text(encoding="utf-8"))
            cm_vals = [float(x["PriceUSD"]) if x.get("PriceUSD") not in (None, "") else np.nan for x in rows]
            cm_dts = [pd.Timestamp(x["time"][:10]) + pd.Timedelta(days=1) for x in rows]
            s_cm = pd.Series(cm_vals, index=pd.DatetimeIndex(cm_dts)).dropna().sort_index()
            s_cm = s_cm[~s_cm.index.duplicated(keep="last")]
            if cut_date is not None:
                s_cm = s_cm.loc[: pd.Timestamp(cut_date)]
            s_cm_cal = s_cm.reindex(cal, method="ffill", limit=5).values
            px = np.where(np.isfinite(px), px, s_cm_cal)

        if coin != "btc":
            prices[coin] = px

    # Build strictly causal equal-weight available-coin return & synthetic price index
    # Coin c participates in return interval t -> t+1 iff it has >= 21 consecutive valid closes up to t
    px_mat = prices[list(SIX_COINS)].values.astype(np.float64)
    avail_21 = np.zeros_like(px_mat, dtype=bool)
    for j in range(len(SIX_COINS)):
        fin = np.isfinite(px_mat[:, j]) & (px_mat[:, j] > 0.0)
        streak = pd.Series(fin.astype(float)).rolling(21, min_periods=21).sum().values
        avail_21[:, j] = streak >= 21.0

    # Ensure BTC is always available from t=0 so early 2011-2012 rows are valid
    avail_21[:, 0] = True
    step_ret = px_mat[1:] / px_mat[:-1] - 1.0
    elig = avail_21[:-1] & np.isfinite(step_ret)
    counts = np.maximum(elig.sum(axis=1), 1)
    basket_ret = np.where(elig, step_ret, 0.0).sum(axis=1) / counts
    basket_px = 100.0 * np.r_[1.0, np.cumprod(1.0 + basket_ret)]

    return {
        "prices": prices,
        "volumes": volumes,
        "avail_mask": avail_21,
        "active_coin_counts": counts,
        "basket_ret": basket_ret,
        "basket_price": basket_px,
    }


# ---------------------------------------------------------------------------
# 4. Prior-Round Benchmark Forecasts (for JOINT_OR_ALARM Comparator Parity)
# ---------------------------------------------------------------------------

def ewma_swing(log_price: pd.Series, horizon: int = 21) -> np.ndarray:
    d = log_price.diff()
    return ((d.pow(2).ewm(halflife=30, min_periods=60).mean() * horizon) ** 0.5).values


def causal_stress_ridge(p: pd.DataFrame, E: pd.DataFrame, drift: np.ndarray) -> np.ndarray:
    """Strictly causal 21-day ridge forecast for BTC and MSCI from RISK.* + MSCI.*."""
    cal = p.index
    n = len(p)
    j30 = np.searchsorted(cal.values, (cal + pd.Timedelta(days=30)).values, side="right") - 1
    ok30 = (cal + pd.Timedelta(days=30)) <= cal[-1]
    lb = np.log(p["BTC"].values)
    lm = np.log(p["MSCI"].values)
    yb = np.where(ok30, lb[np.minimum(j30, n - 1)] - lb, np.nan)
    ym = np.where(ok30, lm[np.minimum(j30, n - 1)] - lm, np.nan)
    known = np.where(ok30, j30, n + 10)
    sg_b = ewma_swing(pd.Series(lb, index=cal), 21)
    sg_m = ewma_swing(pd.Series(lm, index=cal), 21)

    base_m = np.full(n, np.nan)
    for t in range(300, n):
        m_ok = (known <= t) & np.isfinite(ym)
        if m_ok.any():
            base_m[t] = float(np.mean(ym[m_ok]))

    vb = np.clip((yb - drift) / (sg_b + 1e-9), -3.0, 3.0)
    vm = np.clip((ym - base_m) / (sg_m + 1e-9), -3.0, 3.0)

    r_cols = [c for c in E.columns if c.startswith("RISK.")]
    m_cols = [c for c in E.columns if c.startswith("RISK.") or c.startswith("MSCI.")]
    Xr = E[r_cols].values.astype(np.float64)
    Xm = E[m_cols].values.astype(np.float64)

    zb = np.zeros(n, dtype=np.float64)
    zm = np.zeros(n, dtype=np.float64)
    t0 = idx_of(cal, "2014-01-02")

    def _fit(X: np.ndarray, v: np.ndarray, out_arr: np.ndarray) -> None:
        for t in range(t0, n, 21):
            k = np.flatnonzero((known <= t) & np.isfinite(v))
            if len(k) < 300:
                continue
            q = np.arange(t, min(t + 21, n))
            sub = X[k]
            use = np.isfinite(sub).sum(axis=0) >= 200
            if not use.any():
                continue
            A = sub[:, use]
            B = X[q][:, use]
            mu = np.nanmean(A, axis=0)
            sd = np.nanstd(A, axis=0) + 1e-9
            A = np.nan_to_num(np.clip((A - mu) / sd, -4.0, 4.0))
            B = np.nan_to_num(np.clip((B - mu) / sd, -4.0, 4.0))
            w = np.linalg.solve(A.T @ A + 0.3 * len(A) * np.eye(A.shape[1]), A.T @ v[k])
            out_arr[q] = B @ w

    _fit(Xr, vb, zb)
    _fit(Xm, vm, zm)
    fb = np.expm1(np.nan_to_num(drift + sg_b * zb, nan=0.0))
    fm = np.expm1(np.nan_to_num(base_m + sg_m * zm, nan=0.0))
    return np.column_stack([fb, fm])


def load_round18_bundle(data_root: Path, cut: bool = False) -> dict[str, Any]:
    """Load complete Round 18 causal dataset (or 2022-12-30 truncated archive when cut=True)."""
    cut_date = "2022-12-30" if cut else None
    r7_file = "cut7.pkl" if cut else "full7.pkl"
    m9_file = "models9cut.pkl" if cut else "models9.pkl"

    d7 = pd.read_pickle(data_root / "round7" / r7_file)["A"]
    p, E, drift = d7["btc"]
    cal = p.index
    n = len(p)

    # 5-min BTC NY-session bar-volume-weighted proxy & intraday/overnight decomposition
    btc5 = build_btc_5min_session_table(
        data_root / "round4" / "shared-data" / "btc-5min.npz",
        cal,
        fallback_close=p["BTC"].values,
        cut_date=cut_date,
    )

    # Yahoo adjusted OHLCV for MSCI World, SPY, BIL (TBILL), and SHY (1-3Y Treasury)
    y_msci = load_yahoo_ohlcv(
        data_root / "round12" / "data" / "msci_world.json",
        cal,
        fallback_close=p["MSCI"].values,
        cut_date=cut_date,
    )
    y_bil = load_yahoo_ohlcv(
        data_root / "round7" / "data" / "y_BIL.json",
        cal,
        fallback_close=p["TBILL"].values,
        cut_date=cut_date,
    )
    y_shy = load_yahoo_ohlcv(
        data_root / "round6" / "data" / "y_SHY.json",
        cal,
        fallback_close=None,
        cut_date=cut_date,
    )
    y_spy = load_yahoo_ohlcv(
        data_root / "round6" / "data" / "y_SPY.json",
        cal,
        fallback_close=p["SPY"].values,
        cut_date=cut_date,
    )

    # 6-coin causal basket
    coins6 = load_six_coin_panel(data_root, cal, p["BTC"].values, cut_date=cut_date)

    # Prior-round Joint OR-Alarm forecasts (strictly causal in both full and cut modes)
    m9 = pd.read_pickle(data_root / "round9" / m9_file)
    sg_b = ewma_swing(pd.Series(np.log(p["BTC"].astype(float)), index=cal), 21)
    causal_stress_fc = causal_stress_ridge(p, E, drift)
    if not cut and (data_root / "round6" / "wave2.pkl").exists():
        stress_fc = pd.read_pickle(data_root / "round6" / "wave2.pkl")["avg"]["RISK"][:n].copy()
    else:
        stress_fc = causal_stress_fc

    experts = {k: np.where(np.isfinite(v), v, 1.0 / 7.0) for k, v in m9["experts"].items()}
    seeds_avail = sorted({s for s, pre in m9["nets"] if pre})
    fill_u = lambda q: np.where(np.isfinite(q), q, experts["Usual growth"])
    nets_all = np.mean([fill_u(m9["nets"][s, True][0][:n]) for s in seeds_avail], axis=0)
    vals_dict = m9["nets"][0, True][1]
    max_y = max(vals_dict)
    vc_r9 = np.where(
        (cal < pd.Timestamp("2020-01-01"))[:, None],
        vals_dict[min(2019, max_y)],
        vals_dict[min(2020, max_y)],
    )
    prob_lead = 0.5 * (experts["Learned rhythm"][:n] + nets_all)
    exp_sur = (prob_lead * vc_r9).sum(axis=1)
    lead_fc = np.column_stack([np.expm1(drift + sg_b * exp_sur), stress_fc[:, 1]])

    # Standard close-to-close simple returns R_all[t] = P[t+1]/P[t] - 1 (len n - 1)
    pv_close = p[list(ASSETS)].values.astype(np.float64)
    R_close = pv_close[1:] / pv_close[:-1] - 1.0

    # 5-min bar-volume-weighted proxy execution return companion
    pv_vw = np.column_stack([btc5["vw_proxy_full"], y_msci["typical"], p["TBILL"].values])
    R_vw_proxy = pv_vw[1:] / pv_vw[:-1] - 1.0

    # 6-coin basket execution return matrix [Basket6, MSCI, TBILL]
    R_basket6 = np.column_stack([coins6["basket_ret"], R_close[:, 1], R_close[:, 2]])

    i17 = idx_of(cal, "2017-01-03")
    i19_end = idx_of(cal, "2019-12-31", side="right")
    i20 = idx_of(cal, "2020-01-02")
    i_end = n - 1

    return {
        "p": p,
        "E": E,
        "cal": cal,
        "n": n,
        "drift": drift,
        "btc5": btc5,
        "y_msci": y_msci,
        "y_bil": y_bil,
        "y_shy": y_shy,
        "y_spy": y_spy,
        "coins6": coins6,
        "pv_close": pv_close,
        "pv_vw": pv_vw,
        "R_close": R_close,
        "R_vw_proxy": R_vw_proxy,
        "R_basket6": R_basket6,
        "lead_fc": lead_fc,
        "stress_fc": stress_fc,
        "causal_stress_fc": causal_stress_fc,
        "i17": i17,
        "i19_end": i19_end,
        "i20": i20,
        "i_end": i_end,
        "cut": cut,
    }


# ---------------------------------------------------------------------------
# 5. Multi-Tier Feature Builder, Preprocessing, and Multi-Scale Window Buckets
# ---------------------------------------------------------------------------

def _rolling_log_vol_anom(vol: np.ndarray, fast: int = 5, slow: int = 63) -> np.ndarray:
    s = pd.Series(np.maximum(vol, 0.0))
    vf = s.rolling(fast, min_periods=1).mean()
    vs = s.rolling(slow, min_periods=min(10, slow)).mean()
    valid = (vf > 0.0) & (vs > 0.0)
    out = np.zeros(len(vol), dtype=np.float64)
    out[valid] = np.clip(np.log(vf[valid] / vs[valid]), -4.0, 4.0)
    return out


def get_asset_price_matrix(
    bundle: dict[str, Any],
    price_rep: str = "close",
    crypto_leg: str = "btc",
) -> tuple[np.ndarray, np.ndarray]:
    """Return ([N, 3] price matrix for features/targets, [N-1, 3] execution returns)."""
    p = bundle["p"]
    msci_px = bundle["y_msci"]["typical"] if price_rep == "vw_proxy_5m" else p["MSCI"].values.astype(np.float64)
    tbill_px = p["TBILL"].values.astype(np.float64)

    if crypto_leg == "btc":
        if price_rep == "vw_proxy_5m":
            crypto_px = bundle["btc5"]["vw_proxy_full"]
        else:
            crypto_px = p["BTC"].values.astype(np.float64)
        R_exec = bundle["R_close"]
    elif crypto_leg == "basket6":
        crypto_px = bundle["coins6"]["basket_price"]
        R_exec = bundle["R_basket6"]
    elif crypto_leg in SIX_COINS:
        raw_c = bundle["coins6"]["prices"][crypto_leg].values.astype(np.float64)
        # Forward/back-fill strictly for log-price array; valid mask restricts training origins
        s_c = pd.Series(raw_c).ffill()
        first_ok = s_c.first_valid_index()
        crypto_px = s_c.bfill().values
        rc = np.where(
            np.isfinite(raw_c[1:]) & np.isfinite(raw_c[:-1]) & (raw_c[:-1] > 0),
            raw_c[1:] / raw_c[:-1] - 1.0,
            bundle["R_close"][:, 2],
        )
        R_exec = np.column_stack([rc, bundle["R_close"][:, 1], bundle["R_close"][:, 2]])
        _ = first_ok
    else:
        raise ValueError(f"Unknown crypto_leg: {crypto_leg}")

    px_mat = np.column_stack([crypto_px, msci_px, tbill_px]).astype(np.float64)
    return px_mat, R_exec


def build_tier_channels(
    bundle: dict[str, Any],
    tier: str = "tier2",
    price_rep: str = "close",
    crypto_leg: str = "btc",
) -> tuple[np.ndarray, list[str]]:
    """Build strictly causal daily channel matrix [N, C] for Tier 1, Tier 2, or Tier 3."""
    px_mat, _ = get_asset_price_matrix(bundle, price_rep=price_rep, crypto_leg=crypto_leg)
    lp = np.log(np.maximum(px_mat, 1e-8))
    lc = pd.Series(lp[:, 0])
    lm = pd.Series(lp[:, 1])
    lt = pd.Series(lp[:, 2])
    lshy = pd.Series(np.log(np.maximum(bundle["y_shy"]["close"], 1e-8)))

    rc1 = lc.diff().fillna(0.0)
    rm1 = lm.diff().fillna(0.0)
    rt1 = lt.diff().fillna(0.0)
    rshy1 = lshy.diff().fillna(0.0)

    rel_cm5 = (lc - lc.shift(5)).fillna(0.0) - (lm - lm.shift(5)).fillna(0.0)
    rel_ct21 = (lc - lc.shift(21)).fillna(0.0) - (lt - lt.shift(21)).fillna(0.0)
    rel_mt21 = (lm - lm.shift(21)).fillna(0.0) - (lt - lt.shift(21)).fillna(0.0)

    vc21 = rc1.rolling(21, min_periods=5).std().fillna(0.01)
    vm21 = rm1.rolling(21, min_periods=5).std().fillna(0.008)
    dd252 = (lc - lc.rolling(252, min_periods=10).max()).fillna(0.0)

    if crypto_leg == "btc":
        c_vol = bundle["btc5"]["vol_session"]
    elif crypto_leg == "basket6":
        c_vol = bundle["coins6"]["volumes"].sum(axis=1).values
    else:
        c_vol = bundle["coins6"]["volumes"][crypto_leg].values
    c_vol_anom = _rolling_log_vol_anom(c_vol, 5, 63)
    eq_bill_vol = _rolling_log_vol_anom(bundle["y_spy"]["volume"], 5, 63) - _rolling_log_vol_anom(
        bundle["y_bil"]["volume"], 5, 63
    )

    cols: list[np.ndarray] = [
        rc1.values,
        rm1.values,
        rt1.values,
        rshy1.values,
        rel_cm5.values,
        rel_ct21.values,
        rel_mt21.values,
        vc21.values,
        vm21.values,
        dd252.values,
        c_vol_anom,
        eq_bill_vol,
    ]
    names: list[str] = [
        "crypto_ret1",
        "msci_ret1",
        "tbill_ret1",
        "shy_ret1",
        "rel_cm5",
        "rel_ct21",
        "rel_mt21",
        "crypto_vol21",
        "msci_vol21",
        "crypto_dd252",
        "crypto_vol_anom",
        "spy_bil_vol_anom",
    ]

    if price_rep == "open_close":
        # Add exact causal overnight & intraday log-return components (no evening leakage!)
        b_cl = bundle["btc5"]["close_1600"]
        b_op = bundle["btc5"]["open_0930"]
        b_prev = np.r_[b_cl[0], b_cl[:-1]]
        b_ron, b_rin, _ = decompose_overnight_intraday(b_prev, b_op, b_cl)

        m_cl = bundle["y_msci"]["close"]
        m_op = bundle["y_msci"]["open"]
        m_prev = np.r_[m_cl[0], m_cl[:-1]]
        m_ron, m_rin, _ = decompose_overnight_intraday(m_prev, m_op, m_cl)

        cols.extend([
            np.log1p(np.clip(b_ron, -0.8, 4.0)),
            np.log1p(np.clip(b_rin, -0.8, 4.0)),
            np.log1p(np.clip(m_ron, -0.8, 4.0)),
            np.log1p(np.clip(m_rin, -0.8, 4.0)),
        ])
        names.extend(["btc_overnight", "btc_intraday", "msci_overnight", "msci_intraday"])

    E = bundle["E"]
    if tier == "tier1":
        pass
    elif tier == "tier2":
        for mc in CORE_MACRO_COLS:
            cols.append(E[mc].values.astype(np.float64))
            names.append(mc)
    elif tier == "tier3":
        # Full 90-feature causal global economy, yields, liquidity, sentiment, attention,
        # uncertainty, and on-chain panel plus cross-asset rolling correlations
        for mc in E.columns:
            cols.append(E[mc].values.astype(np.float64))
            names.append(mc)
        corr_cm63 = rc1.rolling(63, min_periods=20).corr(rm1).fillna(0.0).values
        corr_ct63 = rc1.rolling(63, min_periods=20).corr(rt1).fillna(0.0).values
        cols.extend([np.clip(corr_cm63, -1.0, 1.0), np.clip(corr_ct63, -1.0, 1.0)])
        names.extend(["corr_crypto_msci_63", "corr_crypto_tbill_63"])
    else:
        raise ValueError(f"Unknown feature tier: {tier}")

    S = np.column_stack(cols).astype(np.float64)
    return S, names


def preprocess_channels(S_raw: np.ndarray, mode: str = "vol_norm") -> np.ndarray:
    """Apply strictly causal channel preprocessing (0.0 truncation diff at any cutoff)."""
    N, C = S_raw.shape
    df = pd.DataFrame(S_raw)

    if mode == "vol_norm":
        # Divide return/spread channels (first 7) by trailing causal 63d std; preserve raw NaNs in macro
        out = S_raw.copy()
        n_ret = min(7, C)
        for j in range(n_ret):
            sd = df[j].rolling(63, min_periods=10).std().values
            out[:, j] = np.where(np.isfinite(sd) & (sd > 1e-7), out[:, j] / sd, out[:, j])
        return out

    if mode == "rolling_rank":
        # Causal trailing 252-day percentile rank centered in [-1, 1]
        # Vectorized sliding window comparison against trailing 252 steps
        win = 252
        X = np.where(np.isfinite(S_raw), S_raw, np.nan)
        out = np.zeros_like(X)
        for t in range(N):
            lo = max(0, t - win + 1)
            sub = X[lo : t + 1]
            cur = X[t]
            valid = np.isfinite(sub) & np.isfinite(cur)[None, :]
            cnt = valid.sum(axis=0)
            less = (np.where(valid, sub, np.inf) < cur[None, :]).sum(axis=0)
            eq = (np.where(valid, sub, np.inf) == cur[None, :]).sum(axis=0)
            rk = np.where(cnt > 1, (less + 0.5 * eq) / np.maximum(cnt, 1), 0.5)
            out[t] = np.where(cnt >= 5, 2.0 * rk - 1.0, np.nan)
        return out

    if mode == "expanding_z":
        mu = df.expanding(min_periods=20).mean().values
        sd = df.expanding(min_periods=20).std().values
        z = np.where(np.isfinite(S_raw) & np.isfinite(sd) & (sd > 1e-8), (S_raw - mu) / sd, np.nan)
        return np.clip(z, -4.0, 4.0)

    if mode == "ewma_detrend":
        mu = df.ewm(halflife=63, min_periods=20).mean().values
        sd = df.ewm(halflife=63, min_periods=20).std().values
        z = np.where(np.isfinite(S_raw) & np.isfinite(sd) & (sd > 1e-8), (S_raw - mu) / sd, np.nan)
        return np.clip(z, -4.0, 4.0)

    raise ValueError(f"Unknown preprocessing mode: {mode}")


def build_window_representations(S: np.ndarray, W: int) -> dict[str, Any]:
    """Construct causal multi-scale bucket sequence [N, L_tok, C] and summary [N, 4*C] for window W.

    Uses strictly backward sums over [t - W + 1 .. t] with NaN-safe causal handling.
    Valid origins satisfy t >= W - 1.
    """
    if W not in WINDOW_BUCKETS_RECENT_FIRST:
        raise ValueError(f"Unsupported window W={W}; expected one of {WINDOWS}")

    N, C = S.shape
    fin = np.isfinite(S)
    S0 = np.where(fin, S, 0.0)
    cnt_cs = np.vstack([np.zeros((1, C), dtype=np.float64), np.cumsum(fin.astype(np.float64), axis=0)])
    val_cs = np.vstack([np.zeros((1, C), dtype=np.float64), np.cumsum(S0, axis=0)])
    sq_cs = np.vstack([np.zeros((1, C), dtype=np.float64), np.cumsum(S0 * S0, axis=0)])

    buckets_recent = WINDOW_BUCKETS_RECENT_FIRST[W]
    L_tok = len(buckets_recent)
    X_seq = np.full((N, L_tok, C), np.nan, dtype=np.float32)

    idx = np.arange(W - 1, N)
    offset = 0
    tokens_recent: list[np.ndarray] = []
    for width in buckets_recent:
        hi = idx + 1 - offset
        lo = idx + 1 - (offset + width)
        c_b = cnt_cs[hi] - cnt_cs[lo]
        s_b = val_cs[hi] - val_cs[lo]
        mean_b = np.where(c_b > 0.0, s_b / np.maximum(c_b, 1.0), np.nan)
        tokens_recent.append(mean_b.astype(np.float32))
        offset += width
    assert offset == W, f"Bucket widths for W={W} summed to {offset} != {W}"

    # Reverse so index 0 is oldest bucket [t-W+1..] and index L_tok-1 is current session t
    for tok_i, arr in enumerate(reversed(tokens_recent)):
        X_seq[idx, tok_i, :] = arr

    # Window-W causal tabular summary: [current_t, recent_quarter_mean, full_W_mean, full_W_std]
    q_w = max(1, W // 4)
    c_q = cnt_cs[idx + 1] - cnt_cs[idx + 1 - q_w]
    m_q = np.where(c_q > 0.0, (val_cs[idx + 1] - val_cs[idx + 1 - q_w]) / np.maximum(c_q, 1.0), np.nan)

    c_w = cnt_cs[idx + 1] - cnt_cs[idx + 1 - W]
    m_w = np.where(c_w > 0.0, (val_cs[idx + 1] - val_cs[idx + 1 - W]) / np.maximum(c_w, 1.0), np.nan)
    v_w = np.where(
        c_w > 1.0,
        np.maximum((sq_cs[idx + 1] - sq_cs[idx + 1 - W]) / np.maximum(c_w, 1.0) - m_w * m_w, 0.0),
        0.0,
    )
    sd_w = np.where(c_w > 1.0, np.sqrt(v_w), np.nan)

    X_tab = np.full((N, 4 * C), np.nan, dtype=np.float32)
    X_tab[idx] = np.hstack([S[idx], m_q, m_w, sd_w]).astype(np.float32)

    valid_x = np.zeros(N, dtype=bool)
    valid_x[idx] = True

    return {
        "W": W,
        "L_tok": L_tok,
        "X_seq": X_seq,
        "X_tab": X_tab,
        "valid_x": valid_x,
    }


# ---------------------------------------------------------------------------
# 6. Multi-Horizon Endpoint (A) and Within-Horizon Path Excursion (B) Targets
# ---------------------------------------------------------------------------

def build_horizon_targets(
    px_mat: np.ndarray,
    H: int,
    cost: np.ndarray = COST,
    origin_valid_mask: np.ndarray | None = None,
) -> dict[str, Any]:
    """Construct Endpoint Relative Performance (A) and Within-Horizon Path Excursion (B) targets.

    Every label at origin t uses strictly prices in [t .. t + H].
    Thus t + H <= cutoff_idx guarantees 100% label maturity on or before cutoff_idx.
    """
    lp = np.log(np.maximum(np.asarray(px_mat, dtype=np.float64), 1e-8))
    N, A = lp.shape
    assert A == 3

    valid_y = np.zeros(N, dtype=bool)
    max_origin = N - H
    if max_origin > 0:
        valid_y[:max_origin] = True
    if origin_valid_mask is not None:
        valid_y &= np.asarray(origin_valid_mask, dtype=bool)

    g_H = np.zeros((N, 3), dtype=np.float64)
    if max_origin > 0:
        g_H[:max_origin] = lp[H:] - lp[:max_origin]

    # Trailing causal daily excess volatilities known strictly at origin t
    d0 = pd.Series(lp[:, 0]).diff() - pd.Series(lp[:, 2]).diff()
    d1 = pd.Series(lp[:, 1]).diff() - pd.Series(lp[:, 2]).diff()
    sig0 = np.maximum(d0.ewm(halflife=30, min_periods=10).std().fillna(0.025).values, 0.005)
    sig1 = np.maximum(d1.ewm(halflife=30, min_periods=10).std().fillna(0.010).values, 0.003)

    scale_H = np.column_stack([
        sig0 * np.sqrt(H),
        sig1 * np.sqrt(H),
        np.full(N, 0.002 * np.sqrt(H)),
    ])

    y_rel = g_H - g_H.mean(axis=1, keepdims=True)
    y_rel_norm = np.clip(y_rel / (scale_H + 1e-4), -5.0, 5.0)
    y_winner = np.argmax(g_H, axis=1).astype(np.int64)

    pair_bm = (g_H[:, 0] > g_H[:, 1]).astype(np.int64)
    pair_bt = (g_H[:, 0] > g_H[:, 2]).astype(np.int64)
    pair_mt = (g_H[:, 1] > g_H[:, 2]).astype(np.int64)

    # Target (B): Within-horizon path excursion over tau in 1..H
    theta_b = np.maximum(2.0 * (cost[0] + cost[1]), 0.50 * sig0 * np.sqrt(H))
    theta_m = np.maximum(2.0 * (cost[1] + cost[2]), 0.50 * sig1 * np.sqrt(H))
    stop_b = -1.5 * theta_b
    stop_m = -1.5 * theta_m

    hit_tau_b = np.full(N, H + 1, dtype=np.int64)
    stop_tau_b = np.full(N, H + 1, dtype=np.int64)
    hit_tau_m = np.full(N, H + 1, dtype=np.int64)
    stop_tau_m = np.full(N, H + 1, dtype=np.int64)
    max_exc_b = np.full(N, -1e9, dtype=np.float64)
    max_exc_m = np.full(N, -1e9, dtype=np.float64)

    if max_origin > 0:
        lp0 = lp[:max_origin]
        tb = theta_b[:max_origin]
        sb = stop_b[:max_origin]
        tm = theta_m[:max_origin]
        sm = stop_m[:max_origin]
        sw_bm = float(cost[0] + cost[1])
        sw_mt = float(cost[1] + cost[2])

        for tau in range(1, H + 1):
            step_g = lp[tau : max_origin + tau] - lp0
            adv_b = step_g[:, 0] - np.maximum(step_g[:, 1], step_g[:, 2]) - sw_bm
            adv_m = step_g[:, 1] - step_g[:, 2] - sw_mt

            max_exc_b[:max_origin] = np.maximum(max_exc_b[:max_origin], adv_b / np.maximum(tb, 1e-6))
            max_exc_m[:max_origin] = np.maximum(max_exc_m[:max_origin], adv_m / np.maximum(tm, 1e-6))

            hb = (hit_tau_b[:max_origin] > H) & (adv_b >= tb)
            hit_tau_b[:max_origin] = np.where(hb, tau, hit_tau_b[:max_origin])
            xb = (stop_tau_b[:max_origin] > H) & (adv_b <= sb)
            stop_tau_b[:max_origin] = np.where(xb, tau, stop_tau_b[:max_origin])

            hm = (hit_tau_m[:max_origin] > H) & (adv_m >= tm)
            hit_tau_m[:max_origin] = np.where(hm, tau, hit_tau_m[:max_origin])
            xm = (stop_tau_m[:max_origin] > H) & (adv_m <= sm)
            stop_tau_m[:max_origin] = np.where(xm, tau, stop_tau_m[:max_origin])

    exc_btc = ((hit_tau_b <= H) & (hit_tau_b < stop_tau_b)).astype(np.int64)
    exc_msci = ((hit_tau_m <= H) & (hit_tau_m < stop_tau_m)).astype(np.int64)

    # 3-way excursion class: 0 = BTC stop-free excursion wins, 1 = MSCI wins, 2 = TBILL shelter
    y_exc_class = np.full(N, 2, dtype=np.int64)
    only_b = (exc_btc == 1) & (exc_msci == 0)
    only_m = (exc_msci == 1) & (exc_btc == 0)
    both_bm = (exc_btc == 1) & (exc_msci == 1)
    y_exc_class[only_b] = 0
    y_exc_class[only_m] = 1
    b_faster = (hit_tau_b < hit_tau_m) | ((hit_tau_b == hit_tau_m) & (max_exc_b >= max_exc_m))
    y_exc_class[both_bm] = np.where(b_faster[both_bm], 0, 1)

    y_exc_scores = np.column_stack([
        np.clip(np.where(max_exc_b > -1e8, max_exc_b, 0.0), -4.0, 4.0),
        np.clip(np.where(max_exc_m > -1e8, max_exc_m, 0.0), -4.0, 4.0),
        np.where((exc_btc == 0) & (exc_msci == 0), 1.0, -0.5),
    ])

    return {
        "H": H,
        "valid_y": valid_y,
        "g_H": g_H,
        "y_rel": y_rel,
        "y_rel_norm": y_rel_norm,
        "y_winner": y_winner,
        "pair_bm": pair_bm,
        "pair_bt": pair_bt,
        "pair_mt": pair_mt,
        "exc_btc": exc_btc,
        "exc_msci": exc_msci,
        "y_exc_class": y_exc_class,
        "y_exc_scores": y_exc_scores,
        "scale_H": scale_H,
    }


# ---------------------------------------------------------------------------
# 7. Fast Exact ROC-AUC, Portfolio Metrics, and Overlap-Aware Statistical Tests
# ---------------------------------------------------------------------------

def fast_auc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Exact Mann-Whitney U ROC-AUC in O(N log N) handling ties via average ranks."""
    yt = np.asarray(y_true, dtype=np.int64)
    ys = np.asarray(y_score, dtype=np.float64)
    ok = np.isfinite(ys)
    yt, ys = yt[ok], ys[ok]
    n_pos = int(np.sum(yt == 1))
    n_neg = int(np.sum(yt == 0))
    if n_pos == 0 or n_neg == 0:
        return 0.5
    ranks = rankdata(ys, method="average")
    u = float(np.sum(ranks[yt == 1]) - n_pos * (n_pos + 1) / 2.0)
    return float(u / (n_pos * n_neg))


def forecast_skill_metrics(
    prob_pred: np.ndarray,
    targets: dict[str, Any],
    eval_mask: np.ndarray,
    cost: np.ndarray = COST,
) -> dict[str, float]:
    """Evaluate Endpoint (A) and Path Excursion (B) relative forecasting metrics on eval_mask."""
    mask = np.asarray(eval_mask, dtype=bool) & targets["valid_y"]
    if int(mask.sum()) < 5:
        return {
            "n_obs": int(mask.sum()),
            "auc_btc_gt_msci": 0.5,
            "auc_btc_gt_tbill": 0.5,
            "auc_msci_gt_tbill": 0.5,
            "mean_pairwise_auc": 0.5,
            "top1_acc": 1.0 / 3.0,
            "rank_concordance": 0.0,
            "cost_hurdle_log_utility": 0.0,
            "auc_excursion_btc": 0.5,
            "auc_excursion_msci": 0.5,
            "mean_excursion_auc": 0.5,
            "excursion_top1_acc": 1.0 / 3.0,
        }

    P = project_simplex(prob_pred[mask])
    g = targets["g_H"][mask]

    s_bm = P[:, 0] - P[:, 1]
    s_bt = P[:, 0] - P[:, 2]
    s_mt = P[:, 1] - P[:, 2]

    auc_bm = fast_auc(targets["pair_bm"][mask], s_bm)
    auc_bt = fast_auc(targets["pair_bt"][mask], s_bt)
    auc_mt = fast_auc(targets["pair_mt"][mask], s_mt)
    mean_auc = float((auc_bm + auc_bt + auc_mt) / 3.0)

    pred_cls = np.argmax(P, axis=1)
    top1 = float(np.mean(pred_cls == targets["y_winner"][mask]))

    # Cross-sectional 3-asset rank correlation averaged across origins
    # For 3 items, exact Spearman rho = 1 - 6 * sum((r_p - r_g)^2) / (3*(9-1)) = 1 - sum(d^2)/4
    rp = np.argsort(np.argsort(P, axis=1), axis=1).astype(np.float64)
    rg = np.argsort(np.argsort(g, axis=1), axis=1).astype(np.float64)
    rho = float(np.mean(1.0 - np.sum((rp - rg) ** 2, axis=1) / 4.0))

    # Cost-hurdle relative log-utility log(V_{t+H}(shift_P) / V_{t+H}(HOLD_b)) averaged across
    # equal prior over incumbent asset b in {BTC, MSCI, TBILL}
    util_per_inc = []
    for b in range(3):
        e_b = np.zeros((1, 3), dtype=np.float64)
        e_b[0, b] = 1.0
        fee_shift = np.sum(np.abs(P - e_b) * cost.reshape(1, 3), axis=1)
        rel_g = np.sum(P * (g - g[:, [b]]), axis=1)
        u_b = rel_g + np.log(np.maximum(1.0 - fee_shift, 1e-6))
        util_per_inc.append(float(np.mean(u_b)))
    cost_util = float(np.mean(util_per_inc))

    auc_exc_b = fast_auc(targets["exc_btc"][mask], P[:, 0] - np.maximum(P[:, 1], P[:, 2]))
    auc_exc_m = fast_auc(targets["exc_msci"][mask], P[:, 1] - P[:, 2])
    exc_acc = float(np.mean(pred_cls == targets["y_exc_class"][mask]))

    return {
        "n_obs": int(mask.sum()),
        "auc_btc_gt_msci": auc_bm,
        "auc_btc_gt_tbill": auc_bt,
        "auc_msci_gt_tbill": auc_mt,
        "mean_pairwise_auc": mean_auc,
        "top1_acc": top1,
        "rank_concordance": rho,
        "cost_hurdle_log_utility": cost_util,
        "auc_excursion_btc": auc_exc_b,
        "auc_excursion_msci": auc_exc_m,
        "mean_excursion_auc": float(0.5 * (auc_exc_b + auc_exc_m)),
        "excursion_top1_acc": exc_acc,
    }


def portfolio_metrics(
    W_target: np.ndarray,
    R: np.ndarray,
    cost: np.ndarray = COST,
    capital: float = START_CAPITAL,
    rebal_mask: np.ndarray | None = None,
    hold_btc_final: float | None = None,
) -> dict[str, Any]:
    """Portfolio metrics computed strictly through the unified step-local prefix-invariant ledger."""
    led = wealth_ledger(W_target, R, cost=cost, capital=capital, rebal_mask=rebal_mask)
    wc = led["wealth"]
    rw = led["realized_weights"]
    T = len(R)
    years = max(T / 252.0, 1e-9)

    daily_r = wc[1:] / np.maximum(wc[:-1], 1e-12) - 1.0
    rf_r = R[:, 2]
    excess = daily_r - rf_r

    ann_log_growth = float(np.log(max(wc[-1], 1e-9) / wc[0]) / years)
    cagr = float((max(wc[-1], 1e-9) / wc[0]) ** (1.0 / years) - 1.0)
    vol = float(np.std(daily_r, ddof=0) * (252.0 ** 0.5))
    sharpe = float((np.mean(excess) * 252.0) / (np.std(excess, ddof=0) * (252.0 ** 0.5) + 1e-12))
    dd_series = wc / np.maximum.accumulate(wc) - 1.0
    max_dd = float(dd_series.min())
    mean_depth = float(dd_series.mean())
    calmar = float(cagr / (abs(max_dd) + 1e-9))

    if len(wc) > 21:
        roll21 = np.sort(wc[21:] / np.maximum(wc[:-21], 1e-12) - 1.0)
        worst_5pct_21d = float(roll21[: max(1, int(0.05 * len(roll21)))].mean())
    else:
        worst_5pct_21d = float(daily_r.min()) if len(daily_r) > 0 else 0.0

    out: dict[str, Any] = {
        "final": float(wc[-1]),
        "ann_log_growth": ann_log_growth,
        "cagr": cagr,
        "vol": vol,
        "sharpe": sharpe,
        "calmar": calmar,
        "max_dd": max_dd,
        "mean_depth": mean_depth,
        "worst_5pct_21d": worst_5pct_21d,
        "trades": int(led["trades"]),
        "ann_turnover": float(led["ann_turnover"]),
        "total_fee_drag": float(led["fees"].sum()),
        "mean_weights": [float(rw[:, a].mean()) for a in range(rw.shape[1])],
    }
    if hold_btc_final is not None:
        out["doublings_vs_btc"] = float(np.log2(max(wc[-1], 1e-9) / max(hold_btc_final, 1e-9)))
    return out


def validation_composite_score(
    W_lags: list[np.ndarray],
    rebal_lags: list[np.ndarray | None],
    R_val: np.ndarray,
    mean_pairwise_auc: float,
    cost: np.ndarray = COST,
) -> dict[str, Any]:
    """Pre-registered Section 4 validation composite score (strictly pre-2020)."""
    m_lags = [
        portfolio_metrics(Wl, R_val, cost=cost, rebal_mask=rml)
        for Wl, rml in zip(W_lags, rebal_lags)
    ]
    m0 = m_lags[0]
    mean_ann_g = float(np.mean([m["ann_log_growth"] for m in m_lags]))
    mean_final = float(np.mean([m["final"] for m in m_lags]))
    score = float(
        mean_ann_g
        - 0.50 * abs(m0["max_dd"])
        - 0.002 * m0["ann_turnover"]
        + 0.50 * (mean_pairwise_auc - 0.50)
    )
    return {
        "val_score": score,
        "lag0": m0,
        "mean_0_5d_final": mean_final,
        "mean_0_5d_ann_log_growth": mean_ann_g,
        "later_finals": [float(m["final"]) for m in m_lags],
    }


def pval_ge(sim: np.ndarray, obs: float) -> float:
    arr = np.asarray(sim, dtype=np.float64)
    return float((1 + np.sum(arr >= obs - 1e-12)) / (1 + len(arr)))


def holm_bonferroni(pvals: list[float] | np.ndarray) -> list[float]:
    p = np.asarray(pvals, dtype=np.float64)
    m = len(p)
    if m == 0:
        return []
    order = np.argsort(p)
    adj = np.empty(m, dtype=np.float64)
    adj[order] = np.minimum(1.0, np.maximum.accumulate(p[order] * np.arange(m, 0, -1)))
    return [float(x) for x in adj]


def circular_shift_distribution(
    W_target: np.ndarray,
    R: np.ndarray,
    cost: np.ndarray = COST,
    rebal_mask: np.ndarray | None = None,
    guard: int = 21,
) -> tuple[np.ndarray, np.ndarray]:
    """Overlap-guarded circular-shift null distribution through the unified step-local ledger."""
    W = project_simplex(W_target if W_target.ndim == 2 else pos_to_weights(W_target))
    T, A = W.shape
    g = min(max(int(guard), 21), max(21, T // 3))
    offs = np.arange(g, max(g + 1, T - g + 1))
    idx_mat = (np.arange(T)[None, :] - offs[:, None]) % T
    W_shifted = W[idx_mat]
    rm_shifted = rebal_mask[idx_mat] if rebal_mask is not None else None
    return wealth_ledger_batch_terminal(W_shifted, R, cost=cost, rebal_mask_batch=rm_shifted)


def chimp_benchmark(
    trades: int,
    R: np.ndarray,
    seed: int = 0,
    B: int = 10_000,
    cost: np.ndarray = COST,
    fractional: bool = False,
) -> np.ndarray:
    """10,000 trade-matched random chimpanzee paths scored through the exact unified ledger."""
    rng = np.random.default_rng(10_000 + int(seed))
    T, A = R.shape
    ch_rate = min(0.95, max(int(trades), 1) / float(max(T, 1)))
    # Generate B piecewise-constant random trajectories with matched switch rate
    switches = rng.random((B, T)) < ch_rate
    switches[:, 0] = True
    W_sim = np.empty((B, T, A), dtype=np.float64)
    if not fractional:
        eye = np.eye(A, dtype=np.float64)
        cur = rng.integers(0, A, size=B)
        W_sim[:, 0, :] = eye[cur]
        for t in range(1, T):
            sw = switches[:, t]
            if np.any(sw):
                step = rng.integers(1, A, size=int(sw.sum()))
                cur[sw] = (cur[sw] + step) % A
            W_sim[:, t, :] = eye[cur]
    else:
        cur_w = rng.dirichlet(np.ones(A), size=B)
        W_sim[:, 0, :] = cur_w
        for t in range(1, T):
            sw = switches[:, t]
            if np.any(sw):
                cur_w[sw] = rng.dirichlet(np.ones(A), size=int(sw.sum()))
            W_sim[:, t, :] = cur_w
    finals, _ = wealth_ledger_batch_terminal(W_sim, R, cost=cost, rebal_mask_batch=switches)
    return finals


def paired_block_bootstrap_auc(
    prob_a: np.ndarray,
    prob_b: np.ndarray,
    targets: dict[str, Any],
    eval_mask: np.ndarray,
    mode: str = "endpoint",
    block_len: int = 21,
    B: int = 2_000,
    seed: int = 0,
) -> dict[str, float]:
    """Paired moving-block bootstrap p-value accounting for H-day target serial overlap."""
    mask = np.asarray(eval_mask, dtype=bool) & targets["valid_y"]
    Pa = project_simplex(prob_a[mask])
    Pb = project_simplex(prob_b[mask])
    M = len(Pa)
    if M < 20:
        return {"obs_a": 0.5, "obs_b": 0.5, "diff": 0.0, "p_boot": 1.0}

    if mode == "endpoint":
        pairs = [
            (targets["pair_bm"][mask], Pa[:, 0] - Pa[:, 1], Pb[:, 0] - Pb[:, 1]),
            (targets["pair_bt"][mask], Pa[:, 0] - Pa[:, 2], Pb[:, 0] - Pb[:, 2]),
            (targets["pair_mt"][mask], Pa[:, 1] - Pa[:, 2], Pb[:, 1] - Pb[:, 2]),
        ]
    elif mode == "excursion":
        pairs = [
            (targets["exc_btc"][mask], Pa[:, 0] - np.maximum(Pa[:, 1], Pa[:, 2]), Pb[:, 0] - np.maximum(Pb[:, 1], Pb[:, 2])),
            (targets["exc_msci"][mask], Pa[:, 1] - Pa[:, 2], Pb[:, 1] - Pb[:, 2]),
        ]
    else:
        raise ValueError(f"Unknown bootstrap mode: {mode}")

    def _mean_auc(indices: np.ndarray) -> tuple[float, float]:
        aa, bb = 0.0, 0.0
        for yt, sa, sb in pairs:
            aa += fast_auc(yt[indices], sa[indices])
            bb += fast_auc(yt[indices], sb[indices])
        return aa / len(pairs), bb / len(pairs)

    full_idx = np.arange(M)
    obs_a, obs_b = _mean_auc(full_idx)
    obs_diff = float(obs_a - obs_b)

    L = min(max(int(block_len), 5), max(5, M // 2))
    n_blocks = int(np.ceil(M / L))
    rng = np.random.default_rng(20_000 + int(seed))
    boot_diffs = np.empty(B, dtype=np.float64)
    offsets = np.arange(L)[None, :]
    for b in range(B):
        starts = rng.integers(0, M, size=n_blocks)
        idx = ((starts[:, None] + offsets) % M).ravel()[:M]
        ba, bb = _mean_auc(idx)
        boot_diffs[b] = ba - bb

    # Null-centered bootstrap p-value: shift bootstrap distribution by -obs_diff to test H0: diff <= 0
    null_sims = boot_diffs - np.mean(boot_diffs)
    p_val = pval_ge(null_sims, obs_diff)
    return {
        "obs_a": float(obs_a),
        "obs_b": float(obs_b),
        "diff": obs_diff,
        "ci95_low": float(np.quantile(boot_diffs, 0.025)),
        "ci95_high": float(np.quantile(boot_diffs, 0.975)),
        "p_boot": p_val,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 18 causal data loader and zero-data startup self-check.")
    parser.add_argument("--data-root", default=None, help="Path to cached raw data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--check", action="store_true", help="Run zero-data self-check of ledger, 5-min proxy, and stats.")
    args = parser.parse_args()

    if args.check:
        # 1. Exact Round 17 audit prefix-invariance assertion at zero returns from $100,000
        R_zero = np.zeros((3, 3), dtype=np.float64)
        W_disc = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0]])
        W_frac = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.5, 0.5, 0.0]])
        led_d = wealth_ledger(W_disc, R_zero)
        led_f = wealth_ledger(W_frac, R_zero)
        assert led_d["wealth"][2] == led_f["wealth"][2], "Prefix invariance failed!"
        assert float(abs(led_d["wealth"][2] - led_f["wealth"][2])) == 0.0

        # Verify batch ledger bit-parity against single-path ledger
        rng = np.random.default_rng(7)
        R_syn = rng.normal(0.0004, 0.015, size=(90, 3))
        W_syn = rng.dirichlet(np.ones(3), size=(8, 90))
        rm_syn = rng.random((8, 90)) > 0.4
        rm_syn[:, 0] = True
        b_fin, b_dd = wealth_ledger_batch_terminal(W_syn, R_syn, rebal_mask_batch=rm_syn)
        for k in range(8):
            lk = wealth_ledger(W_syn[k], R_syn, rebal_mask=rm_syn[k])
            wk = lk["wealth"]
            ddk = float((wk / np.maximum.accumulate(wk) - 1.0).min())
            assert np.isclose(b_fin[k], wk[-1], rtol=1e-12, atol=1e-9)
            assert np.isclose(b_dd[k], ddk, rtol=1e-12, atol=1e-12)

        # 2. Exact 5-min volume-weighted proxy & overnight/intraday decomposition unit assertions
        vw_test, zb_test = bar_volume_weighted_proxy(
            np.array([100.0, 110.0]),
            np.array([100.0, 110.0]),
            np.array([100.0, 110.0]),
            np.array([1.0, 3.0]),
        )
        assert vw_test == 107.5 and zb_test == 0, f"Expected 107.5, got {vw_test}"
        ron, rin, rcc = decompose_overnight_intraday(100.0, 110.0, 99.0)
        assert np.isclose(ron, 0.10) and np.isclose(rin, -0.10) and np.isclose(rcc, -0.01)
        assert np.isclose((1.0 + ron) * (1.0 + rin), 1.0 + rcc, atol=1e-15)

        # 3. Window bucket sum assertions
        S_syn = rng.normal(0.0, 1.0, size=(800, 12))
        for W in WINDOWS:
            rep = build_window_representations(S_syn, W)
            assert rep["X_tab"].shape == (800, 48)
            assert int(rep["valid_x"].sum()) == 800 - W + 1

        assert holm_bonferroni([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]
        print(
            json.dumps(
                {
                    "status": "ok",
                    "mode": "zero-data-check",
                    "prefix_diff_step2": 0.0,
                    "vw_unit_test": vw_test,
                    "overnight_intraday_cc": float(rcc),
                    "windows": list(WINDOWS),
                    "horizons": list(HORIZONS),
                }
            )
        )
        return

    root = resolve_data_root(args.data_root)
    b = load_round18_bundle(root, cut=False)
    print(
        json.dumps(
            {
                "status": "ok",
                "rows": b["n"],
                "start": str(b["cal"][0].date()),
                "pre2020_end": str(b["cal"][b["i19_end"]].date()),
                "holdout_start": str(b["cal"][b["i20"]].date()),
                "end": str(b["cal"][-1].date()),
                "audit_5m": b["btc5"]["audit"],
            }
        )
    )


if __name__ == "__main__":
    main()
