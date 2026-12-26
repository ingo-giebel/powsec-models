"""Causal multi-resolution data assembly and target construction for Round 16 TDNN."""

from __future__ import annotations

from datetime import UTC, datetime
import json
import os
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

CHANNEL_NAMES = (
    "ret_norm",
    "abs_ret_norm",
    "neg_ret_norm",
    "drawdown_21",
    "runup_21",
    "vol_compression",
    "hl_span_norm",
    "gk_rel",
    "volume_surprise",
    "intra_rv_rel",
    "intra_jump",
    "intra_semivar_skew",
)

SUMMARY_NAMES = (
    "ret_1d",
    "ret_7d",
    "ret_21d",
    "ret_63d",
    "abs_ret_1d",
    "neg_ret_1d",
    "neg_ret_7d",
    "vol_7_rel",
    "vol_21_rel",
    "vol_63_rel",
    "drawdown_21",
    "drawdown_63",
    "runup_21",
    "hl_span_1d",
    "gk_1d_rel",
    "gk_7d_rel",
    "volume_surprise",
    "intra_rv_1d_rel",
)

HAR_NAMES = (
    "gk_1d_log",
    "gk_7d_log",
    "gk_30d_log",
    "neg_ret_1d",
    "neg_ret_7d",
    "ret_1d_norm",
    "ret_7d_norm",
    "ret_30d_norm",
    "intra_rv_1d_rel",
    "intra_rv_7d_rel",
)

FIVE_COINS = ("eth", "ltc", "xrp", "bch", "xlm")

STABLE_BASES = frozenset(
    "USDC TUSD PAX BUSD USDP FDUSD DAI SUSD USDS USDSB UST USTC USD1 USDE "
    "XUSD BFUSD RLUSD AEUR EURI EUR GBP AUD TRY BRL RUB UAH NGN ZAR JPY "
    "BIDR IDRT BVND BKRW VAI EURS USDSOLD PYUSD U USDD GUSD LUSD FRAX KGST "
    "RWUSD USDEB".split()
)
WRAPPED_BASES = frozenset(
    "WNXM PAXG XAUT WBTC WBETH BNSOL BTCB BETH WSTETH CBBTC WAXL_".split()
)
CORE_EXCLUDED_BASES = frozenset(
    ("BTC", "ETH", "LTC", "XRP", "BCH", "XLM", "BCC", "BCHABC", "BCHSV")
)


def resolve_data_dir(data_dir: str | Path | None = None) -> Path:
    """Resolve external read-only data directory from CLI argument or environment."""
    raw = data_dir if data_dir is not None else os.environ.get("POWSEC_DATA_DIR", "data")
    path = Path(raw)
    if not path.exists():
        raise FileNotFoundError(f"Data directory not found: {path}")
    return path


def _iso_utc(ts: int) -> str:
    return datetime.fromtimestamp(int(ts), UTC).strftime("%Y-%m-%d")


def _sec_utc(day: str) -> int:
    return int(pd.Timestamp(day, tz="UTC").timestamp())


def aggregate_intraday_bars(
    bars: dict[str, np.ndarray], step_seconds: int
) -> dict[str, dict[str, float]]:
    """Aggregate 5-minute or 1-hour bars into daily UTC realized volatility measures."""
    ts = bars["ts"].astype(np.int64)
    open_p = bars["open"].astype(np.float64)
    high_p = bars["high"].astype(np.float64)
    low_p = bars["low"].astype(np.float64)
    close_p = bars["close"].astype(np.float64)
    vol = (
        bars["volume"].astype(np.float64)
        if "volume" in bars
        else np.zeros_like(close_p)
    )

    slots_per_day = 86400 // step_seconds
    min_slots = max(4, int(0.8 * slots_per_day))
    day_id = ts // 86400
    starts = np.flatnonzero(np.r_[True, np.diff(day_id) > 0])
    ends = np.r_[starts[1:], len(ts)]

    lc = np.log(np.maximum(close_p, 1e-12))
    lo = np.log(np.maximum(open_p, 1e-12))
    step_ret = np.empty_like(lc)
    step_ret[0] = lc[0] - lo[0]
    contiguous = np.diff(ts) == step_seconds
    step_ret[1:] = np.where(contiguous, np.diff(lc), lc[1:] - lo[1:])

    out: dict[str, dict[str, float]] = {}
    for a, b in zip(starts, ends):
        k = int(b - a)
        if k < min_slots:
            continue
        r = step_ret[a:b]
        scale = slots_per_day / k
        rv = float(max(np.sum(r * r) * scale, 1e-8))
        up = float(max(np.sum(np.maximum(r, 0.0) ** 2) * scale, 1e-9))
        dn = float(max(np.sum(np.minimum(r, 0.0) ** 2) * scale, 1e-9))
        if k > 1:
            bv_raw = (np.pi / 2.0) * (k / (k - 1.0)) * float(np.sum(np.abs(r[1:]) * np.abs(r[:-1])))
            bv = float(max(bv_raw * scale, 1e-8))
        else:
            bv = rv
        d_str = _iso_utc(int(day_id[a]) * 86400)
        out[d_str] = {
            "open": float(open_p[a]),
            "high": float(np.max(high_p[a:b])),
            "low": float(np.min(low_p[a:b])),
            "close": float(close_p[b - 1]),
            "volume": float(np.sum(vol[a:b])),
            "rv": rv,
            "bv": bv,
            "rv_up": up,
            "rv_down": dn,
        }
    return out


