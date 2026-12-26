#!/usr/bin/env python3
"""Round 19: causal multi-asset & cross-market loader, unified self-financing ledger, and statistical tests.

Data path resolution (zero hardcoded machine-local home paths):
  1. Explicit --data-root CLI argument
  2. Environment variable POWSEC_DATA_ROOT
  3. Zero-data startup and ledger/VWAP regression checks via --check

Asset codes (primary 3-asset portfolio):
  0 = Bitcoin (BTC, 20 bp per-side fee)
  1 = World equities (MSCI World, 5 bp per-side fee)
  2 = Short-term US Treasury bills (TBILL, 2 bp per-side fee)
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Any
import warnings

for _env_var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ASSETS = ("BTC", "MSCI", "TBILL")
COST = np.array([0.0020, 0.0005, 0.0002], dtype=np.float64)
START_CAPITAL = 100_000.0
BASE_SEED = 20261227
VAL_SEEDS = (0, 1, 2)
HOLDOUT_SEEDS = tuple(range(9))

PRICE_FEATURE_NAMES = [
    "ret_1w",
    "ret_1m",
    "ret_3m",
    "ret_6m",
    "ret_1y",
    "ret_2y",
    "dist_1y_high",
    "dist_2y_high",
    "dist_2y_low",
    "vol_1m_vs_1y",
    "vol_3m_vs_2y",
    "days_since_1y_high",
    "dist_ma200",
    "mom_3m_minus_1y",
]

INTRADAY_FEATURE_NAMES = [
    "btc_vol_surprise",
    "btc_intra_rv_ratio",
    "btc_vwap_close_gap",
]

CROSS_ASSET_FEATURE_NAMES = [
    "msci_mom63",
    "msci_mom252",
    "msci_d200",
    "msci_vol",
    "rel_btc_msci_21d",
]

MACRO_FEATURE_NAMES = [
    "RISK.stress",
    "RISK.stress21",
    "RISK.credit",
    "RATES.dollar",
    "RATES.slope",
    "LIQ.m2",
]

STATE_FEATURE_NAMES = (
    PRICE_FEATURE_NAMES
    + INTRADAY_FEATURE_NAMES
    + CROSS_ASSET_FEATURE_NAMES
    + MACRO_FEATURE_NAMES
)

UNIV_FEATURE_NAMES = PRICE_FEATURE_NAMES + [
    "ewma_vol_vs_med",
    "downside_asymmetry_63d",
]

SEQ_CHANNEL_NAMES = [
    "btc_logret",
    "msci_logret",
    "btc_vol5",
    "btc_vol21",
    "btc_dd252",
    "risk_stress",
    "risk_stress21",
    "rates_dollar",
]

MAJOR_COINS = ("BTC", "ETH", "LTC", "XRP", "BCH", "XLM")
STABLE_EXCL = frozenset(
    "USDC TUSD PAX BUSD USDP FDUSD DAI SUSD USDS USDSB UST USTC USD1 USDE XUSD BFUSD RLUSD AEUR "
    "EURI EUR GBP AUD TRY BRL RUB UAH NGN ZAR JPY BIDR IDRT BVND BKRW VAI EURS USDSOLD PYUSD U "
    "USDD GUSD LUSD FRAX KGST RWUSD USDEB".split()
)
WRAPPED_EXCL = frozenset("WNXM PAXG XAUT WBTC WBETH BNSOL BTCB BETH WSTETH CBBTC WAXL_".split())
FIVE_EXCL = frozenset({"ETH", "LTC", "XRP", "BCH", "XLM", "BTC", "BCC", "BCHABC", "BCHSV"})


def sha256_file(path: Path) -> str:
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def verify_plan_seal(directory: Path = HERE) -> str:
    """Verify that PLAN.txt matches line 1 of HASHES.txt before running experiments."""
    plan_path = directory / "PLAN.txt"
    hashes_path = directory / "HASHES.txt"
    if not plan_path.exists() or not hashes_path.exists():
        raise FileNotFoundError("Missing PLAN.txt or HASHES.txt pre-registration seal.")
    first_line = hashes_path.read_text(encoding="utf-8").splitlines()[0].strip()
    parts = first_line.split()
    if len(parts) < 2 or parts[1] != "PLAN.txt":
        raise RuntimeError(f"Line 1 of HASHES.txt must seal PLAN.txt, got: {first_line!r}")
    actual = sha256_file(plan_path)
    if actual != parts[0]:
        raise RuntimeError(f"PLAN.txt SHA-256 mismatch: expected {parts[0]}, got {actual}")
    return actual


def resolve_data_root(cli_root: str | None = None) -> Path:
    """Resolve read-only cached research data directory from CLI or POWSEC_DATA_ROOT."""
    raw = cli_root or os.environ.get("POWSEC_DATA_ROOT", "").strip()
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
# Unified Step-Local Prefix-Invariant Self-Financing Fee & Wealth Ledger
# ---------------------------------------------------------------------------

def normalize_simplex(W: np.ndarray) -> np.ndarray:
    """Project non-negative weight rows onto the unit simplex cleanly."""
    W = np.asarray(W, dtype=np.float64)
    if W.ndim == 1:
        pos = W.astype(np.int64)
        out = np.zeros((len(pos), 3), dtype=np.float64)
        out[np.arange(len(pos)), pos] = 1.0
        return out
    clipped = np.clip(np.nan_to_num(W, nan=0.0, posinf=1.0, neginf=0.0), 0.0, None)
    row_sums = clipped.sum(axis=1, keepdims=True)
    fallback = np.zeros_like(clipped)
    fallback[:, -1] = 1.0
    return np.where(row_sums > 1e-12, clipped / np.maximum(row_sums, 1e-12), fallback)


def solve_self_financing_post_value(
    held: np.ndarray,
    w_target: np.ndarray,
    cost: np.ndarray = COST,
) -> float:
    """Closed-form piecewise-linear root V_post in [0, V] for exact cash-clearing rebalance.

    Solves:
      sum_j max(0, w_j * V_post - h_j) / (1 - c_j)
        = sum_i (1 - c_i) * max(0, h_i - w_i * V_post)
    """
    v_pre = float(held.sum())
    if v_pre <= 0.0:
        return 0.0
    inv_buy = 1.0 / (1.0 - cost)
    net_sell = 1.0 - cost

    def net_cash_deficit(val: float) -> float:
        diff = w_target * val - held
        buy_cash = float(np.sum(np.maximum(diff, 0.0) * inv_buy))
        sell_cash = float(np.sum(np.maximum(-diff, 0.0) * net_sell))
        return buy_cash - sell_cash

    if abs(net_cash_deficit(v_pre)) <= 1e-15 * v_pre:
        return v_pre

    pts = [0.0, v_pre]
    for h_i, w_i in zip(held, w_target):
        if w_i > 1e-15:
            bp = float(h_i / w_i)
            if 0.0 < bp < v_pre:
                pts.append(bp)
    pts_sorted = sorted(set(pts))

    lo, hi = 0.0, v_pre
    for left, right in zip(pts_sorted[:-1], pts_sorted[1:]):
        f_left = net_cash_deficit(left)
        f_right = net_cash_deficit(right)
        if f_left <= 0.0 <= f_right:
            lo, hi = left, right
            break

    if hi - lo <= 1e-15 * max(1.0, v_pre):
        return 0.5 * (lo + hi)

    mid = 0.5 * (lo + hi)
    buy_mask = (w_target * mid) > held
    sell_mask = (w_target * mid) < held
    slope = float(np.sum(w_target[buy_mask] * inv_buy[buy_mask]) + np.sum(w_target[sell_mask] * net_sell[sell_mask]))
    rhs = float(np.sum(held[buy_mask] * inv_buy[buy_mask]) + np.sum(held[sell_mask] * net_sell[sell_mask]))
    if slope <= 1e-15:
        return v_pre
    return float(np.clip(rhs / slope, lo, hi))


def solve_self_financing_batch(
    held_mat: np.ndarray,
    w_mat: np.ndarray,
    cost: np.ndarray = COST,
) -> np.ndarray:
    """Vectorized exact closed-form piecewise-linear solver across M parallel portfolios."""
    v_pre = held_mat.sum(axis=1)
    m_rows, n_assets = held_mat.shape
    inv_buy = (1.0 / (1.0 - cost))[None, :]
    net_sell = (1.0 - cost)[None, :]

    with np.errstate(divide="ignore", invalid="ignore"):
        ratios = np.where(w_mat > 1e-15, held_mat / np.maximum(w_mat, 1e-30), v_pre[:, None])
    ratios = np.clip(ratios, 0.0, v_pre[:, None])
    pts = np.sort(np.column_stack([np.zeros(m_rows), ratios, v_pre]), axis=1)  # [M, A+2]

    # Evaluate F at all breakpoints [M, K, A]
    diff_pts = w_mat[:, None, :] * pts[:, :, None] - held_mat[:, None, :]
    f_pts = (
        np.maximum(diff_pts, 0.0) * inv_buy[:, None, :]
        - np.maximum(-diff_pts, 0.0) * net_sell[:, None, :]
    ).sum(axis=2)

    bracket = (f_pts[:, :-1] <= 1e-14) & (f_pts[:, 1:] >= -1e-14)
    seg_idx = np.argmax(bracket, axis=1)
    row_idx = np.arange(m_rows)
    lo = pts[row_idx, seg_idx]
    hi = pts[row_idx, seg_idx + 1]
    mid = 0.5 * (lo + hi)

    buy_mask = (w_mat * mid[:, None]) > held_mat
    sell_mask = (w_mat * mid[:, None]) < held_mat
    slope = (
        np.where(buy_mask, w_mat * inv_buy, 0.0).sum(axis=1)
        + np.where(sell_mask, w_mat * net_sell, 0.0).sum(axis=1)
    )
    rhs = (
        np.where(buy_mask, held_mat * inv_buy, 0.0).sum(axis=1)
        + np.where(sell_mask, held_mat * net_sell, 0.0).sum(axis=1)
    )
    v_post = np.where((hi - lo) <= 1e-15 * np.maximum(1.0, v_pre), mid, rhs / np.maximum(slope, 1e-15))
    v_post = np.clip(v_post, lo, hi)
    return np.where(np.abs(f_pts[:, -1]) <= 1e-15 * np.maximum(1.0, v_pre), v_pre, v_post)


def wealth_self_financing(
    W: np.ndarray,
    R: np.ndarray,
    cost: np.ndarray = COST,
    capital: float = START_CAPITAL,
    rebal_tol: float = 1e-9,
) -> tuple[np.ndarray, float, int]:
    """Unified step-local prefix-invariant self-financing wealth ledger.

    - Never branches on future or whole-trajectory discreteness.
    - HOLD (|w_t - w_{t-1}|_1 <= rebal_tol) preserves exact sleeve holdings with 0.0 fee.
    - Rebalances solve the exact cash-clearing equation so 1-hot switches equal
      (1 - c_sell) * (1 - c_buy) and fractional switches remain strictly self-financing.
    """
    W_sim = normalize_simplex(W)
    R = np.asarray(R, dtype=np.float64)
    cost = np.asarray(cost, dtype=np.float64)
    T = len(W_sim)
    out = np.empty(T + 1, dtype=np.float64)
    out[0] = capital
    if T == 0:
        return out, 0.0, 0

    denom0 = float(np.sum(W_sim[0] / (1.0 - cost)))
    v0_post = capital / denom0
    held = W_sim[0] * v0_post
    prev_target = W_sim[0]
    total_turnover = 0.0
    trades = 0

    for t in range(T):
        if t > 0 and float(np.sum(np.abs(W_sim[t] - prev_target))) > rebal_tol:
            v_pre = float(held.sum())
            if v_pre > 0.0:
                v_post = solve_self_financing_post_value(held, W_sim[t], cost=cost)
                new_held = W_sim[t] * v_post
                one_way = 0.5 * float(np.sum(np.abs(new_held - held))) / v_pre
                total_turnover += one_way
                if one_way > 1e-4:
                    trades += 1
                held = new_held
            prev_target = W_sim[t]
        held = held * (1.0 + R[t])
        out[t + 1] = float(held.sum())

    years = max(T / 252.0, 1e-9)
    return out, float(total_turnover / years), trades


def shift_series_batch(
    W: np.ndarray,
    R: np.ndarray,
    cost: np.ndarray = COST,
    capital: float = START_CAPITAL,
    lo: int = 21,
    rebal_tol: float = 1e-9,
) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized circular-shift null distribution using the exact unified self-financing ledger."""
    W_sim = normalize_simplex(W)
    R = np.asarray(R, dtype=np.float64)
    cost = np.asarray(cost, dtype=np.float64)
    T, A = W_sim.shape
    offs = np.arange(lo, T - lo + 1)
    M = len(offs)
    # Match np.roll(W_sim, o, axis=0)[t] = W_sim[(t - o) % T]
    idx_t0 = (-offs) % T
    w0 = W_sim[idx_t0]  # [M, A]
    v0_post = capital / np.sum(w0 / (1.0 - cost)[None, :], axis=1)
    held = w0 * v0_post[:, None]
    prev_target = w0.copy()

    peak = np.full(M, float(capital), dtype=np.float64)
    max_dd = np.zeros(M, dtype=np.float64)

    for t in range(T):
        if t > 0:
            wt = W_sim[(t - offs) % T]
            changed = np.sum(np.abs(wt - prev_target), axis=1) > rebal_tol
            if np.any(changed):
                v_post = solve_self_financing_batch(held[changed], wt[changed], cost=cost)
                held[changed] = wt[changed] * v_post[:, None]
                prev_target[changed] = wt[changed]
        held = held * (1.0 + R[t])[None, :]
        val = held.sum(axis=1)
        peak = np.maximum(peak, val)
        max_dd = np.minimum(max_dd, val / np.maximum(peak, 1e-12) - 1.0)

    return held.sum(axis=1), max_dd


