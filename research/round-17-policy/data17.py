#!/usr/bin/env python3
"""Round 17: causal data loader, feature builder, exact cost/wealth engine, and statistical tests.

Data path resolution (never hardcoded to a machine-local home directory):
  1. Explicit --data-root CLI argument
  2. Environment variable POWSEC_DATA_ROOT
  3. Clean startup check via --check (runs without requiring raw data files)

Asset codes:
  0 = Bitcoin (BTC), 1 = World shares (MSCI), 2 = US Treasury bills (TBILL)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import warnings
from pathlib import Path
from typing import Any

for _v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

ASSETS = ("BTC", "MSCI", "TBILL")
COST = np.array([0.0020, 0.0005, 0.0002], dtype=np.float64)
START_CAPITAL = 100_000.0
BASE_SEED = 20261226
SEEDS = tuple(range(9))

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

MSCI_CONTEXT_COLS = [
    "MSCI.m_mom63",
    "MSCI.m_mom252",
    "MSCI.m_d200",
    "MSCI.m_vol",
]

MACRO_CONTEXT_COLS = [
    "RISK.stress",
    "RISK.stress21",
    "RISK.credit",
    "RISK.term",
    "RATES.dollar",
    "RATES.slope",
]

BTC_FEATURE_NAMES = PRICE_FEATURE_NAMES + [
    "msci_mom63",
    "msci_mom252",
    "msci_d200",
    "msci_vol",
    "risk_stress",
    "risk_stress21",
    "risk_credit",
    "risk_term",
    "rates_dollar",
    "rates_slope",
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

SIG_FEATURE_NAMES = [
    "lead_excess_30d",
    "stress_excess_30d",
    "msci_fc_30d",
    "rhythm_z",
    "storm_ratio",
    "btc_vol_ratio",
    "btc_d200",
    "risk_stress",
]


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


def price_features(log_price: pd.Series) -> np.ndarray:
    """Exact Round 9/11 14 causal swing-normalized features from a log-price series."""
    d = log_price.diff()
    v = lambda k, m=None: d.rolling(k, min_periods=m or k // 2).std() + 1e-9
    y = v(252, 126)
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
        np.log(v(21) / y),
        np.log(v(63) / v(504, 252)),
        since,
        (log_price - log_price.rolling(200, min_periods=100).mean()) / (y * (200 ** 0.5)),
        u(63) - u(252),
    ]
    return np.clip(np.column_stack([a.values for a in feats]), -5.0, 5.0)


def ewma_swing(log_price: pd.Series, horizon: int = 21) -> np.ndarray:
    """Causal EWMA volatility scaled to `horizon` trading sessions (matching Round 6/9/11)."""
    d = log_price.diff()
    return ((d.pow(2).ewm(halflife=30, min_periods=60).mean() * horizon) ** 0.5).values


def downside_asymmetry(log_price: pd.Series, window: int = 63) -> np.ndarray:
    """Causal share of squared negative returns in total variance, centered to [-1, 1]."""
    d = log_price.diff()
    neg = d.clip(upper=0.0).pow(2).rolling(window, min_periods=window // 2).sum()
    tot = d.pow(2).rolling(window, min_periods=window // 2).sum() + 1e-12
    return np.clip(4.0 * ((neg / tot).values - 0.5), -2.0, 2.0)


def build_sequence_tensor(p: pd.DataFrame, E: pd.DataFrame) -> np.ndarray:
    """Build causal [N, 8] daily channel matrix for TDNN 63-day sliding windows."""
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


def build_univ_sequence_tensor(log_price: pd.Series) -> np.ndarray:
    """Build universal causal [N, 4] price/vol daily channel matrix for cross-market TDNN."""
    r = log_price.diff().fillna(0.0)
    v5 = r.rolling(5, min_periods=3).std().fillna(0.0)
    v21 = r.rolling(21, min_periods=10).std().fillna(0.0)
    hi252 = log_price.rolling(252, min_periods=21).max()
    dd252 = (log_price - hi252).fillna(0.0)
    arr = np.column_stack([r.values, v5.values, v21.values, dd252.values])
    return np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float64)


def causal_risk_zscore(E: pd.DataFrame, start_idx: int = 260) -> np.ndarray:
    """Strictly causal expanding z-score composite of RISK macro-credit indicators."""
    cols = [c for c in ("RISK.stress", "RISK.stress21", "RISK.credit", "RISK.term") if c in E.columns]
    X = E[cols].values.astype(np.float64)
    n, d = X.shape
    out = np.zeros(n, dtype=np.float64)
    for t in range(start_idx, n):
        hist = X[: t + 1]
        mu = np.nanmean(hist, axis=0)
        sd = np.nanstd(hist, axis=0) + 1e-9
        cur = X[t]
        z = np.where(np.isfinite(cur) & np.isfinite(mu), np.clip((cur - mu) / sd, -4.0, 4.0), 0.0)
        out[t] = float(np.mean(z))
    return out


def causal_stress_ridge(p: pd.DataFrame, E: pd.DataFrame, drift: np.ndarray) -> np.ndarray:
    """Strictly causal 21-day ridge forecast for BTC and MSCI from RISK.* + MSCI.* (0.0 truncation diff)."""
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

    def _fit_ridge(X: np.ndarray, v: np.ndarray, out_arr: np.ndarray) -> None:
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

    _fit_ridge(Xr, vb, zb)
    _fit_ridge(Xm, vm, zm)
    fb = np.expm1(np.nan_to_num(drift + sg_b * zb, nan=0.0))
    fm = np.expm1(np.nan_to_num(base_m + sg_m * zm, nan=0.0))
    return np.column_stack([fb, fm])


def load_btc_bundle(data_root: Path, cut: bool = False) -> dict[str, Any]:
    """Load Bitcoin + MSCI + TBILL causal dataset and prior-round benchmark forecasts."""
    r7_file = "cut7.pkl" if cut else "full7.pkl"
    z7_file = "z7cut.pkl" if cut else "z7.pkl"
    m9_file = "models9cut.pkl" if cut else "models9.pkl"

    d7 = pd.read_pickle(data_root / "round7" / r7_file)["A"]
    p, E, drift = d7["btc"]
    cal = p.index
    n = len(p)

    z7 = pd.read_pickle(data_root / "round7" / z7_file)["Z"]["btc"]
    m9 = pd.read_pickle(data_root / "round9" / m9_file)

    # Exact Round 6/9/10 wave2 Market Stress & Credit (with strictly causal cut recompute for cut=True)
    if not cut:
        w2_risk = pd.read_pickle(data_root / "round6" / "wave2.pkl")["avg"]["RISK"][:n].copy()
        ms_fc = w2_risk[:, 1].copy()
    else:
        w2_risk = causal_stress_ridge(p, E, drift)
        ms_fc = w2_risk[:, 1].copy()

    causal_stress_fc = causal_stress_ridge(p, E, drift)

    # Causal EWMA swing matching Round 6/9
    lb = np.log(p["BTC"].astype(float))
    lm = np.log(p["MSCI"].astype(float))
    sg_b = ewma_swing(lb, 21)
    sg_m = ewma_swing(lm, 21)

    # Reconstruct exact Round 9 Leading Rhythm+Bubble forecasts (all seeds + ensemble mean)
    # Using strictly year-causal class values for every year (matching Round 10 C7 audit fix!)
    experts = {k: np.where(np.isfinite(v), v, 1.0 / 7.0) for k, v in m9["experts"].items()}
    seeds_avail = sorted({s for s, pre in m9["nets"] if pre})
    fill_u = lambda q: np.where(np.isfinite(q), q, experts["Usual growth"])
    nets = {s: fill_u(m9["nets"][s, True][0][:n]) for s in seeds_avail}
    nets["all"] = np.mean([nets[s] for s in seeds_avail], axis=0)

    vals_dict = m9["nets"][0, True][1]
    min_y, max_y = min(vals_dict), max(vals_dict)
    # Year-causal class values (for validation 2016-2019), and Round 9 locked 2020 class values for 2020-2026 parity
    vc_causal = np.array([vals_dict[min(max(int(y), min_y), max_y)] for y in cal.year])
    vc_r9 = np.where((cal < pd.Timestamp("2020-01-01"))[:, None], vals_dict[min(2019, max_y)], vals_dict[min(2020, max_y)])

    rhythm_prob = experts["Learned rhythm"][:n]
    lead_fc_seeds = {}
    lead_fc_causal_seeds = {}
    for s in [*seeds_avail, "all"]:
        prob_lead = 0.5 * (rhythm_prob + nets[s])
        exp_sur_r9 = (prob_lead * vc_r9).sum(axis=1)
        exp_sur_causal = (prob_lead * vc_causal).sum(axis=1)
        lead_fc_seeds[s] = np.column_stack([np.expm1(drift + sg_b * exp_sur_r9), ms_fc])
        lead_fc_causal_seeds[s] = np.column_stack([np.expm1(drift + sg_b * exp_sur_causal), causal_stress_fc[:, 1]])

    rhythm_fc = np.column_stack([np.expm1(drift + sg_b * z7["RHYTHM"][:n]), ms_fc])

    # Storm ratio from Round 11 (if available; causal fallback if cut)
    storm_ratio = np.ones(n, dtype=np.float64)
    if not cut and (data_root / "round11" / "bitcoin11.pkl").exists():
        b11 = pd.read_pickle(data_root / "round11" / "bitcoin11.pkl")
        st_p = b11["chance"]["Storm index"][:n]
        st_u = b11["usual"][:n]
        ok = np.isfinite(st_p) & np.isfinite(st_u) & (st_u > 1e-6)
        storm_ratio = np.where(ok, st_p / np.maximum(st_u, 1e-6), 1.0)
    else:
        # Causal volatility-ratio proxy strictly from BTC prices (for cut mode)
        v_med = pd.Series(sg_b).rolling(504, min_periods=126).median().values
        ok = np.isfinite(sg_b) & np.isfinite(v_med) & (v_med > 1e-6)
        storm_ratio = np.where(ok, sg_b / np.maximum(v_med, 1e-6), 1.0)

    # Causal feature matrices
    x_price = price_features(lb)
    x_msci = E[MSCI_CONTEXT_COLS].values.astype(np.float64)
    x_macro = E[MACRO_CONTEXT_COLS].values.astype(np.float64)
    x_btc = np.column_stack([x_price, x_msci, x_macro])
    x_seq = build_sequence_tensor(p, E)
    risk_z = causal_risk_zscore(E)
    dn_asym = downside_asymmetry(lb)

    # Causal summary signal matrix X_SIG (for signal-fed policy ablation)
    # Use strictly causal forecasts in cut mode and exact Round 9/10 forecasts in full mode
    lead_for_sig = lead_fc_causal_seeds["all"] if cut else lead_fc_seeds["all"]
    stress_for_sig = causal_stress_fc if cut else w2_risk
    vol_ratio = np.nan_to_num(x_price[:, 9], nan=0.0)
    d200 = np.nan_to_num(x_price[:, 12], nan=0.0)
    x_sig = np.column_stack([
        np.clip((lead_for_sig[:, 0] - lead_for_sig[:, 1]) / (sg_b + 1e-6), -5.0, 5.0),
        np.clip((stress_for_sig[:, 0] - stress_for_sig[:, 1]) / (sg_b + 1e-6), -5.0, 5.0),
        np.clip(lead_for_sig[:, 1] / (sg_m + 1e-6), -5.0, 5.0),
        np.clip(z7["RHYTHM"][:n], -5.0, 5.0),
        np.clip(np.log(np.maximum(storm_ratio, 0.1)), -3.0, 3.0),
        vol_ratio,
        d200,
        np.clip(risk_z, -4.0, 4.0),
    ])
    x_sig = np.nan_to_num(x_sig, nan=0.0, posinf=0.0, neginf=0.0)

    # Simple daily returns R_all[t] = P[t+1]/P[t] - 1 (len n - 1)
    pv = p[list(ASSETS)].values.astype(np.float64)
    R_all = pv[1:] / pv[:-1] - 1.0

    i14 = idx_of(cal, "2014-01-02")
    i16 = idx_of(cal, "2016-01-04")
    i20 = idx_of(cal, "2020-01-02")
    i_end = n - 1

    return {
        "p": p,
        "E": E,
        "cal": cal,
        "n": n,
        "drift": drift,
        "sg_b": sg_b,
        "sg_m": sg_m,
        "R_all": R_all,
        "i14": i14,
        "i16": i16,
        "i20": i20,
        "i_end": i_end,
        "X_price": x_price,
        "X_btc": x_btc,
        "X_seq": x_seq,
        "X_sig": x_sig,
        "risk_z": risk_z,
        "dn_asym": dn_asym,
        "storm_ratio": storm_ratio,
        "rhythm_z": z7["RHYTHM"][:n],
        "rhythm_fc": rhythm_fc,
        "stress_fc": w2_risk,
        "causal_stress_fc": causal_stress_fc,
        "lead_fc": lead_fc_seeds,
        "lead_fc_causal": lead_fc_causal_seeds,
        "seeds_avail": seeds_avail,
        "cut": cut,
    }


# ---------------------------------------------------------------------------
# Exact Portfolio Wealth, Turnover, Metrics & Statistical Tests
# ---------------------------------------------------------------------------

def pos_to_weights(pos: np.ndarray) -> np.ndarray:
    """Convert discrete asset indices {0, 1, 2} to one-hot weight matrix [T, 3]."""
    pos = np.asarray(pos, dtype=np.int64)
    W = np.zeros((len(pos), 3), dtype=np.float64)
    W[np.arange(len(pos)), pos] = 1.0
    return W


def is_discrete_weights(W: np.ndarray) -> bool:
    W = np.asarray(W, dtype=np.float64)
    return bool(np.all((W < 1e-9) | (W > 1.0 - 1e-9)) and np.allclose(W.sum(axis=1), 1.0, atol=1e-7))


def wealth_discrete(pos: np.ndarray, R: np.ndarray, cost: np.ndarray = COST, capital: float = START_CAPITAL) -> np.ndarray:
    """Exact Round 5-10 discrete wealth path. Entry charged; final sale not charged."""
    pos = np.asarray(pos, dtype=np.int64)
    g = 1.0 + R[np.arange(len(pos)), pos]
    sw = np.r_[False, pos[1:] != pos[:-1]]
    fee = np.ones(len(pos), dtype=np.float64)
    fee[0] = 1.0 - cost[pos[0]]
    k = np.flatnonzero(sw)
    fee[k] = (1.0 - cost[pos[k - 1]]) * (1.0 - cost[pos[k]])
    return capital * np.r_[1.0, np.cumprod(g * fee)]


def wealth_weights(
    W: np.ndarray,
    R: np.ndarray,
    cost: np.ndarray = COST,
    capital: float = START_CAPITAL,
    rebal_tol: float = 1e-9,
) -> tuple[np.ndarray, float, int]:
    """Exact continuous simplex-weight wealth path, annualized one-way turnover, and trade count.

    For 1-hot discrete weight paths, matches wealth_discrete() exactly.
    For continuous weights, rebalances whenever |W[t] - W[t-1]|_1 > rebal_tol, charging exact
    proportional costs sum_i |z_i - held_i| * cost_i against drifted holdings.
    """
    W = np.asarray(W, dtype=np.float64)
    if W.ndim == 1:
        W = pos_to_weights(W)
    T = len(W)
    if is_discrete_weights(W):
        pos = np.argmax(W, axis=1)
        w_curve = wealth_discrete(pos, R, cost=cost, capital=capital)
        trades = int((pos[1:] != pos[:-1]).sum())
        years = max(T / 252.0, 1e-9)
        ann_turnover = float(trades / years)
        return w_curve, ann_turnover, trades

    out = np.empty(T + 1, dtype=np.float64)
    out[0] = capital
    init_fee = float((W[0] * cost).sum())
    held = W[0] * (capital * (1.0 - init_fee))
    total_turnover = 0.0
    trades = 0
    for t in range(T):
        if t > 0 and float(np.abs(W[t] - W[t - 1]).sum()) > rebal_tol:
            v = float(held.sum())
            if v > 0.0:
                drifted_w = held / v
                trade_oneway = 0.5 * float(np.abs(W[t] - drifted_w).sum())
                total_turnover += trade_oneway
                if trade_oneway > 1e-4:
                    trades += 1
                z = W[t] * v
                fee_frac = float((np.abs(z - held) * cost).sum()) / v
                held = z * max(1.0 - fee_frac, 0.0)
        held = held * (1.0 + R[t])
        out[t + 1] = float(held.sum())
    years = max(T / 252.0, 1e-9)
    return out, float(total_turnover / years), trades


def shift_series(W: np.ndarray, R: np.ndarray, cost: np.ndarray = COST, lo: int = 21) -> tuple[np.ndarray, np.ndarray]:
    """Circular-shift null distribution of (terminal wealth, max drawdown) for offsets >= lo."""
    W = np.asarray(W, dtype=np.float64)
    if W.ndim == 1:
        W = pos_to_weights(W)
    T = len(W)
    offs = np.arange(lo, T - lo + 1)
    finals = np.empty(len(offs), dtype=np.float64)
    falls = np.empty(len(offs), dtype=np.float64)
    disc = is_discrete_weights(W)
    pos = np.argmax(W, axis=1) if disc else None
    for idx, o in enumerate(offs):
        if disc:
            wc = wealth_discrete(np.roll(pos, o), R, cost=cost)
        else:
            wc, _, _ = wealth_weights(np.roll(W, o, axis=0), R, cost=cost)
        finals[idx] = wc[-1]
        falls[idx] = float((wc / np.maximum.accumulate(wc) - 1.0).min())
    return finals, falls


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


def surprise_timing_setup(bundle: dict[str, Any], i0: int, i1: int) -> dict[str, Any]:
    """Exact Round 9 8-class 30-day surprise-bit weights fitted strictly on 2012..2019."""
    p = bundle["p"]
    cal = p.index
    lb = np.log(p["BTC"].values)
    lm = np.log(p["MSCI"].values)

    def ahead(days: int, first: np.ndarray) -> np.ndarray:
        to = cal[first] + pd.Timedelta(days=days)
        j = cal.searchsorted(to, side="right") - 1
        return np.where(to <= cal[-1], j, -1)

    t0 = np.arange(i0, i1)
    j30 = ahead(30, t0)
    ok = j30 >= 0
    gap = np.where(ok, (lb[np.maximum(j30, 0)] - lb[t0]) - (lm[np.maximum(j30, 0)] - lm[t0]), np.nan)

    ce = np.log1p(np.array([-0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3]))
    a_ = cal.searchsorted(pd.Timestamp("2012-01-01"))
    b_ = cal.searchsorted(pd.Timestamp("2019-12-31"))
    past = np.arange(a_, b_)
    jp = ahead(30, past)
    ok_p = (cal[past] + pd.Timedelta(days=30)) <= pd.Timestamp("2019-12-31")
    past, jp = past[ok_p], jp[ok_p]
    past_gap = (lb[jp] - lb[past]) - (lm[jp] - lm[past])
    freq = np.bincount(np.digitize(past_gap, ce), minlength=8) / len(past)
    bits = -np.log2(np.maximum(freq, 1e-12))

    g_ok = gap[ok]
    wt = bits[np.digitize(g_ok, ce)]
    return {"ok": ok, "gap": g_ok, "wt": wt, "bits": bits, "freq": freq}


def timing_score(btc_weight: np.ndarray, setup: dict[str, Any], lo: int = 21) -> dict[str, float]:
    """Surprise-weighted and plain timing score with >=21-session circular shift p-values."""
    inn = np.asarray(btc_weight, dtype=np.float64)[setup["ok"]]
    g = setup["gap"]
    wt = setup["wt"]
    up, dn = g > 0.0, g < 0.0

    def _calc(arr: np.ndarray, w: np.ndarray) -> np.ndarray:
        return (w * arr)[..., up].sum(-1) / w[up].sum() - (w * arr)[..., dn].sum(-1) / w[dn].sum()

    T = len(inn)
    offs = np.arange(lo, T - lo + 1)
    circ = inn[(np.arange(T)[None] - offs[:, None]) % T]

    obs_w = float(_calc(inn, wt))
    sim_w = _calc(circ, wt)
    obs_p = float(_calc(inn, np.ones_like(wt)))
    sim_p = _calc(circ, np.ones_like(wt))
    return {
        "score": obs_w,
        "p_score": pval_ge(sim_w, obs_w),
        "plain_score": obs_p,
        "p_plain_score": pval_ge(sim_p, obs_p),
        "weighted_hits": float((wt * np.where(g > 0.0, inn, 1.0 - inn)).sum() / wt.sum()),
    }


def chimp_benchmark(
    changes: int,
    R: np.ndarray,
    seed: int = 0,
    B: int = 10_000,
    cost: np.ndarray = COST,
    continuous: bool = False,
) -> np.ndarray:
    """10,000 random chimpanzee terminal wealths matched to trade count."""
    rng = np.random.default_rng(1000 + seed)
    m = len(R)
    ch_rate = max(int(changes), 1) / float(m)
    out = np.empty(B, dtype=np.float64)
    if not continuous:
        for b in range(B):
            ch = rng.random(m) < ch_rate
            ch[0] = True
            k = np.flatnonzero(ch)
            a0 = int(rng.integers(3))
            steps = rng.integers(1, 3, len(k))
            assets = (a0 + np.r_[0, np.cumsum(steps[1:])]) % 3
            pos = np.repeat(assets, np.diff(np.r_[k, m]))
            out[b] = wealth_discrete(pos, R, cost=cost)[-1]
    else:
        # Random Dirichlet simplex weights changing at matched trade rate (exact proportional cost)
        for b in range(B):
            ch = rng.random(m) < ch_rate
            ch[0] = True
            k = np.flatnonzero(ch)
            w_nodes = rng.dirichlet(np.ones(3), size=len(k))
            W_sim = np.repeat(w_nodes, np.diff(np.r_[k, m]), axis=0)
            out[b] = wealth_weights(W_sim, R, cost=cost)[0][-1]
    return out


def core_metrics(
    W: np.ndarray,
    R: np.ndarray,
    cost: np.ndarray = COST,
    hold_btc_final: float | None = None,
) -> dict[str, Any]:
    """Fast summary metrics without permutation tests (used in validation and delay sweeps)."""
    if W.ndim == 1:
        W = pos_to_weights(W)
    wc, ann_turn, trades = wealth_weights(W, R, cost=cost)
    T = len(W)
    years = T / 252.0
    daily_r = wc[1:] / wc[:-1] - 1.0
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
    roll21 = np.sort(wc[21:] / wc[:-21] - 1.0)
    worst_5pct_21d = float(roll21[: max(1, int(0.05 * len(roll21)))].mean())
    out = {
        "final": float(wc[-1]),
        "ann_log_growth": ann_log_growth,
        "cagr": cagr,
        "vol": vol,
        "sharpe": sharpe,
        "calmar": calmar,
        "max_dd": max_dd,
        "mean_depth": mean_depth,
        "worst_5pct_21d": worst_5pct_21d,
        "trades": int(trades),
        "ann_turnover": float(ann_turn),
        "mean_weights": [float(W[:, a].mean()) for a in range(3)],
    }
    if hold_btc_final is not None:
        out["doublings_vs_btc"] = float(np.log2(max(wc[-1], 1e-9) / hold_btc_final))
    return out


def full_evaluation(
    W_lags: list[np.ndarray],
    R: np.ndarray,
    timing_ctx: dict[str, Any],
    hold_btc_final: float,
    joint_W0: np.ndarray | None = None,
    stress_W0: np.ndarray | None = None,
    chimp_seed: int = 0,
    B_chimps: int = 10_000,
    cost: np.ndarray = COST,
) -> dict[str, Any]:
    """Complete pre-registered evaluation across 0..5d lags, circular shifts, paired shifts, and 10k chimps."""
    W0 = W_lags[0] if W_lags[0].ndim == 2 else pos_to_weights(W_lags[0])
    m0 = core_metrics(W0, R, cost=cost, hold_btc_final=hold_btc_final)
    later_finals = []
    later_log_g = []
    for Wl in W_lags:
        ml = core_metrics(Wl, R, cost=cost, hold_btc_final=hold_btc_final)
        later_finals.append(ml["final"])
        later_log_g.append(ml["ann_log_growth"])

    # Circular shifts (>= 21 sessions)
    sh_finals, sh_falls = shift_series(W0, R, cost=cost, lo=21)
    log2_obs = float(np.log2(max(m0["final"], 1e-9)))
    log2_sh = np.log2(np.maximum(sh_finals, 1e-9))
    years = len(W0) / 252.0
    p_itself = pval_ge(log2_sh, log2_obs)
    p_fall = pval_ge(sh_falls, m0["max_dd"])
    dbl_itself = float(log2_obs - np.mean(log2_sh))

    # 10,000 chimpanzees (discrete benchmark matched to trade count; plus continuous if continuous weights)
    disc = is_discrete_weights(W0)
    ch_disc = np.log2(np.maximum(chimp_benchmark(m0["trades"], R, seed=chimp_seed, B=B_chimps, cost=cost, continuous=False), 1e-9))
    p_chimp = pval_ge(ch_disc, log2_obs)
    beats_chimps = float(np.mean(ch_disc < log2_obs))
    dbl_chimp = float(log2_obs - np.median(ch_disc))

    extra_chimp = {}
    if not disc:
        ch_cont = np.log2(np.maximum(chimp_benchmark(max(m0["trades"], 1), R, seed=chimp_seed + 500, B=B_chimps, cost=cost, continuous=True), 1e-9))
        extra_chimp["p_chimp_continuous"] = pval_ge(ch_cont, log2_obs)
        extra_chimp["beats_chimps_continuous"] = float(np.mean(ch_cont < log2_obs))

    # Surprise-weighted timing score
    ts = timing_score(W0[:, 0], timing_ctx, lo=21)

    # Paired circular-shift tests against Joint OR-Alarm and Market Stress
    paired = {}
    for label, ref_W in (("vs_joint", joint_W0), ("vs_stress", stress_W0)):
        if ref_W is None:
            continue
        ref_W = ref_W if ref_W.ndim == 2 else pos_to_weights(ref_W)
        ref_final = wealth_weights(ref_W, R, cost=cost)[0][-1]
        obs_diff = float(np.log2(max(m0["final"], 1e-9)) - np.log2(max(ref_final, 1e-9)))
        ref_sh_f, _ = shift_series(ref_W, R, cost=cost, lo=21)
        null_diff = log2_sh - np.log2(np.maximum(ref_sh_f, 1e-9))
        paired[label] = {
            "doublings_diff": obs_diff,
            "p_paired_shift": pval_ge(null_diff, obs_diff),
        }

    # Matched constant-share benchmark
    mw = np.array(m0["mean_weights"], dtype=np.float64)
    W_const = np.tile(mw, (len(W0), 1))
    wc_const, _, _ = wealth_weights(W_const, R, cost=cost)
    const_dd = float((wc_const / np.maximum.accumulate(wc_const) - 1.0).min())

    return (
        m0
        | {
            "later": [float(x) for x in later_finals],
            "mean_later": float(np.mean(later_finals)),
            "geom_mean_later": float(np.exp(np.mean(np.log(np.maximum(later_finals, 1e-9))))),
            "mean_later_ann_log_growth": float(np.mean(later_log_g)),
            "doublings_vs_itself": dbl_itself,
            "bits_per_year": float(dbl_itself / years),
            "p_itself": p_itself,
            "p_fall": p_fall,
            "shift_median_final": float(np.median(sh_finals)),
            "shift_median_dd": float(np.median(sh_falls)),
            "doublings_vs_chimp": dbl_chimp,
            "beats_chimps": beats_chimps,
            "p_chimp": p_chimp,
            "constant_share_final": float(wc_const[-1]),
            "constant_share_dd": const_dd,
            "paired": paired,
        }
        | ts
        | extra_chimp
    )


def val_score(W_lags: list[np.ndarray], R: np.ndarray, cost: np.ndarray = COST) -> float:
    """Pre-registered validation composite score from PLAN.txt Section 3."""
    m0 = core_metrics(W_lags[0], R, cost=cost)
    ann_gs = [core_metrics(Wl, R, cost=cost)["ann_log_growth"] for Wl in W_lags]
    return float(np.mean(ann_gs) - 0.5 * abs(m0["max_dd"]) - 0.002 * m0["ann_turnover"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 17 data loader and zero-data startup check.")
    parser.add_argument("--data-root", default=None, help="Path to cached raw research data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup self-check and exit.")
    args = parser.parse_args()
    if args.check:
        # Synthetic smoke test of exact wealth engine, circular shifts, and Holm adjustment
        rng = np.random.default_rng(0)
        R_syn = rng.normal(0.0004, 0.02, size=(120, 3))
        R_syn[:, 2] = 0.0001
        pos_syn = rng.integers(0, 3, size=120)
        w1 = wealth_discrete(pos_syn, R_syn)
        w2, _, tr = wealth_weights(pos_to_weights(pos_syn), R_syn)
        assert np.allclose(w1, w2, rtol=1e-12, atol=1e-9), "Discrete/continuous wealth mismatch"
        assert tr == int((pos_syn[1:] != pos_syn[:-1]).sum())
        assert holm_bonferroni([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]
        print(json.dumps({"status": "ok", "mode": "zero-data-check", "features_btc": len(BTC_FEATURE_NAMES), "features_price": len(PRICE_FEATURE_NAMES)}))
        return
    root = resolve_data_root(args.data_root)
    b = load_btc_bundle(root, cut=False)
    print(json.dumps({
        "status": "ok",
        "rows": b["n"],
        "start": str(b["cal"][0].date()),
        "end": str(b["cal"][-1].date()),
        "i20": b["i20"],
        "i_end": b["i_end"],
        "X_btc_shape": list(b["X_btc"].shape),
    }))


if __name__ == "__main__":
    main()