def load_raw_bitcoin(data_dir: str | Path | None = None, last_day: str = "2026-12-22") -> dict[str, Any]:
    """Load raw daily, 5-minute, and 1-hour Bitstamp Bitcoin records."""
    base = resolve_data_dir(data_dir)
    daily_path = base / "forecast-models" / "round2" / "bitstamp.json"
    m5_path = base / "round4" / "shared-data" / "btc-5min.npz"
    h1_path = base / "round4" / "shared-data" / "btc-1h.npz"
    for req in (daily_path, m5_path, h1_path):
        if not req.exists():
            raise FileNotFoundError(f"Missing required dataset file: {req}")

    with daily_path.open(encoding="utf-8") as fh:
        table = json.load(fh)
    days = [d for d in sorted(table) if "2012-01-01" <= d <= last_day]
    ohlc = np.array([table[d][:4] for d in days], dtype=np.float64)
    m5 = {k: v for k, v in np.load(m5_path).items()}
    h1 = {k: v for k, v in np.load(h1_path).items()}
    return {"days": days, "ohlc": ohlc, "m5": m5, "h1": h1, "last_day": last_day}


def corrupt_raw_bitcoin_after(raw: dict[str, Any], cutoff_day: str, seed: int = 20261226) -> dict[str, Any]:
    """Overwrite every raw observation strictly after cutoff_day with synthetic noise."""
    rng = np.random.default_rng(seed)
    limit_ts = _sec_utc(cutoff_day) + 86400
    days = list(raw["days"])
    ohlc = raw["ohlc"].copy()
    late_d = np.array([d > cutoff_day for d in days])
    n_late = int(late_d.sum())
    if n_late > 0:
        base_c = np.exp(rng.normal(6.0, 2.5, n_late))
        ohlc[late_d] = np.column_stack(
            [
                base_c,
                base_c * np.exp(np.abs(rng.normal(0.4, 0.8, n_late)) + 0.1),
                base_c * np.exp(-np.abs(rng.normal(0.4, 0.8, n_late)) - 0.1),
                base_c * np.exp(rng.normal(0.0, 0.4, n_late)),
            ]
        )

    def _corrupt_bars(bars: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
        out = {k: v.copy() for k, v in bars.items()}
        late = out["ts"] >= limit_ts
        m = int(late.sum())
        if m > 0:
            c = np.exp(rng.normal(6.0, 2.5, m))
            out["open"][late] = c
            out["high"][late] = c * 2.4
            out["low"][late] = c * 0.35
            out["close"][late] = c * 1.15
            if "volume" in out:
                out["volume"][late] = rng.uniform(1.0, 1e7, m)
        return out

    return {
        "days": days,
        "ohlc": ohlc,
        "m5": _corrupt_bars(raw["m5"]),
        "h1": _corrupt_bars(raw["h1"]),
        "last_day": raw["last_day"],
    }


def build_asset_panel(
    name: str,
    days: list[str],
    close: np.ndarray,
    open_p: np.ndarray | None = None,
    high: np.ndarray | None = None,
    low: np.ndarray | None = None,
    volume: np.ndarray | None = None,
    intra_rv: np.ndarray | None = None,
    intra_bv: np.ndarray | None = None,
    intra_up: np.ndarray | None = None,
    intra_down: np.ndarray | None = None,
    horizons: tuple[int, int, int] = (7, 14, 30),
    horizon_eff: tuple[int, int, int] | None = None,
    terminal_censor_limit: str | None = None,
    fresh: np.ndarray | None = None,
) -> dict[str, Any]:
    """Build causal 12-channel sequence inputs, flat summaries, HAR features, and multi-horizon targets.

    Every feature at row t uses strictly observations at indices <= t.
    Only target arrays (prefixed with y_) inspect future rows t+1..t+H.
    """
    n = len(days)
    heff = horizons if horizon_eff is None else horizon_eff
    c = np.asarray(close, dtype=np.float64)
    p = np.log(np.maximum(c, 1e-12))
    ret = np.r_[0.0, np.diff(p)]
    if fresh is not None:
        fresh_arr = np.asarray(fresh, dtype=bool)
    else:
        fresh_arr = np.ones(n, dtype=bool)

    r2_ewm = pd.Series(ret * ret).ewm(halflife=30, min_periods=20).mean().to_numpy()
    sigma_1 = np.sqrt(np.maximum(r2_ewm, 1e-8))
    a = np.log(np.maximum(sigma_1 * sigma_1, 1e-10))
    sigma_7 = np.sqrt(np.maximum(pd.Series(ret * ret).rolling(7, min_periods=5).mean().to_numpy(), 1e-8))
    sigma_21 = np.sqrt(np.maximum(pd.Series(ret * ret).rolling(21, min_periods=14).mean().to_numpy(), 1e-8))
    sigma_63 = np.sqrt(np.maximum(pd.Series(ret * ret).rolling(63, min_periods=30).mean().to_numpy(), 1e-8))

    have_hl = high is not None and low is not None
    if have_hl:
        lh = np.log(np.maximum(np.asarray(high, dtype=np.float64), 1e-12))
        ll = np.log(np.maximum(np.asarray(low, dtype=np.float64), 1e-12))
        hl_span = np.maximum(lh - ll, 0.0)
        if open_p is not None:
            lo = np.log(np.maximum(np.asarray(open_p, dtype=np.float64), 1e-12))
            gk = np.maximum(0.5 * (lh - ll) ** 2 - (2.0 * np.log(2.0) - 1.0) * (p - lo) ** 2, 1e-8)
        else:
            gk = np.maximum((lh - ll) ** 2 / (4.0 * np.log(2.0)), 1e-8)
    else:
        lh = p
        ll = p
        hl_span = np.abs(ret)
        gk = np.maximum(ret * ret, 1e-8)

    log_gk = np.log(gk)
    log_gk_7 = np.log(np.maximum(pd.Series(gk).rolling(7, min_periods=5).mean().to_numpy(), 1e-8))
    log_gk_30 = np.log(np.maximum(pd.Series(gk).rolling(30, min_periods=20).mean().to_numpy(), 1e-8))

    if volume is not None:
        v = np.asarray(volume, dtype=np.float64)
        v_clean = np.where(v > 0.0, v, np.nan)
        v_usual = pd.Series(v_clean).rolling(30, min_periods=15).mean().shift(1).to_numpy()
        with np.errstate(divide="ignore", invalid="ignore"):
            vol_surp = np.where(
                np.isfinite(v_clean) & np.isfinite(v_usual) & (v_usual > 0.0),
                np.clip(np.log(v_clean / v_usual), -4.0, 4.0),
                0.0,
            )
    else:
        vol_surp = np.zeros(n, dtype=np.float64)

    have_intra = intra_rv is not None
    if have_intra:
        irv = np.asarray(intra_rv, dtype=np.float64)
        ibv = np.asarray(intra_bv if intra_bv is not None else intra_rv, dtype=np.float64)
        iup = np.asarray(intra_up if intra_up is not None else 0.5 * irv, dtype=np.float64)
        idn = np.asarray(intra_down if intra_down is not None else 0.5 * irv, dtype=np.float64)
        ok_i = np.isfinite(irv) & (irv > 0.0)
        intra_rv_rel = np.where(ok_i, 0.5 * (np.log(np.maximum(irv, 1e-8)) - a), 0.0)
        intra_jump = np.where(
            ok_i & np.isfinite(ibv) & (ibv > 0.0),
            np.clip(np.log(np.maximum(irv, 1e-8) / np.maximum(ibv, 1e-8)), -2.0, 4.0),
            0.0,
        )
        intra_skew = np.where(
            ok_i,
            np.clip((iup - idn) / np.maximum(irv, 1e-8), -1.0, 1.0),
            0.0,
        )
        irv_7 = pd.Series(np.where(ok_i, irv, np.nan)).rolling(7, min_periods=5).mean().to_numpy()
        intra_rv_7_rel = np.where(np.isfinite(irv_7) & (irv_7 > 0.0), 0.5 * (np.log(np.maximum(irv_7, 1e-8)) - a), 0.0)
        base_rvar = np.where(ok_i, irv, gk)
    else:
        intra_rv_rel = np.zeros(n, dtype=np.float64)
        intra_jump = np.zeros(n, dtype=np.float64)
        intra_skew = np.zeros(n, dtype=np.float64)
        intra_rv_7_rel = np.zeros(n, dtype=np.float64)
        base_rvar = np.maximum(ret * ret, 1e-8) if not have_hl else gk

    s1_safe = sigma_1 + 1e-6
    p_ser = pd.Series(p)
    dd_21 = (p - p_ser.rolling(21, min_periods=10).max().to_numpy()) / (s1_safe * np.sqrt(21.0))
    ru_21 = (p - p_ser.rolling(21, min_periods=10).min().to_numpy()) / (s1_safe * np.sqrt(21.0))
    dd_63 = (p - p_ser.rolling(63, min_periods=25).max().to_numpy()) / (s1_safe * np.sqrt(63.0))

    seq = np.column_stack(
        [
            np.clip(ret / s1_safe, -8.0, 8.0),
            np.clip(np.abs(ret) / s1_safe, 0.0, 8.0),
            np.clip(np.minimum(ret, 0.0) / s1_safe, -8.0, 0.0),
            np.clip(dd_21, -6.0, 0.0),
            np.clip(ru_21, 0.0, 6.0),
            np.clip(np.log((sigma_7 + 1e-6) / s1_safe), -3.0, 3.0),
            np.clip(hl_span / s1_safe, 0.0, 10.0),
            np.clip(0.5 * (log_gk - a), -4.0, 4.0),
            vol_surp,
            np.clip(intra_rv_rel, -4.0, 4.0),
            intra_jump,
            intra_skew,
        ]
    ).astype(np.float32)

    ret_7 = (p - p_ser.shift(7).to_numpy()) / (s1_safe * np.sqrt(7.0))
    ret_21 = (p - p_ser.shift(21).to_numpy()) / (s1_safe * np.sqrt(21.0))
    ret_30 = (p - p_ser.shift(30).to_numpy()) / (s1_safe * np.sqrt(30.0))
    ret_63 = (p - p_ser.shift(63).to_numpy()) / (s1_safe * np.sqrt(63.0))
    neg_1 = np.minimum(ret, 0.0)
    neg_7 = pd.Series(neg_1).rolling(7, min_periods=5).sum().to_numpy()

    summary = np.column_stack(
        [
            seq[:, 0],
            np.clip(ret_7, -6.0, 6.0),
            np.clip(ret_21, -6.0, 6.0),
            np.clip(ret_63, -6.0, 6.0),
            seq[:, 1],
            seq[:, 2],
            np.clip(neg_7 / (s1_safe * np.sqrt(7.0)), -6.0, 0.0),
            seq[:, 5],
            np.clip(np.log((sigma_21 + 1e-6) / s1_safe), -3.0, 3.0),
            np.clip(np.log((sigma_63 + 1e-6) / s1_safe), -3.0, 3.0),
            seq[:, 3],
            np.clip(dd_63, -6.0, 0.0),
            seq[:, 4],
            seq[:, 6],
            seq[:, 7],
            np.clip(0.5 * (log_gk_7 - a), -4.0, 4.0),
            vol_surp,
            seq[:, 9],
        ]
    ).astype(np.float32)

    har = np.column_stack(
        [
            log_gk,
            log_gk_7,
            log_gk_30,
            neg_1,
            neg_7,
            np.clip(ret / s1_safe, -6.0, 6.0),
            np.clip(ret_7, -6.0, 6.0),
            np.clip(ret_30, -6.0, 6.0),
            np.clip(intra_rv_rel, -4.0, 4.0),
            np.clip(intra_rv_7_rel, -4.0, 4.0),
        ]
    ).astype(np.float32)

    # Trailing anchors for Q2 (log span and log mean realized variance across H)
    span_trail_30 = pd.Series(hl_span).rolling(30, min_periods=20).mean().to_numpy()
    rvar_trail_30 = pd.Series(base_rvar).rolling(30, min_periods=20).mean().to_numpy()
    anchor_span = np.column_stack(
        [np.log(np.maximum(span_trail_30 * np.sqrt(he), 1e-4)) for he in heff]
    ).astype(np.float32)
    anchor_rvar = np.column_stack(
        [np.log(np.maximum(rvar_trail_30, 1e-7)) for _ in heff]
    ).astype(np.float32)

    # Future targets across H in horizons
    nh = len(horizons)
    y_bin = np.full((n, nh, 3), np.nan, dtype=np.float32)  # [1.5*sigma, 15%, 20%]
    y_span = np.full((n, nh), np.nan, dtype=np.float32)
    y_hl_span = np.full((n, nh), np.nan, dtype=np.float32)
    y_rvar = np.full((n, nh), np.nan, dtype=np.float32)
    y_dir3 = np.full((n, nh), -1, dtype=np.int64)  # 0=Bounded, 1=Up, 2=Down, -1=unknown
    y_whipsaw = np.full((n, nh), np.nan, dtype=np.float32)
    known_day = np.full((n, nh), "9999-12-31", dtype="<U10")

    days_arr = np.asarray(days, dtype="<U10")
    days_dt = pd.to_datetime(days_arr)
    censor_dt = pd.Timestamp(terminal_censor_limit) if terminal_censor_limit else None

    for hi, (h_bars, h_e) in enumerate(zip(horizons, heff)):
        for t in range(n):
            if not np.isfinite(sigma_1[t]):
                continue
            end_idx = t + h_bars
            if end_idx >= n:
                if censor_dt is not None and t + 1 < n and (days_dt[t] + pd.Timedelta(days=int(h_bars))) <= censor_dt:
                    end_idx = n - 1
                    k_day = (days_dt[t] + pd.Timedelta(days=int(h_bars))).strftime("%Y-%m-%d")
                else:
                    continue
            else:
                k_day = days[end_idx]

            seg_p = p[t + 1 : end_idx + 1]
            deltas = seg_p - p[t]
            max_abs = float(np.max(np.abs(deltas)))
            sig_h = float(sigma_1[t] * np.sqrt(h_e))
            thr_sig = 1.5 * sig_h

            y_bin[t, hi, 0] = float(max_abs >= thr_sig)
            y_bin[t, hi, 1] = float(max_abs >= 0.15)
            y_bin[t, hi, 2] = float(max_abs >= 0.20)

            y_span[t, hi] = float(max(np.max(seg_p) - np.min(seg_p), 1e-4))
            if have_hl:
                y_hl_span[t, hi] = float(
                    max(np.max(lh[t + 1 : end_idx + 1]) - np.min(ll[t + 1 : end_idx + 1]), 1e-4)
                )
            else:
                y_hl_span[t, hi] = y_span[t, hi]
            y_rvar[t, hi] = float(max(np.mean(base_rvar[t + 1 : end_idx + 1]), 1e-7))

            up_hits = np.flatnonzero(deltas >= thr_sig)
            dn_hits = np.flatnonzero(deltas <= -thr_sig)
            has_up = len(up_hits) > 0
            has_dn = len(dn_hits) > 0
            y_whipsaw[t, hi] = float(has_up and has_dn)
            if not has_up and not has_dn:
                y_dir3[t, hi] = 0
            elif has_up and (not has_dn or int(up_hits[0]) < int(dn_hits[0])):
                y_dir3[t, hi] = 1
            else:
                y_dir3[t, hi] = 2
            known_day[t, hi] = k_day

    # Sub-window profile targets for SEQ2SEQ_WINDOW_TDNN: [1..h0], [h0+1..h1], [h1+1..h2]
    h0, h1, h2 = horizons
    sub_bounds = ((1, h0, heff[0]), (h0 + 1, h1, max(1, heff[1] - heff[0])), (h1 + 1, h2, max(1, heff[2] - heff[1])))
    y_sub_span = np.full((n, 3), np.nan, dtype=np.float32)
    y_sub_rvar = np.full((n, 3), np.nan, dtype=np.float32)
    y_sub_up = np.full((n, 3), np.nan, dtype=np.float32)
    y_sub_dn = np.full((n, 3), np.nan, dtype=np.float32)
    for m_idx, (s_a, s_b, s_eff) in enumerate(sub_bounds):
        for t in range(n):
            if not np.isfinite(sigma_1[t]) or t + s_b >= n:
                continue
            base_p = p[t + s_a - 1]
            sub_p = p[t + s_a : t + s_b + 1]
            sub_d = sub_p - base_p
            thr_m = 1.5 * float(sigma_1[t] * np.sqrt(s_eff))
            y_sub_span[t, m_idx] = float(max(np.max(sub_p) - np.min(sub_p), 1e-4))
            y_sub_rvar[t, m_idx] = float(max(np.mean(base_rvar[t + s_a : t + s_b + 1]), 1e-7))
            y_sub_up[t, m_idx] = float(np.max(sub_d) >= thr_m)
            y_sub_dn[t, m_idx] = float(np.min(sub_d) <= -thr_m)

    return {
        "name": name,
        "days": days_arr,
        "log_price": p,
        "ret": ret,
        "sigma_1": sigma_1,
        "a": a,
        "seq": seq,
        "summary": summary,
        "har": har,
        "anchor_span": anchor_span,
        "anchor_rvar": anchor_rvar,
        "y_bin": y_bin,
        "y_span": y_span,
        "y_hl_span": y_hl_span,
        "y_rvar": y_rvar,
        "y_dir3": y_dir3,
        "y_whipsaw": y_whipsaw,
        "y_sub_span": y_sub_span,
        "y_sub_rvar": y_sub_rvar,
        "y_sub_up": y_sub_up,
        "y_sub_dn": y_sub_dn,
        "known_day": known_day,
        "horizons": horizons,
        "horizon_eff": heff,
        "fresh": fresh_arr,
        "have_intra": have_intra,
    }


def build_bitcoin_panel(raw: dict[str, Any]) -> dict[str, Any]:
    """Assemble the primary Bitcoin UTC daily + 5-minute + 1-hour multi-resolution panel."""
    days = list(raw["days"])
    ohlc = raw["ohlc"]
    m5_daily = aggregate_intraday_bars(raw["m5"], 300)
    h1_daily = aggregate_intraday_bars(raw["h1"], 3600)

    n = len(days)
    vol = np.full(n, np.nan)
    irv = np.full(n, np.nan)
    ibv = np.full(n, np.nan)
    iup = np.full(n, np.nan)
    idn = np.full(n, np.nan)

    for i, d in enumerate(days):
        if d in h1_daily:
            vol[i] = h1_daily[d]["volume"]
        if d in m5_daily:
            m = m5_daily[d]
            irv[i] = m["rv"]
            ibv[i] = m["bv"]
            iup[i] = m["rv_up"]
            idn[i] = m["rv_down"]
            if not np.isfinite(vol[i]):
                vol[i] = m["volume"]
        elif d in h1_daily:
            h = h1_daily[d]
            irv[i] = h["rv"]
            ibv[i] = h["bv"]
            iup[i] = h["rv_up"]
            idn[i] = h["rv_down"]

    return build_asset_panel(
        name="BTC",
        days=days,
        open_p=ohlc[:, 0],
        high=ohlc[:, 1],
        low=ohlc[:, 2],
        close=ohlc[:, 3],
        volume=vol,
        intra_rv=irv,
        intra_bv=ibv,
        intra_up=iup,
        intra_down=idn,
    )


def load_bitcoin(data_dir: str | Path | None = None, last_day: str = "2026-12-22") -> dict[str, Any]:
    """Convenience loader for the primary Bitcoin multi-resolution panel."""
    return build_bitcoin_panel(load_raw_bitcoin(data_dir=data_dir, last_day=last_day))


def _build_hourly_coin_panel(name: str, bars: dict[str, np.ndarray], last_day: str = "2026-12-22") -> dict[str, Any]:
    daily = aggregate_intraday_bars(bars, 3600)
    valid_days = [d for d in sorted(daily) if d <= last_day]
    if not valid_days:
        raise ValueError(f"No complete hourly days for {name}")
    grid = pd.date_range(valid_days[0], valid_days[-1], freq="D").strftime("%Y-%m-%d").tolist()
    n = len(grid)
    open_p = np.full(n, np.nan)
    high = np.full(n, np.nan)
    low = np.full(n, np.nan)
    close = np.full(n, np.nan)
    vol = np.full(n, np.nan)
    irv = np.full(n, np.nan)
    ibv = np.full(n, np.nan)
    iup = np.full(n, np.nan)
    idn = np.full(n, np.nan)
    fresh = np.zeros(n, dtype=bool)

    for i, d in enumerate(grid):
        if d in daily:
            row = daily[d]
            open_p[i] = row["open"]
            high[i] = row["high"]
            low[i] = row["low"]
            close[i] = row["close"]
            vol[i] = row["volume"]
            irv[i] = row["rv"]
            ibv[i] = row["bv"]
            iup[i] = row["rv_up"]
            idn[i] = row["rv_down"]
            fresh[i] = True

    close_s = pd.Series(close).ffill().to_numpy()
    open_s = np.where(np.isfinite(open_p), open_p, close_s)
    high_s = np.where(np.isfinite(high), high, close_s)
    low_s = np.where(np.isfinite(low), low, close_s)
    censor = last_day if grid[-1] < "2026-11-22" else None
    panel = build_asset_panel(
        name=name,
        days=grid,
        open_p=open_s,
        high=high_s,
        low=low_s,
        close=close_s,
        volume=vol,
        intra_rv=irv,
        intra_bv=ibv,
        intra_up=iup,
        intra_down=idn,
        terminal_censor_limit=censor,
        fresh=fresh,
    )
    panel["delisted_early"] = bool(grid[-1] < "2026-11-01")
    return panel


def load_five_major_coins(data_dir: str | Path | None = None, last_day: str = "2026-12-22") -> dict[str, dict[str, Any]]:
    """Load the 5 major Bitstamp hourly coins (ETH, LTC, XRP, BCH, XLM)."""
    base = resolve_data_dir(data_dir)
    shared = base / "round4" / "shared-data"
    out: dict[str, dict[str, Any]] = {}
    for coin in FIVE_COINS:
        path = shared / f"{coin}-1h.npz"
        if not path.exists():
            raise FileNotFoundError(f"Missing required coin file: {path}")
        bars = {k: v for k, v in np.load(path).items()}
        out[coin.upper()] = _build_hourly_coin_panel(coin.upper(), bars, last_day=last_day)
    return out


def load_binance_hourly_pool(data_dir: str | Path | None = None, last_day: str = "2026-12-22") -> dict[str, dict[str, Any]]:
    """Load the 16 Round-5 hourly Binance USDT pairs (including delisted BCC, VEN, EOS, ICX)."""
    base = resolve_data_dir(data_dir)
    bdir = base / "round5" / "neural" / "data" / "binance"
    if not bdir.exists():
        raise FileNotFoundError(f"Missing Binance hourly directory: {bdir}")
    out: dict[str, dict[str, Any]] = {}
    for path in sorted(bdir.glob("*-1h.npz")):
        sym = path.name[:-7]
        bars = {k: v for k, v in np.load(path).items()}
        out[sym] = _build_hourly_coin_panel(sym, bars, last_day=last_day)
    return out


def load_global_98_markets(data_dir: str | Path | None = None) -> dict[str, dict[str, Any]]:
    """Load all 98 Yahoo Finance global market series on their native exchange sessions."""
    base = resolve_data_dir(data_dir)
    mdir = base / "round9" / "data"
    if not mdir.exists():
        raise FileNotFoundError(f"Missing global markets directory: {mdir}")
    files = sorted(mdir.glob("*.json"))
    if not files:
        raise FileNotFoundError(f"No market JSON files found in: {mdir}")

    out: dict[str, dict[str, Any]] = {}
    for path in files:
        with path.open(encoding="utf-8") as fh:
            q = json.load(fh)["chart"]["result"][0]
        tz = q["meta"]["exchangeTimezoneName"]
        idx = (
            pd.to_datetime(q["timestamp"], unit="s", utc=True)
            .tz_convert(tz)
            .tz_localize(None)
            .normalize()
        )
        quote = q["indicators"]["quote"][0]
        raw_c = pd.Series(quote["close"], idx, dtype=float)
        adj_list = q["indicators"].get("adjclose", [{}])
        adj_c = pd.Series(adj_list[0].get("adjclose") or quote["close"], idx, dtype=float)
        raw_o = pd.Series(quote.get("open") or quote["close"], idx, dtype=float)
        raw_h = pd.Series(quote.get("high") or quote["close"], idx, dtype=float)
        raw_l = pd.Series(quote.get("low") or quote["close"], idx, dtype=float)
        raw_v = pd.Series(quote.get("volume") or np.zeros(len(idx)), idx, dtype=float)

        df = pd.DataFrame(
            {"c": raw_c, "adj": adj_c, "o": raw_o, "h": raw_h, "l": raw_l, "v": raw_v}
        )
        df = df.dropna(subset=["c", "adj"])
        df = df[(df["c"] > 0.0) & (df["adj"] > 0.0)]
        df = df[~df.index.duplicated(keep="last")].sort_index()
        if len(df) < 500:
            continue
        # Clip data errors (>30% single-session spike on indices/FX/funds) consistently on returns
        ratio = df["adj"] / df["c"]
        adj_o = (df["o"].where(df["o"] > 0, df["c"]) * ratio).to_numpy()
        adj_h = (df["h"].where(df["h"] > 0, df["c"]) * ratio).to_numpy()
        adj_l = (df["l"].where(df["l"] > 0, df["c"]) * ratio).to_numpy()
        adj_close = df["adj"].to_numpy()
        adj_h = np.maximum.reduce([adj_h, adj_o, adj_close])
        adj_l = np.minimum.reduce([adj_l, adj_o, adj_close])
        days = df.index.strftime("%Y-%m-%d").tolist()

        stem = path.stem
        group = (
            "commodities"
            if stem.endswith("3DF")
            else "currencies"
            if (stem.endswith("3DX") or stem.startswith("DX-Y"))
            else "equity_indices"
            if (stem.startswith("5E") or stem.startswith("0000") or stem.startswith("3990"))
            else "funds"
        )
        panel = build_asset_panel(
            name=stem,
            days=days,
            open_p=adj_o,
            high=adj_h,
            low=adj_l,
            close=adj_close,
            volume=df["v"].fillna(0.0).to_numpy(),
            horizons=(5, 10, 21),
            horizon_eff=(5, 10, 21),
        )
        panel["asset_group"] = group
        out[stem] = panel
    return out


def load_binance_all_coins(
    data_dir: str | Path | None = None, last_day: str = "2026-12-22", min_obs: int = 250
) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    """Load all eligible Binance daily USDT histories including delisted/halted pairs."""
    base = resolve_data_dir(data_dir)
    cpath = base / "round11" / "data" / "coins.json"
    if not cpath.exists():
        raise FileNotFoundError(f"Missing Binance coins archive: {cpath}")
    with cpath.open(encoding="utf-8") as fh:
        raw = json.load(fh)

    all_bases = {sym[:-4] for sym in raw if sym.endswith("USDT")}
    panels: dict[str, dict[str, Any]] = {}
    excluded: list[str] = []
    split_segments = 0

    for sym, rec in sorted(raw.items()):
        if not sym.endswith("USDT"):
            continue
        b = sym[:-4]
        is_lev = any(
            b.endswith(suf) and (b[: -len(suf)] in all_bases or b == suf)
            for suf in ("UP", "DOWN", "BULL", "BEAR")
        ) or b in ("BULL", "BEAR")
        if b in STABLE_BASES or b in WRAPPED_BASES or b in CORE_EXCLUDED_BASES or is_lev:
            excluded.append(b)
            continue

        df = pd.DataFrame(
            {
                "c": rec["close"],
                "h": rec.get("high", rec["close"]),
                "l": rec.get("low", rec["close"]),
                "v": rec.get("volume", [0.0] * len(rec["days"])),
            },
            index=pd.to_datetime(rec["days"]),
            dtype=float,
        )
        df = df[df["c"] > 0.0]
        df = df[~df.index.duplicated(keep="last")].sort_index()
        df = df[df.index <= pd.Timestamp(last_day)]
        if len(df) < min_obs:
            continue

        # Split across multi-day relisting redenominations (>3x jump across >=3 day trading halt)
        lp = np.log(df["c"].to_numpy())
        gaps = df.index.to_series().diff().dt.days.fillna(1).to_numpy()
        jumps = np.abs(np.r_[0.0, np.diff(lp)])
        cuts = [0, *np.flatnonzero((gaps >= 3) & (jumps > np.log(3.0))).tolist(), len(df)]
        status = str(rec.get("status", "UNKNOWN"))

        for seg_i, (a, z) in enumerate(zip(cuts[:-1], cuts[1:])):
            if z - a < min_obs:
                continue
            if len(cuts) > 2:
                split_segments += 1
            sub = df.iloc[a:z]
            seg_name = f"{b}#{seg_i + 1}" if seg_i > 0 else b
            grid = pd.date_range(sub.index[0], sub.index[-1], freq="D")
            fresh = grid.isin(sub.index)
            sub_g = sub.reindex(grid)
            c_arr = sub_g["c"].ffill().to_numpy()
            h_arr = np.where(fresh, sub_g["h"].to_numpy(), c_arr)
            l_arr = np.where(fresh, sub_g["l"].to_numpy(), c_arr)
            h_arr = np.maximum(h_arr, c_arr)
            l_arr = np.minimum(l_arr, c_arr)
            v_arr = np.where(fresh, sub_g["v"].fillna(0.0).to_numpy(), np.nan)
            days = grid.strftime("%Y-%m-%d").tolist()
            delisted = bool(status != "TRADING" or days[-1] < "2026-12-01" or seg_i < len(cuts) - 2)
            censor = last_day if delisted else None
            panel = build_asset_panel(
                name=seg_name,
                days=days,
                high=h_arr,
                low=l_arr,
                close=c_arr,
                volume=v_arr,
                terminal_censor_limit=censor,
                fresh=fresh,
            )
            panel["status"] = status
            panel["delisted"] = delisted
            panels[seg_name] = panel

    meta = {
        "raw_pairs": len(raw),
        "eligible_histories": len(panels),
        "delisted_or_ended_histories": sum(1 for p in panels.values() if p["delisted"]),
        "active_histories": sum(1 for p in panels.values() if not p["delisted"]),
        "excluded_pairs": len(excluded),
        "split_relisting_segments": split_segments,
    }
    return panels, meta


def load_us_strategy_calendar(
    data_dir: str | Path | None = None, cut: str = "2026-12-23"
) -> pd.DataFrame:
    """Load the US trading-day strategy table (BTC at 16:00 NY, MSCI World, US Treasury bills)."""
    base = resolve_data_dir(data_dir)
    sdir = base / "round5" / "strategy" / "data"
    h1_path = base / "round4" / "shared-data" / "btc-1h.npz"
    daily_path = base / "forecast-models" / "round2" / "bitstamp.json"
    for req in (sdir / "y_SPY.json", sdir / "y_URTH.json", sdir / "y_5E990100-USD-STRD.json", sdir / "y_BIL.json", sdir / "btc-1h-tail.json", h1_path, daily_path):
        if not req.exists():
            raise FileNotFoundError(f"Missing strategy data file: {req}")

    def _yahoo(sym: str) -> pd.Series:
        with (sdir / f"y_{sym}.json").open(encoding="utf-8") as fh:
            r = json.load(fh)["chart"]["result"][0]
        ix = (
            pd.to_datetime(r["timestamp"], unit="s", utc=True)
            .tz_convert("America/New_York")
            .normalize()
            .tz_localize(None)
        )
        s = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], ix, dtype=float).dropna()
        return s[~s.index.duplicated(keep="last")][:cut]

    spy = _yahoo("SPY")
    cal = spy["2012-01-03":].index
    cal = cal[cal <= pd.Timestamp(cut)]

    z = np.load(h1_path)
    h = pd.Series(z["close"].astype(float), z["ts"].astype(np.int64))
    with (sdir / "btc-1h-tail.json").open(encoding="utf-8") as fh:
        tail = json.load(fh)["data"]["ohlc"]
    t_ser = pd.Series([float(b["close"]) for b in tail], [int(b["timestamp"]) for b in tail])
    h = pd.concat([h, t_ser[t_ser.index > h.index[-1]]]).sort_index()

    need = (cal + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC")
    ts = np.array([int(x.timestamp()) - 3600 for x in need], dtype=np.int64)
    pos = np.searchsorted(h.index.values, ts, side="right") - 1
    btc = pd.Series(np.where(pos >= 0, h.values[pos], np.nan), cal)

    urth = _yahoo("URTH")
    px = _yahoo("5E990100-USD-STRD").reindex(cal, method="ffill")
    msci = urth.reindex(cal)
    first_u = urth.index[0]
    msci[cal < first_u] = px[cal < first_u] / px[first_u] * urth[first_u]
    tbill = _yahoo("BIL").reindex(cal).ffill()

    return pd.DataFrame({"BTC": btc.ffill(), "MSCI": msci.ffill(), "TBILL": tbill})


def simulate_panel(n_days: int = 1600, seed: int = 16) -> dict[str, Any]:
    """Deterministic synthetic series with volatility compression before large breakouts."""
    rng = np.random.default_rng(seed)
    days = pd.date_range("2015-01-01", periods=n_days, freq="D").strftime("%Y-%m-%d").tolist()
    log_var = np.full(n_days, -6.8)
    ret = np.zeros(n_days)
    vol = np.zeros(n_days)
    irv = np.zeros(n_days)
    ibv = np.zeros(n_days)
    iup = np.zeros(n_days)
    idn = np.zeros(n_days)
    squeeze = 0
    for t in range(1, n_days):
        log_var[t] = -6.8 + 0.90 * (log_var[t - 1] + 6.8) + rng.normal(0.0, 0.22)
        if log_var[t] < -7.25:
            squeeze += 1
        else:
            squeeze = max(0, squeeze - 1)
        burst = 2.4 if squeeze >= 5 and rng.random() < 0.28 else 1.0
        sd = np.exp(0.5 * log_var[t]) * burst
        r_intra = rng.standard_t(df=5, size=24) * (sd / np.sqrt(24.0 * 5.0 / 3.0))
        ret[t] = float(np.sum(r_intra))
        irv[t] = float(max(np.sum(r_intra**2), 1e-8))
        ibv[t] = float(max((np.pi / 2.0) * (24.0 / 23.0) * np.sum(np.abs(r_intra[1:]) * np.abs(r_intra[:-1])), 1e-8))
        iup[t] = float(max(np.sum(np.maximum(r_intra, 0.0) ** 2), 1e-9))
        idn[t] = float(max(np.sum(np.minimum(r_intra, 0.0) ** 2), 1e-9))
        vol[t] = float(np.exp(rng.normal(8.0, 0.4) + (0.6 if squeeze >= 4 else 0.0)))
    irv[0] = ibv[0] = 1e-3
    iup[0] = idn[0] = 5e-4
    vol[0] = np.exp(8.0)
    close = 1000.0 * np.exp(np.cumsum(ret))
    open_p = np.r_[close[0], close[:-1]]
    span = np.maximum(np.abs(ret) * 1.35, np.sqrt(irv) * 1.1)
    high = np.maximum(open_p, close) * np.exp(0.5 * span)
    low = np.minimum(open_p, close) * np.exp(-0.5 * span)
    return build_asset_panel(
        "SIM",
        days,
        close=close,
        open_p=open_p,
        high=high,
        low=low,
        volume=vol,
        intra_rv=irv,
        intra_bv=ibv,
        intra_up=iup,
        intra_down=idn,
    )


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", default=None, help="External dataset root (or POWSEC_DATA_DIR)")
    args = ap.parse_args()
    btc = load_bitcoin(args.data_dir)
    print(
        f"BTC panel ready: {len(btc['days'])} days ({btc['days'][0]} .. {btc['days'][-1]}), "
        f"seq={btc['seq'].shape}, summary={btc['summary'].shape}, har={btc['har'].shape}"
    )