def apply_execution_lags(W: np.ndarray, max_lag: int = 5, default_asset: int = 2) -> list[np.ndarray]:
    """Build causal 0..max_lag execution-delay weight paths (initial lag days sit in TBILL)."""
    W_sim = normalize_simplex(W)
    init_row = np.zeros((1, W_sim.shape[1]), dtype=np.float64)
    init_row[0, default_asset] = 1.0
    lags = [W_sim]
    for lag in range(1, max_lag + 1):
        pad = np.repeat(init_row, min(lag, len(W_sim)), axis=0)
        delayed = np.vstack([pad, W_sim[:-lag]]) if lag < len(W_sim) else pad
        lags.append(delayed)
    return lags


# ---------------------------------------------------------------------------
# 5-Minute BTC Bar-Volume-Weighted Close Proxy & Causal Feature Builders
# ---------------------------------------------------------------------------

def aggregate_5min_vwap_proxy(
    ts: np.ndarray,
    close_p: np.ndarray,
    volume: np.ndarray,
    step_seconds: int = 300,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Compute daily 5-min bar-volume-weighted close proxy and intraday realized variance.

    Follows the numerical reviewer's specification: OHLCV bars lack trade-level USD turnover, so
    sum(close * volume) / sum(volume) is explicitly named a bar-volume-weighted close proxy,
    with separate audit counts for duplicates, gaps, zero-volume bars, and <288-bar days.
    """
    ts = np.asarray(ts, dtype=np.int64)
    close_p = np.asarray(close_p, dtype=np.float64)
    volume = np.asarray(volume, dtype=np.float64)

    if len(ts) == 0:
        raise ValueError("Empty 5-minute bar array.")

    order = np.argsort(ts, kind="mergesort")
    ts = ts[order]
    close_p = close_p[order]
    volume = volume[order]

    diffs = np.diff(ts)
    dup_count = int(np.sum(diffs == 0))
    if dup_count > 0:
        keep_mask = np.r_[diffs > 0, True]
        ts = ts[keep_mask]
        close_p = close_p[keep_mask]
        volume = volume[keep_mask]
        diffs = np.diff(ts)

    gap_count = int(np.sum(diffs > step_seconds))
    zero_vol_bars = int(np.sum(volume <= 0.0))

    lc = np.log(np.maximum(close_p, 1e-12))
    r5 = np.r_[0.0, np.where(diffs == step_seconds, np.diff(lc), 0.0)]

    day_id = ts // 86400
    df = pd.DataFrame({
        "day": pd.to_datetime(day_id * 86400, unit="s"),
        "close": close_p,
        "vol": np.maximum(volume, 0.0),
        "pv": close_p * np.maximum(volume, 0.0),
        "r2": r5 * r5,
    })
    grp = df.groupby("day", sort=True).agg(
        bars=("close", "count"),
        close_last=("close", "last"),
        close_mean=("close", "mean"),
        vol_sum=("vol", "sum"),
        pv_sum=("pv", "sum"),
        rv_raw=("r2", "sum"),
    )
    slots_per_day = 86400 // step_seconds
    grp["vwap_proxy"] = np.where(
        grp["vol_sum"] > 0.0,
        grp["pv_sum"] / np.maximum(grp["vol_sum"], 1e-12),
        grp["close_mean"],
    )
    grp["rv_5m"] = np.maximum(grp["rv_raw"] * (slots_per_day / np.maximum(grp["bars"], 1)), 1e-10)

    audit = {
        "total_bars": int(len(ts)),
        "first_utc": datetime.fromtimestamp(int(ts[0]), UTC).isoformat(),
        "last_utc": datetime.fromtimestamp(int(ts[-1]), UTC).isoformat(),
        "duplicate_timestamps": dup_count,
        "gap_intervals_gt_step": gap_count,
        "zero_volume_bars": zero_vol_bars,
        "days_total": int(len(grp)),
        "days_incomplete_lt_288": int((grp["bars"] < slots_per_day).sum()),
        "days_zero_total_volume": int((grp["vol_sum"] <= 0.0).sum()),
    }
    return grp, audit


def price_features(log_price: pd.Series) -> np.ndarray:
    """Exact Round 9/11/17 14 causal swing-normalized features from a log-price series."""
    d = log_price.diff()
    vol_fn = lambda k, m=None: d.rolling(k, min_periods=m or k // 2).std() + 1e-9
    y = vol_fn(252, 126)
    u = lambda k: (log_price - log_price.shift(k)) / (y * (k ** 0.5))
    hi = log_price.rolling(252, min_periods=126).max()
    hi2 = log_price.rolling(504, min_periods=252).max()
    lo2 = log_price.rolling(504, min_periods=252).min()
    since = (
        log_price.rolling(252, min_periods=126).apply(
            lambda a: len(a) - 1 - int(np.argmax(a)), raw=True
        )
        / 252.0
    )
    feats = [
        u(5),
        u(21),
        u(63),
        u(126),
        u(252),
        (log_price - log_price.shift(504)).fillna(log_price - log_price.shift(252))
        / (y * (504 ** 0.5)),
        (log_price - hi) / (y * (252 ** 0.5)),
        (log_price - hi2) / (y * (504 ** 0.5)),
        (log_price - lo2) / (y * (504 ** 0.5)),
        np.log(vol_fn(21) / y),
        np.log(vol_fn(63) / vol_fn(504, 252)),
        since,
        (log_price - log_price.rolling(200, min_periods=100).mean()) / (y * (200 ** 0.5)),
        u(63) - u(252),
    ]
    return np.clip(np.column_stack([a.values for a in feats]), -5.0, 5.0)


def ewma_swing(log_price: pd.Series, horizon: int = 21) -> np.ndarray:
    d = log_price.diff()
    return ((d.pow(2).ewm(halflife=30, min_periods=60).mean() * horizon) ** 0.5).values


def downside_asymmetry(log_price: pd.Series, window: int = 63) -> np.ndarray:
    d = log_price.diff()
    neg = d.clip(upper=0.0).pow(2).rolling(window, min_periods=window // 2).sum()
    tot = d.pow(2).rolling(window, min_periods=window // 2).sum() + 1e-12
    return np.clip(4.0 * ((neg / tot).values - 0.5), -2.0, 2.0)


def universal_features(log_price: pd.Series) -> np.ndarray:
    """16-feature causal universal price/volatility/asymmetry state for cross-market transfer."""
    xp = price_features(log_price)
    sg = pd.Series(ewma_swing(log_price, 21), index=log_price.index)
    sg_med = sg.expanding(126).median() + 1e-9
    vol_vs_med = np.clip(np.log((sg + 1e-9) / sg_med).values, -4.0, 4.0)
    da = downside_asymmetry(log_price, 63)
    return np.column_stack([xp, vol_vs_med, da]).astype(np.float64)


def build_sequence_tensor(p: pd.DataFrame, E: pd.DataFrame) -> np.ndarray:
    """Causal [N, 8] daily sequence matrix for PLASTIC_REWIRING_TDNN."""
    lb = np.log(p["BTC"].astype(float))
    lm = np.log(p["MSCI"].astype(float))
    rb = lb.diff().fillna(0.0)
    rm = lm.diff().fillna(0.0)
    v5 = rb.rolling(5, min_periods=3).std().fillna(0.0)
    v21 = rb.rolling(21, min_periods=10).std().fillna(0.0)
    hi252 = lb.rolling(252, min_periods=21).max()
    dd252 = (lb - hi252).fillna(0.0)
    rs = E["RISK.stress"].ffill().fillna(0.0)
    rs21 = E["RISK.stress21"].ffill().fillna(0.0)
    dol = E["RATES.dollar"].ffill().fillna(0.0)
    arr = np.column_stack([
        rb.values,
        rm.values,
        v5.values,
        v21.values,
        dd252.values,
        rs.values,
        rs21.values,
        dol.values,
    ])
    return np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float64)


def build_targets(
    R_all: np.ndarray,
    log_btc: np.ndarray,
    sg_b: np.ndarray,
    horizon: int = 21,
    cost: np.ndarray = COST,
) -> dict[str, np.ndarray]:
    """Build strictly causal horizon-H multi-asset relative teacher utility and binary crash targets.

    Sample t uses returns R_all[t : t + horizon], maturing at index maturity_idx[t] = t + horizon.
    A training cutoff at price index cut_idx permits sample t iff maturity_idx[t] <= cut_idx.
    """
    n_steps = len(R_all)
    u_rel = np.full((n_steps, 3), np.nan, dtype=np.float64)
    w_teacher = np.full((n_steps, 3), np.nan, dtype=np.float64)
    y_crash = np.full(n_steps, np.nan, dtype=np.float64)
    maturity_idx = np.arange(n_steps, dtype=np.int64) + int(horizon)

    log_g = np.log1p(np.maximum(R_all, -0.95))
    csum = np.vstack([np.zeros((1, 3), dtype=np.float64), np.cumsum(log_g, axis=0)])

    scale_h = max((horizon / 21.0) ** 0.5, 0.35)
    for t in range(0, n_steps - horizon + 1):
        seg = csum[t + 1 : t + horizon + 1] - csum[t]  # [H, 3] cumulative log growth inside window
        end_log = seg[-1]
        # Internal max drawdown per asset over [t, t+H]
        peaks = np.maximum.accumulate(np.vstack([np.zeros((1, 3)), seg]), axis=0)[1:]
        dd_h = np.max(peaks - seg, axis=0)

        # Relative log-wealth utility vs TBILL anchor net of switching fee & path drawdown
        rel = np.zeros(3, dtype=np.float64)
        rel[0] = (end_log[0] - end_log[2]) - 1.5 * (cost[0] + cost[2]) - 0.35 * dd_h[0]
        rel[1] = (end_log[1] - end_log[2]) - 1.5 * (cost[1] + cost[2]) - 0.35 * dd_h[1]
        rel[2] = 0.0
        u_rel[t] = rel

        denom = max(float(sg_b[t]) * scale_h * 0.45, 0.025)
        logits = np.clip(rel / denom, -12.0, 12.0)
        logits -= logits.max()
        ex = np.exp(logits)
        w_teacher[t] = ex / ex.sum()

        # Round 15 single-asset crash-hazard binary outcome (drop <= -1.5 * sg_b within H sessions)
        if np.isfinite(sg_b[t]) and sg_b[t] > 1e-6:
            min_future = float(np.min(log_btc[t + 1 : t + horizon + 1]) - log_btc[t])
            y_crash[t] = float(min_future <= -1.5 * float(sg_b[t]) * scale_h)

    return {
        "u_rel": u_rel,
        "w_teacher": w_teacher,
        "y_crash": y_crash,
        "maturity_idx": maturity_idx,
        "horizon": int(horizon),
    }


def load_multi_asset_bundle(
    data_root: Path,
    cut_date: str | None = None,
) -> dict[str, Any]:
    """Load strictly causal BTC + MSCI + TBILL + Macro + 5-min bar dataset."""
    use_cut7 = cut_date == "2022-12-30" and (data_root / "round7" / "cut7.pkl").exists()
    r7_name = "cut7.pkl" if use_cut7 else "full7.pkl"
    d7 = pd.read_pickle(data_root / "round7" / r7_name)["A"]
    p, E, drift = d7["btc"]
    if cut_date is not None:
        mask_cal = p.index <= pd.Timestamp(cut_date)
        p = p.loc[mask_cal].copy()
        E = E.loc[mask_cal].copy()
        drift = np.asarray(drift)[: len(p)].copy()

    cal = p.index
    n = len(p)

    # Load and truncate 5-minute BTC bars strictly at cut_date (end of UTC day)
    m5_raw = np.load(data_root / "round4" / "shared-data" / "btc-5min.npz")
    ts5 = m5_raw["ts"].astype(np.int64)
    cl5 = m5_raw["close"].astype(np.float64)
    vo5 = m5_raw["volume"].astype(np.float64)
    if cut_date is not None:
        max_ts = int((pd.Timestamp(cut_date, tz="UTC") + pd.Timedelta(days=1)).timestamp())
        keep5 = ts5 < max_ts
        ts5, cl5, vo5 = ts5[keep5], cl5[keep5], vo5[keep5]

    g5, bar_audit = aggregate_5min_vwap_proxy(ts5, cl5, vo5)
    g5_aligned = g5.reindex(cal)

    lb_close = np.log(p["BTC"].astype(float))
    lm_close = np.log(p["MSCI"].astype(float))
    sg_b = ewma_swing(lb_close, 21)
    sg_m = ewma_swing(lm_close, 21)

    # Causal 5-min intraday & volume features (strictly observed by end of day t)
    vol_s = g5_aligned["vol_sum"].ffill().fillna(0.0)
    rv_s = g5_aligned["rv_5m"].ffill().fillna(1e-6)
    vwap_s = g5_aligned["vwap_proxy"]
    vwap_avail = vwap_s.notna().values
    lb_vwap_filled = np.log(vwap_s.fillna(p["BTC"].astype(float)))

    vol_ma5 = vol_s.rolling(5, min_periods=2).mean()
    vol_ma63 = vol_s.rolling(63, min_periods=15).mean() + 1e-9
    btc_vol_surprise = np.clip(np.log((vol_ma5 + 1e-9) / vol_ma63).values, -4.0, 4.0)

    rv_ma5 = rv_s.rolling(5, min_periods=2).mean()
    rv_ma63 = rv_s.rolling(63, min_periods=15).mean() + 1e-10
    btc_intra_rv_ratio = np.clip(0.5 * np.log((rv_ma5 + 1e-10) / rv_ma63).values, -4.0, 4.0)

    btc_vwap_close_gap = np.where(
        vwap_avail,
        np.clip((lb_close.values - lb_vwap_filled.values) / (sg_b + 1e-6), -4.0, 4.0),
        0.0,
    )

    x_price_close = price_features(lb_close)
    x_price_vwap = price_features(lb_vwap_filled)
    x_intra = np.column_stack([btc_vol_surprise, btc_intra_rv_ratio, btc_vwap_close_gap])

    # Daily-close-only replacement for the 3 intraday slots (for clean Daily Close vs 5-min ablation)
    da_close = downside_asymmetry(lb_close, 63)
    sg_ratio_close = np.clip(
        np.log((sg_b + 1e-9) / (pd.Series(sg_b, index=cal).expanding(126).median().values + 1e-9)),
        -4.0,
        4.0,
    )
    ret1_scaled = np.clip(lb_close.diff().fillna(0.0).values / (sg_b / (21.0 ** 0.5) + 1e-6), -4.0, 4.0)
    x_close_repl = np.column_stack([sg_ratio_close, da_close, ret1_scaled])

    rel_btc_msci_21d = np.clip(
        ((lb_close - lb_close.shift(21)) - (lm_close - lm_close.shift(21))).fillna(0.0).values
        / (sg_b + 1e-6),
        -4.0,
        4.0,
    )
    x_cross = np.column_stack([
        E[["MSCI.m_mom63", "MSCI.m_mom252", "MSCI.m_d200", "MSCI.m_vol"]].values.astype(np.float64),
        rel_btc_msci_21d,
    ])
    x_macro = E[MACRO_FEATURE_NAMES].values.astype(np.float64)

    x_state = np.column_stack([x_price_close, x_intra, x_cross, x_macro])
    x_state_close_only = np.column_stack([x_price_close, x_close_repl, x_cross, x_macro])
    x_state_vwap = np.column_stack([x_price_vwap, x_intra, x_cross, x_macro])
    x_seq = build_sequence_tensor(p, E)

    pv = p[list(ASSETS)].values.astype(np.float64)
    R_all = pv[1:] / pv[:-1] - 1.0

    # Strictly causal next-session 5-min VWAP-proxy execution return series:
    # Decision at close t fills at day t+1 5-min VWAP-proxy and marks to day t+2 5-min VWAP-proxy
    vwap_vals = vwap_s.values.astype(np.float64)
    valid_vwap_exec = np.isfinite(vwap_vals[1:-1]) & np.isfinite(vwap_vals[2:])
    r_btc_vwap_next = np.where(
        valid_vwap_exec,
        vwap_vals[2:] / np.maximum(vwap_vals[1:-1], 1e-12) - 1.0,
        R_all[1:, 0],
    )
    R_vwap_next_session = np.column_stack([r_btc_vwap_next, R_all[1:, 1], R_all[1:, 2]])

    targets_by_h = {
        h: build_targets(R_all, lb_close.values, sg_b, horizon=h, cost=COST)
        for h in (5, 21, 63)
    }

    return {
        "p": p,
        "E": E,
        "cal": cal,
        "n": n,
        "sg_b": sg_b,
        "sg_m": sg_m,
        "lb_close": lb_close.values,
        "X_state": x_state,
        "X_state_close_only": x_state_close_only,
        "X_state_vwap": x_state_vwap,
        "X_seq": x_seq,
        "R_all": R_all,
        "R_vwap_next_session": R_vwap_next_session,
        "valid_vwap_exec": valid_vwap_exec,
        "targets_by_h": targets_by_h,
        "bar_audit": bar_audit,
        "i14": idx_of(cal, "2014-01-02"),
        "i16": idx_of(cal, "2016-01-04"),
        "i20": idx_of(cal, "2020-01-02"),
        "i_end": n - 1,
        "cut_date": cut_date,
    }


# ---------------------------------------------------------------------------
# Cross-Market Generalization Panels (6 Major Coins, 483 Binance Coins, 54 Equities)
# ---------------------------------------------------------------------------

def load_cross_market_panels(data_root: Path, cal: pd.DatetimeIndex, tbill_series: pd.Series) -> dict[str, Any]:
    """Load 6 major coins, 483 survivorship-free Binance coins, and 54 global/industry equity series."""
    raw_coins = json.loads((data_root / "round11" / "data" / "coins.json").read_text(encoding="utf-8"))
    bill_log = np.log(tbill_series.astype(float)).diff().fillna(0.0).values

    # 1. Six Major Coins (BTC, ETH, LTC, XRP, BCH, XLM) aligned to shared calendar 2020-01-02..2026-12-22
    i20 = idx_of(cal, "2020-01-02")
    n_cal = len(cal)
    majors_data: dict[str, dict[str, Any]] = {}
    for sym_base in MAJOR_COINS:
        entry = raw_coins[sym_base + "USDT"]
        s = pd.Series(entry["close"], index=pd.to_datetime(entry["days"]), dtype=float)
        s = s[s > 0]
        s = s[~s.index.duplicated(keep="last")].sort_index()
        lp = np.log(s).reindex(cal[(cal >= s.index[0]) & (cal <= s.index[-1])], method="ffill")
        ix = np.searchsorted(cal.values, lp.index.values)
        majors_data[sym_base] = {
            "ix": ix,
            "days": lp.index,
            "fresh": np.isin(lp.index.values, s.index.values),
            "lp": lp.values,
            "X_univ": universal_features(lp),
            "sg": ewma_swing(lp, 21),
        }

    # 2. 483 Survivorship-Free Binance Coins (312 surviving + 171 delisted) from Round 11 cache
    e11 = pd.read_pickle(data_root / "round11" / "eval11.pkl")
    keep_483: list[str] = list(e11["keep"])
    act_483: np.ndarray = e11["act"]
    t_idx_483: np.ndarray = np.asarray(e11["T"], dtype=np.int64)
    lp_panel_483: np.ndarray = e11["LP"]
    coins_csv = pd.read_csv(data_root / "round11" / "coins11.csv").set_index("coin")
    delisted_mask = np.array([bool(coins_csv.loc[k, "delisted"]) for k in keep_483], dtype=bool)

    base_set = {s[:-4] for s in raw_coins}
    cleaned: dict[str, pd.Series] = {}
    for sym, d in raw_coins.items():
        b = sym[:-4]
        lev = any(b.endswith(x) and (b[: -len(x)] in base_set or b == x) for x in ("UP", "DOWN", "BULL", "BEAR")) or b in ("BULL", "BEAR")
        if b in STABLE_EXCL or b in WRAPPED_EXCL or lev or b in FIVE_EXCL:
            continue
        q = pd.Series(d["close"], index=pd.to_datetime(d["days"]), dtype=float)
        q = q[q > 0]
        q = q[~q.index.duplicated(keep="last")].sort_index()
        l = np.log(q)
        gap = l.index.to_series().diff().dt.days.fillna(1).values
        ch = l.diff().fillna(0.0).abs().values
        at = [0, *np.flatnonzero((gap >= 3) & (ch > np.log(3.0))), len(l)]
        for idx_seg, (a, z) in enumerate(zip(at, at[1:])):
            cleaned[b + (f"#{idx_seg + 1}" if idx_seg else "")] = l.iloc[a:z]

    coin_tabs_483: dict[str, dict[str, Any]] = {}
    for k in keep_483:
        l = cleaned[k]
        c = l.reindex(cal[(cal >= l.index[0]) & (cal <= l.index[-1])], method="ffill")
        coin_tabs_483[k] = {
            "ix": np.searchsorted(cal.values, c.index.values),
            "days": c.index,
            "fresh": np.isin(c.index.values, l.index.values),
            "X_univ": universal_features(c),
        }

    # 3. 55 French US/Industry & Global Developed Equity Series (round12/shares12.npz)
    sh12 = np.load(data_root / "round12" / "shares12.npz", allow_pickle=True)
    eq_X = sh12["X"].astype(np.float64)        # [55, T_eq, 27]
    eq_R_log = sh12["R"].astype(np.float64)    # [55, T_eq] daily log return on day t
    eq_rf_log = sh12["rf"].astype(np.float64)  # [T_eq] daily risk-free log return on day t
    eq_days = pd.to_datetime(sh12["days"])
    eq_names = [str(x) for x in sh12["names"].tolist()]

    return {
        "cal": cal,
        "n_cal": n_cal,
        "i20": i20,
        "bill_log_diff": bill_log,
        "majors_6": majors_data,
        "coins_483": {
            "tabs": coin_tabs_483,
            "keep": keep_483,
            "act": act_483,
            "t_idx": t_idx_483,
            "lp_panel": lp_panel_483,
            "delisted_mask": delisted_mask,
        },
        "equities_55": {
            "X": eq_X,
            "R_log": eq_R_log,
            "rf_log": eq_rf_log,
            "days": eq_days,
            "names": eq_names,
        },
    }


# ---------------------------------------------------------------------------
# Metrics, Chimpanzee Benchmarks, Panel Scoring & Holm-Bonferroni
# ---------------------------------------------------------------------------

def pval_ge(sim: np.ndarray, obs: float) -> float:
    sim = np.asarray(sim, dtype=np.float64)
    return float((1 + np.sum(sim >= obs - 1e-12)) / (1 + len(sim)))


def holm_bonferroni(pvals: list[float] | np.ndarray) -> list[float]:
    p = np.asarray(pvals, dtype=np.float64)
    m = len(p)
    if m == 0:
        return []
    order = np.argsort(p)
    adj = np.empty(m, dtype=np.float64)
    adj[order] = np.minimum(1.0, np.maximum.accumulate(p[order] * np.arange(m, 0, -1)))
    return [float(x) for x in adj]


def chimp_benchmark(
    changes: int,
    R: np.ndarray,
    seed: int = 0,
    B: int = 10_000,
    cost: np.ndarray = COST,
    capital: float = START_CAPITAL,
) -> np.ndarray:
    """10,000 trade-matched random switching chimpanzee terminal wealths on the unified ledger."""
    rng = np.random.default_rng(10_000 + seed)
    T = len(R)
    ch_rate = max(int(changes), 1) / float(T)
    # Vectorized across chunks of 2,000 chimpanzees using exact self-financing batch solver
    out = np.empty(B, dtype=np.float64)
    chunk = 2000
    for start in range(0, B, chunk):
        m_b = min(chunk, B - start)
        # Generate random Dirichlet portfolio regimes switching at matched Bernoulli rate
        ch_mat = rng.random((m_b, T)) < ch_rate
        ch_mat[:, 0] = True
        total_switches = int(ch_mat[:, 1:].sum())
        all_new_w = rng.dirichlet(np.ones(3), size=max(total_switches, 1))
        cursor = 0
        w0 = rng.dirichlet(np.ones(3), size=m_b)
        v0 = capital / np.sum(w0 / (1.0 - cost)[None, :], axis=1)
        held = w0 * v0[:, None]
        for t in range(T):
            if t > 0:
                sw = ch_mat[:, t]
                n_sw = int(sw.sum())
                if n_sw > 0:
                    w_new = all_new_w[cursor : cursor + n_sw]
                    cursor += n_sw
                    v_post = solve_self_financing_batch(held[sw], w_new, cost=cost)
                    held[sw] = w_new * v_post[:, None]
            held = held * (1.0 + R[t])[None, :]
        out[start : start + m_b] = held.sum(axis=1)
    return out


def core_metrics(
    W: np.ndarray,
    R: np.ndarray,
    cost: np.ndarray = COST,
    hold_btc_final: float | None = None,
) -> dict[str, Any]:
    """Summary portfolio metrics on the unified self-financing ledger."""
    W_sim = normalize_simplex(W)
    wc, ann_turn, trades = wealth_self_financing(W_sim, R, cost=cost)
    T = len(W_sim)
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
    out = {
        "final": float(wc[-1]),
        "ann_log_growth": ann_log_growth,
        "cagr": cagr,
        "vol": vol,
        "sharpe": sharpe,
        "calmar": calmar,
        "max_dd": max_dd,
        "mean_depth": mean_depth,
        "trades": int(trades),
        "ann_turnover": float(ann_turn),
        "mean_weights": [float(W_sim[:, a].mean()) for a in range(3)],
    }
    if hold_btc_final is not None:
        out["doublings_vs_btc"] = float(np.log2(max(wc[-1], 1e-9) / hold_btc_final))
    return out


def val_score(W_lags: list[np.ndarray], R: np.ndarray, cost: np.ndarray = COST) -> float:
    """Pre-registered validation composite score from PLAN.txt Section 3."""
    m0 = core_metrics(W_lags[0], R, cost=cost)
    ann_gs = [core_metrics(Wl, R, cost=cost)["ann_log_growth"] for Wl in W_lags]
    return float(np.mean(ann_gs) - 0.50 * abs(m0["max_dd"]) - 0.002 * m0["ann_turnover"])


def full_evaluation(
    W_lags: list[np.ndarray],
    R: np.ndarray,
    hold_btc_final: float,
    equal_third_mean_later: float | None = None,
    chimp_seed: int = 0,
    B_chimps: int = 10_000,
    cost: np.ndarray = COST,
) -> dict[str, Any]:
    """Complete holdout evaluation across 0..5d lags, 1,712 circular shifts, and 10,000 chimps."""
    W0 = normalize_simplex(W_lags[0])
    m0 = core_metrics(W0, R, cost=cost, hold_btc_final=hold_btc_final)
    later_finals = []
    later_log_g = []
    for Wl in W_lags:
        ml = core_metrics(Wl, R, cost=cost, hold_btc_final=hold_btc_final)
        later_finals.append(ml["final"])
        later_log_g.append(ml["ann_log_growth"])

    sh_finals, sh_falls = shift_series_batch(W0, R, cost=cost, lo=21)
    log2_obs = float(np.log2(max(m0["final"], 1e-9)))
    log2_sh = np.log2(np.maximum(sh_finals, 1e-9))
    years = max(len(W0) / 252.0, 1e-9)
    p_itself = pval_ge(log2_sh, log2_obs)
    p_fall = pval_ge(sh_falls, m0["max_dd"])
    dbl_itself = float(log2_obs - np.mean(log2_sh))

    ch_finals = chimp_benchmark(m0["trades"], R, seed=chimp_seed, B=B_chimps, cost=cost)
    log2_ch = np.log2(np.maximum(ch_finals, 1e-9))
    p_chimp = pval_ge(log2_ch, log2_obs)
    beats_chimps = float(np.mean(log2_ch < log2_obs))
    dbl_chimp = float(log2_obs - np.median(log2_ch))

    mw = np.array(m0["mean_weights"], dtype=np.float64)
    W_const = np.tile(mw, (len(W0), 1))
    wc_const, _, _ = wealth_self_financing(W_const, R, cost=cost)
    const_dd = float((wc_const / np.maximum.accumulate(wc_const) - 1.0).min())

    res = m0 | {
        "later": [float(x) for x in later_finals],
        "mean_later": float(np.mean(later_finals)),
        "geom_mean_later": float(np.exp(np.mean(np.log(np.maximum(later_finals, 1e-9))))),
        "mean_later_ann_log_growth": float(np.mean(later_log_g)),
        "shift_count": int(len(sh_finals)),
        "doublings_vs_itself": dbl_itself,
        "bits_per_year": float(dbl_itself / years),
        "p_itself": p_itself,
        "p_fall": p_fall,
        "shift_median_final": float(np.median(sh_finals)),
        "shift_median_dd": float(np.median(sh_falls)),
        "chimp_count": int(B_chimps),
        "doublings_vs_chimp": dbl_chimp,
        "beats_chimps": beats_chimps,
        "p_chimp": p_chimp,
        "constant_share_final": float(wc_const[-1]),
        "constant_share_dd": const_dd,
    }
    if equal_third_mean_later is not None:
        res["beats_equal_third_mean_later"] = bool(res["mean_later"] > equal_third_mean_later)
    return res


def evaluate_2asset_panel(
    W_risky: np.ndarray,
    R_log: np.ndarray,
    bill_log: np.ndarray,
    act: np.ndarray,
    cost_asset: float,
    cost_bill: float = 0.0002,
    step: int = 7,
    lo: int = 28,
) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
    """Evaluate 2-asset (risky vs TBILL) cross-market panel with integer-additive asset arrays."""
    M = W_risky.shape[1]
    W_eff = np.where(act, np.clip(W_risky, 0.0, 1.0), 1.0)

    def _growth(W_in: np.ndarray, c_tot: float) -> np.ndarray:
        ch = np.abs(np.diff(W_in, axis=0, prepend=W_in[:1]))
        ch[1:] *= act[:-1]
        r_port = W_in * np.expm1(R_log) + (1.0 - W_in) * np.expm1(bill_log)[:, None]
        return np.where(act, np.log1p(np.maximum(r_port, -0.95)) - ch * c_tot, 0.0)

    def _score(G: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        c = np.vstack([np.zeros((1, G.shape[1])), np.cumsum(G, axis=0)])
        d = c - np.maximum.accumulate(c, axis=0)
        return d.min(axis=0), (d[1:] * act).sum(axis=0) / np.maximum(act.sum(axis=0), 1), c[-1]

    f, dp, g = _score(_growth(W_eff, cost_asset + cost_bill))
    mean_w = np.where(act, W_eff, 0.0).sum(axis=0) / np.maximum(act.sum(axis=0), 1)
    Wc = np.where(act, mean_w[None, :], 1.0)
    fc, dc, gc = _score(_growth(Wc, 0.0))
    f1, d1, g1 = _score(_growth(np.ones_like(W_eff), 0.0))

    first = act.argmax(axis=0)
    L_ = np.maximum(act.sum(axis=0), 1)
    t_idx = np.arange(len(W_eff))[:, None]
    pos = np.clip(t_idx - first, 0, L_ - 1)
    span = max(1, int(L_.max()) - 2 * lo)
    offs = np.arange(0, span, step)
    S = np.empty((len(offs), 3), dtype=np.float64)
    cols_idx = np.arange(M)[None, :]
    mod_base = np.maximum(1, L_ - 2 * lo)
    for idx_o, o in enumerate(offs):
        sh_row = first + (pos - lo - (o % mod_base)) % L_
        Z = np.where(act, W_eff[sh_row, cols_idx], 1.0)
        af, adp, ag = _score(_growth(Z, cost_asset + cost_bill))
        S[idx_o] = af.mean(), adp.mean(), ag.mean()

    beats_held_arr = g > (g1 + 1e-12)
    smaller_fall_arr = f > (fc + 1e-12)
    beats_const_g_arr = g > (gc + 1e-12)

    summary = {
        "assets": int(M),
        "mean_share": float(mean_w.mean()),
        "max_dd": float(np.expm1(f.mean())),
        "max_dd_held": float(np.expm1(f1.mean())),
        "max_dd_constant": float(np.expm1(fc.mean())),
        "p_fall": pval_ge(S[:, 0], float(f.mean())),
        "mean_log_growth": float(g.mean()),
        "mean_log_growth_held": float(g1.mean()),
        "mean_log_growth_constant": float(gc.mean()),
        "excess_log_growth_vs_constant": float((g - gc).mean()),
        "p_growth": pval_ge(S[:, 2], float(g.mean())),
        "beats_held_count": int(beats_held_arr.sum()),
        "beats_held_share": float(beats_held_arr.mean()),
        "smaller_fall_than_constant_count": int(smaller_fall_arr.sum()),
        "smaller_fall_than_constant_share": float(smaller_fall_arr.mean()),
        "beats_constant_growth_count": int(beats_const_g_arr.sum()),
        "beats_constant_growth_share": float(beats_const_g_arr.mean()),
        "passes_panel_check": bool(float(f.mean()) > float(fc.mean()) or float((g - gc).mean()) > 0.0),
    }
    arrays = {
        "f": f,
        "fc": fc,
        "f1": f1,
        "g": g,
        "gc": gc,
        "g1": g1,
        "mean_w": mean_w,
        "beats_held": beats_held_arr,
        "smaller_fall": smaller_fall_arr,
        "beats_const_g": beats_const_g_arr,
    }
    return summary, arrays


def summarize_panel_subset(arrays: dict[str, np.ndarray], mask: np.ndarray) -> dict[str, Any]:
    """Integer-additive subgroup summary directly from per-asset panel arrays."""
    f = arrays["f"][mask]
    fc = arrays["fc"][mask]
    f1 = arrays["f1"][mask]
    g = arrays["g"][mask]
    gc = arrays["gc"][mask]
    g1 = arrays["g1"][mask]
    mw = arrays["mean_w"][mask]
    bh = arrays["beats_held"][mask]
    sf = arrays["smaller_fall"][mask]
    bc = arrays["beats_const_g"][mask]
    return {
        "assets": int(mask.sum()),
        "mean_share": float(mw.mean()),
        "max_dd": float(np.expm1(f.mean())),
        "max_dd_held": float(np.expm1(f1.mean())),
        "max_dd_constant": float(np.expm1(fc.mean())),
        "mean_log_growth": float(g.mean()),
        "mean_log_growth_held": float(g1.mean()),
        "mean_log_growth_constant": float(gc.mean()),
        "excess_log_growth_vs_constant": float((g - gc).mean()),
        "beats_held_count": int(bh.sum()),
        "beats_held_share": float(bh.mean()),
        "smaller_fall_than_constant_count": int(sf.sum()),
        "smaller_fall_than_constant_share": float(sf.mean()),
        "beats_constant_growth_count": int(bc.sum()),
        "beats_constant_growth_share": float(bc.mean()),
    }


def run_zero_data_checks() -> dict[str, Any]:
    """Mandatory zero-data unit checks for the numerical reviewer's prefix-invariant ledger and 5-min VWAP proxy."""
    # 1. Exact step-2 prefix-invariance numerical-review regression check:
    #    R = 0, capital = 100,000: BTC -> MSCI -> MSCI vs BTC -> MSCI -> [0.5, 0.5, 0.0]
    R_zero = np.zeros((3, 3), dtype=np.float64)
    W_path_a = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float64)
    W_path_b = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.5, 0.5, 0.0]], dtype=np.float64)
    wc_a, _, tr_a = wealth_self_financing(W_path_a, R_zero, cost=COST, capital=100_000.0)
    wc_b, _, tr_b = wealth_self_financing(W_path_b, R_zero, cost=COST, capital=100_000.0)
    expected_step2 = 100_000.0 * (1.0 - 0.0020) * (1.0 - 0.0020) * (1.0 - 0.0005)  # 99550.5998
    prefix_diff = float(np.max(np.abs(wc_a[:3] - wc_b[:3])))
    assert prefix_diff == 0.0, f"Prefix invariance violated: diff={prefix_diff}"
    assert abs(wc_a[2] - expected_step2) <= 1e-10, f"Unexpected step-2 wealth: {wc_a[2]} vs {expected_step2}"
    assert wc_a[3] == wc_a[2], "HOLD step must incur 0.0 fee and preserve exact wealth"
    assert tr_a == 1 and tr_b == 2, f"Unexpected trade counts: {tr_a}, {tr_b}"

    # 2. Vectorized batch shift solver parity against scalar step-by-step replay
    rng = np.random.default_rng(19)
    R_syn = rng.normal(0.0004, 0.018, size=(90, 3))
    R_syn[:, 2] = 0.0001
    W_syn = rng.dirichlet(np.ones(3), size=90)
    W_syn[10:15] = W_syn[9]  # include explicit HOLD runs
    sh_batch, dd_batch = shift_series_batch(W_syn, R_syn, lo=21)
    offs = np.arange(21, 90 - 21 + 1)
    sh_scalar = np.array([wealth_self_financing(np.roll(W_syn, o, axis=0), R_syn)[0][-1] for o in offs])
    batch_err = float(np.max(np.abs(sh_batch - sh_scalar)))
    assert batch_err <= 1e-9, f"Batch shift solver mismatch: {batch_err}"

    # 3. Numerical-review 5-min bar-volume-weighted close proxy unit test: 1 BTC @ 100, 3 BTC @ 110 -> 107.5
    grp_vwap, _ = aggregate_5min_vwap_proxy(
        ts=np.array([1_700_006_400, 1_700_006_700], dtype=np.int64),
        close_p=np.array([100.0, 110.0], dtype=np.float64),
        volume=np.array([1.0, 3.0], dtype=np.float64),
    )
    vwap_val = float(grp_vwap["vwap_proxy"].iloc[0])
    assert abs(vwap_val - 107.5) <= 1e-12, f"VWAP proxy test failed: got {vwap_val}"

    assert holm_bonferroni([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]
    return {
        "status": "ok",
        "mode": "zero-data-check",
        "script": "data19.py",
        "state_features": len(STATE_FEATURE_NAMES),
        "step2_wealth_usd": round(float(wc_a[2]), 4),
        "step2_prefix_max_diff": prefix_diff,
        "batch_shift_max_err": batch_err,
        "vwap_unit_test": vwap_val,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 19 causal loader and self-financing ledger check.")
    parser.add_argument("--data-root", default=None, help="Path to cached research data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup and regression checks.")
    args = parser.parse_args()
    if args.check:
        print(json.dumps(run_zero_data_checks()))
        return

    plan_hash = verify_plan_seal()
    root = resolve_data_root(args.data_root)
    bundle = load_multi_asset_bundle(root, cut_date=None)
    panels = load_cross_market_panels(root, bundle["cal"], bundle["p"]["TBILL"])
    print(json.dumps({
        "status": "ok",
        "plan_sha256": plan_hash,
        "rows": bundle["n"],
        "start": str(bundle["cal"][0].date()),
        "end": str(bundle["cal"][-1].date()),
        "holdout_sessions": bundle["i_end"] - bundle["i20"],
        "state_shape": list(bundle["X_state"].shape),
        "bar_audit": bundle["bar_audit"],
        "majors_6": list(panels["majors_6"].keys()),
        "coins_483": len(panels["coins_483"]["keep"]),
        "delisted_171": int(panels["coins_483"]["delisted_mask"].sum()),
        "equities_55": len(panels["equities_55"]["names"]),
    }))


if __name__ == "__main__":
    main()
