#!/usr/bin/env python3
"""Round 18 Wave-2 additive methodological, invariance, and legacy-audit controls.

Strictly additive; does NOT modify any file sealed in HASHES.txt.
Produces wave2_controls18.json covering:
  1. Multi-cutoff raw-data truncation AND extreme post-cutoff corruption invariance
     at t_cut_1 = 2019-12-31 (exact train/test boundary) and t_cut_2 = 2022-12-30
     (mid-holdout): injects 100x price spikes, -99% crashes, 50x volume surges, and
     +5000 bps (+50.0 percentage point) rate/macro shocks on every session > t_cut
     across the raw archive files, and verifies 0.0 float64 max abs diff through t_cut
     across raw/tier-3/5-min features, rolling/vol-norm scalers, pre-2020 validation
     model scores, neural forecasts, portfolio weights, share/unit holdings, and
     step-local net wealth.
  2. Paired multi-asset horizon-overlap circular moving time-block bootstrap sensitivity
     (10,000 resamples, deterministic seed) for pre-2020-locked
     STATEFUL_HYSTERESIS_NET(W=63, H=252) (lag-0 and 0-5d delay-mean daily log-wealth
     increments, 2020-01-02 .. 2026-12-23) against RIDGE_RELATIVE_MATCHED_WH(63, 252),
     BUY_HOLD_BTC, EQUAL_WEIGHT, and JOINT_OR_ALARM across block lengths
     L in {21, 63, 126, 252} sessions (plus a non-overlapping L=252 diagnostic).
  3. Empirical audit of Round 17 research/round-17-policy/data17.py:433-494
     is_discrete_weights(W) whole-path fee-branching behavior inside wealth_weights():
     synthetic 3-step zero-return causality violation plus full read-only replay of all
     22 published Round 17 strategies (15 deterministic + 7 neural x 9 seeds) under both
     Round 17's wealth_weights() and Round 18's step-local wealth_ledger().

Resolves data strictly through --data-root or POWSEC_DATA_ROOT.
Supports --check for zero-data clean startup verification.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import pickle
import shutil
import sys
import tempfile
import time
import warnings
from pathlib import Path
from typing import Any

for _env_var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
R17_DIR = HERE.parent / "round-17-policy"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from data18 import (
    COST,
    HORIZONS,
    SEEDS,
    SIX_COINS,
    START_CAPITAL,
    build_horizon_targets,
    build_tier_channels,
    build_window_representations,
    forecast_skill_metrics,
    get_asset_price_matrix,
    idx_of,
    load_round18_bundle,
    ny_session_utc_timestamps,
    portfolio_metrics,
    project_simplex,
    resolve_data_root,
    preprocess_channels,
    validation_composite_score,
    wealth_ledger,
)
from models18 import (
    DIRECT_POLICY_ARCHS,
    NEURAL_ARCHS,
    apply_seq_scaler,
    apply_tab_scaler,
    build_benchmark_allocation,
    fit_seq_scaler,
    fit_tab_scaler,
    translate_signals_to_weights,
    walkforward_predict,
)

WAVE2_SEED = 20261227
BOOT_RESAMPLES = 10_000
BLOCK_LENGTHS = (21, 63, 126, 252)
CUTOFF_DATES = ("2019-12-31", "2022-12-30")
HOLDOUT_PRED_YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
PRE2020_EVAL_YEARS = [2017, 2018, 2019]


# ---------------------------------------------------------------------------
# Helpers: Exact Ledger With Unit Tracking & Raw Diff Utility
# ---------------------------------------------------------------------------

def _max_abs_diff_with_mask(a: np.ndarray, b: np.ndarray) -> tuple[float, int]:
    """Compare two float arrays checking finite/NaN mask parity and max abs diff."""
    a_arr = np.asarray(a, dtype=np.float64)
    b_arr = np.asarray(b, dtype=np.float64)
    if a_arr.shape != b_arr.shape:
        raise ValueError(f"Shape mismatch: {a_arr.shape} vs {b_arr.shape}")
    fin_a = np.isfinite(a_arr)
    fin_b = np.isfinite(b_arr)
    mask_mm = int(np.sum(fin_a != fin_b))
    both = fin_a & fin_b
    diff = float(np.max(np.abs(a_arr[both] - b_arr[both]))) if np.any(both) else 0.0
    return diff, mask_mm


def trace_ledger_with_units(
    W_target: np.ndarray,
    R: np.ndarray,
    px_start: np.ndarray,
    cost: np.ndarray = COST,
    capital: float = START_CAPITAL,
    rebal_mask: np.ndarray | None = None,
    hold_tol: float = 1e-12,
) -> dict[str, Any]:
    """Mirror data18.wealth_ledger step-by-step and also record exact share/unit holdings."""
    W = project_simplex(np.asarray(W_target, dtype=np.float64))
    R_arr = np.asarray(R, dtype=np.float64)
    px = np.maximum(np.asarray(px_start, dtype=np.float64), 1e-12)
    cost_arr = np.asarray(cost, dtype=np.float64)
    T, A = W.shape
    rmask = np.asarray(rebal_mask, dtype=bool) if rebal_mask is not None else None

    wealth = np.empty(T + 1, dtype=np.float64)
    held_dollars = np.empty((T, A), dtype=np.float64)
    held_units = np.empty((T, A), dtype=np.float64)
    fees = np.zeros(T, dtype=np.float64)
    wealth[0] = float(capital)

    fee0 = float(np.dot(cost_arr, W[0]))
    fees[0] = fee0
    held = float(capital) * max(1.0 - fee0, 0.0) * W[0]
    held_dollars[0] = held.copy()
    held_units[0] = held / px[0]
    held = held * (1.0 + R_arr[0])
    wealth[1] = float(held.sum())

    for t in range(1, T):
        v = float(held.sum())
        if v <= 0.0:
            held_dollars[t] = 0.0
            held_units[t] = 0.0
            wealth[t + 1] = 0.0
            continue
        w_drift = held / v
        do_hold = (rmask is not None) and (not bool(rmask[t]))
        if not do_hold:
            diff = np.abs(W[t] - w_drift)
            oneway = 0.5 * float(diff.sum())
            if oneway > hold_tol:
                fee_t = float(np.dot(cost_arr, diff))
                fees[t] = fee_t
                v_after = v * max(1.0 - fee_t, 0.0)
                held = v_after * W[t]
        held_dollars[t] = held.copy()
        held_units[t] = held / px[t]
        held = held * (1.0 + R_arr[t])
        wealth[t + 1] = float(held.sum())

    ref = wealth_ledger(W_target, R, cost=cost, capital=capital, rebal_mask=rebal_mask, hold_tol=hold_tol)
    ledger_err = float(np.max(np.abs(wealth - ref["wealth"])))
    assert ledger_err == 0.0, f"Unit-tracing mirror diverged from wealth_ledger: {ledger_err}"
    return {
        "wealth": wealth,
        "held_dollars": held_dollars,
        "held_units": held_units,
        "fees": fees,
    }


# ---------------------------------------------------------------------------
# 1. Multi-Cutoff Raw-Data Truncation & Extreme Post-Cutoff Corruption Audit
# ---------------------------------------------------------------------------

def _cut_utc_close_ny(cut_date: str) -> int:
    return int(
        (pd.Timestamp(cut_date) + pd.Timedelta(hours=16))
        .tz_localize("America/New_York")
        .tz_convert("UTC")
        .timestamp()
    )


def _materialize_yahoo_variant(
    src: Path,
    dst: Path,
    cut_date: str,
    mode: str,
) -> None:
    obj = json.loads(src.read_text(encoding="utf-8"))
    res = obj["chart"]["result"][0]
    ts = res["timestamp"]
    dts = (
        pd.to_datetime(ts, unit="s", utc=True)
        .tz_convert("America/New_York")
        .normalize()
        .tz_localize(None)
    )
    cut_ts = pd.Timestamp(cut_date)
    q = res["indicators"]["quote"][0]
    adj_list = res["indicators"].get("adjclose", [])
    has_adj = bool(adj_list and "adjclose" in adj_list[0])

    if mode == "truncated":
        keep = [i for i, dt in enumerate(dts) if dt <= cut_ts]
        res["timestamp"] = [ts[i] for i in keep]
        for col in ("open", "high", "low", "close", "volume"):
            if col in q and isinstance(q[col], list):
                q[col] = [q[col][i] for i in keep]
        if has_adj:
            adj_list[0]["adjclose"] = [adj_list[0]["adjclose"][i] for i in keep]
    elif mode == "corrupted":
        post_idx = 0
        for i, dt in enumerate(dts):
            if dt > cut_ts:
                mult = 100.0 if (post_idx % 2 == 0) else 0.01
                for col in ("open", "high", "low", "close"):
                    if col in q and q[col][i] is not None:
                        q[col][i] = float(q[col][i]) * mult
                if "volume" in q and q["volume"][i] is not None:
                    q["volume"][i] = float(q["volume"][i]) * 50.0
                if has_adj and adj_list[0]["adjclose"][i] is not None:
                    adj_list[0]["adjclose"][i] = float(adj_list[0]["adjclose"][i]) * mult
                post_idx += 1
    else:
        raise ValueError(f"Unknown mode: {mode}")

    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(obj), encoding="utf-8")


def _materialize_cm_variant(src: Path, dst: Path, cut_date: str, mode: str) -> None:
    rows = json.loads(src.read_text(encoding="utf-8"))
    cut_ts = pd.Timestamp(cut_date)
    if mode == "truncated":
        out = [r for r in rows if (pd.Timestamp(r["time"][:10]) + pd.Timedelta(days=1)) <= cut_ts]
    elif mode == "corrupted":
        out = []
        post_idx = 0
        for r in rows:
            dt = pd.Timestamp(r["time"][:10]) + pd.Timedelta(days=1)
            if dt > cut_ts:
                mult = 100.0 if (post_idx % 2 == 0) else 0.01
                r = dict(r)
                if r.get("PriceUSD") not in (None, ""):
                    r["PriceUSD"] = str(float(r["PriceUSD"]) * mult)
                post_idx += 1
            out.append(r)
    else:
        raise ValueError(f"Unknown mode: {mode}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(out), encoding="utf-8")


def _materialize_npz_variant(
    src: Path,
    dst: Path,
    cut_utc: int,
    mode: str,
    price_keys: tuple[str, ...],
) -> int:
    z = np.load(src)
    data = {k: z[k].copy() for k in z.files}
    ts = data["ts"]
    if mode == "truncated":
        keep = ts < cut_utc
        n_post = int(np.sum(~keep))
        if int(np.sum(keep)) == 0:
            # data18.py:536 raises IndexError on 0-row npz arrays because
            # uniq = np.r_[True, ts[1:] != ts[:-1]] has length 1. Insert one
            # pre-calendar zero-volume NaN-price sentinel (ts=0, 1970-01-01) so
            # zero post-cutoff rows remain and all calendar sessions match identically.
            data = {
                k: (
                    np.array([0], dtype=np.int64)
                    if k == "ts"
                    else np.array([0.0 if k == "volume" else np.nan], dtype=np.float64)
                )
                for k in data
            }
        else:
            for k in data:
                data[k] = data[k][keep]
    elif mode == "corrupted":
        post = np.flatnonzero(ts >= cut_utc)
        mult = np.where((np.arange(len(post)) % 2) == 0, 100.0, 0.01)
        for pk in price_keys:
            if pk in data:
                data[pk] = data[pk].astype(np.float64, copy=False)
                data[pk][post] = data[pk][post] * mult
        if "volume" in data:
            data["volume"] = data["volume"].astype(np.float64, copy=False)
            data["volume"][post] = np.maximum(data["volume"][post], 1.0) * 50.0
        n_post = int(len(post))
    else:
        raise ValueError(f"Unknown mode: {mode}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    np.savez(dst, **data)
    return n_post


def materialize_variant_root(src_root: Path, dst_root: Path, cut_date: str, mode: str) -> dict[str, int]:
    """Build a physically truncated or post-cutoff-corrupted copy of every raw archive file."""
    cut_utc = _cut_utc_close_ny(cut_date)
    stats: dict[str, int] = {}

    # 1. round7/full7.pkl (and cut7.pkl alias)
    d7 = pd.read_pickle(src_root / "round7" / "full7.pkl")
    p_orig, E_orig, drift_orig = d7["A"]["btc"]
    cal = p_orig.index
    i_cut = idx_of(cal, cut_date, side="right")
    n_cut = i_cut + 1
    assert str(cal[i_cut].date()) == cut_date, f"Expected {cut_date}, got {cal[i_cut].date()}"

    d7_new = {"A": {}, "f5": d7.get("f5")}
    for leg, (p_leg, E_leg, dr_leg) in d7["A"].items():
        if mode == "truncated":
            d7_new["A"][leg] = (
                p_leg.iloc[:n_cut].copy(),
                E_leg.iloc[:n_cut].copy(),
                np.asarray(dr_leg[:n_cut]).copy(),
            )
        elif mode == "corrupted":
            p_c = p_leg.copy().astype(np.float64)
            E_c = E_leg.copy().astype(np.float64)
            dr_c = np.asarray(dr_leg, dtype=np.float64).copy()
            n_post = len(p_c) - n_cut
            alt = np.where((np.arange(n_post) % 2) == 0, 100.0, 0.01)
            for col in p_c.columns:
                p_c.iloc[n_cut:, p_c.columns.get_loc(col)] = (
                    p_c.iloc[n_cut:, p_c.columns.get_loc(col)].values * alt
                )
            # +5000 bps (+50.0 percentage point) shock on every macro/rate feature column
            e_post = E_c.iloc[n_cut:].values
            E_c.iloc[n_cut:, :] = np.where(np.isfinite(e_post), e_post + 50.0, 50.0)
            dr_c[n_cut:] = dr_c[n_cut:] + np.where((np.arange(n_post) % 2) == 0, 5.0, -5.0)
            d7_new["A"][leg] = (p_c, E_c, dr_c)
        else:
            raise ValueError(f"Unknown mode: {mode}")

    (dst_root / "round7").mkdir(parents=True, exist_ok=True)
    with (dst_root / "round7" / "full7.pkl").open("wb") as fh:
        pickle.dump(d7_new, fh, protocol=pickle.HIGHEST_PROTOCOL)
    with (dst_root / "round7" / "cut7.pkl").open("wb") as fh:
        pickle.dump(d7_new, fh, protocol=pickle.HIGHEST_PROTOCOL)
    stats["daily_rows_after_cutoff"] = int(len(cal) - n_cut)

    # 2. round9/models9.pkl (and models9cut.pkl alias)
    m9 = pd.read_pickle(src_root / "round9" / "models9.pkl")
    if mode == "truncated":
        m9_new = {
            "nets": {k: (v[0][:n_cut].copy(), v[1]) for k, v in m9["nets"].items()},
            "experts": {k: v[:n_cut].copy() for k, v in m9["experts"].items()},
        }
    else:
        nets_c = {}
        for k, (arr, vdict) in m9["nets"].items():
            ac = np.asarray(arr, dtype=np.float64).copy()
            ac[n_cut:] = 100.0
            nets_c[k] = (ac, vdict)
        exp_c = {}
        for k, arr in m9["experts"].items():
            ac = np.asarray(arr, dtype=np.float64).copy()
            ac[n_cut:] = 100.0
            exp_c[k] = ac
        m9_new = {"nets": nets_c, "experts": exp_c}
    (dst_root / "round9").mkdir(parents=True, exist_ok=True)
    with (dst_root / "round9" / "models9.pkl").open("wb") as fh:
        pickle.dump(m9_new, fh, protocol=pickle.HIGHEST_PROTOCOL)
    with (dst_root / "round9" / "models9cut.pkl").open("wb") as fh:
        pickle.dump(m9_new, fh, protocol=pickle.HIGHEST_PROTOCOL)

    # 3. round6/wave2.pkl
    w2_src = src_root / "round6" / "wave2.pkl"
    if w2_src.exists():
        w2 = pd.read_pickle(w2_src)
        w2_new = dict(w2)
        w2_new["avg"] = dict(w2["avg"])
        risk = np.asarray(w2["avg"]["RISK"], dtype=np.float64).copy()
        if mode == "truncated":
            risk = risk[:n_cut].copy()
        else:
            risk[n_cut:] = 50.0
        w2_new["avg"]["RISK"] = risk
        (dst_root / "round6").mkdir(parents=True, exist_ok=True)
        with (dst_root / "round6" / "wave2.pkl").open("wb") as fh:
            pickle.dump(w2_new, fh, protocol=pickle.HIGHEST_PROTOCOL)

    # 4. 5-min BTC & 1h 6-coin npz files
    stats["btc_5m_bars_after_cutoff"] = _materialize_npz_variant(
        src_root / "round4" / "shared-data" / "btc-5min.npz",
        dst_root / "round4" / "shared-data" / "btc-5min.npz",
        cut_utc=cut_utc,
        mode=mode,
        price_keys=("open", "high", "low", "close"),
    )
    for coin in SIX_COINS:
        n_c = _materialize_npz_variant(
            src_root / "round4" / "shared-data" / f"{coin}-1h.npz",
            dst_root / "round4" / "shared-data" / f"{coin}-1h.npz",
            cut_utc=cut_utc,
            mode=mode,
            price_keys=("open", "high", "low", "close"),
        )
        stats[f"{coin}_1h_bars_after_cutoff"] = n_c

    # 5. Yahoo OHLCV JSONs
    for rel in (
        "round12/data/msci_world.json",
        "round7/data/y_BIL.json",
        "round6/data/y_SHY.json",
        "round6/data/y_SPY.json",
    ):
        _materialize_yahoo_variant(src_root / rel, dst_root / rel, cut_date=cut_date, mode=mode)

    # 6. Coin Metrics JSON fallbacks
    for coin in SIX_COINS:
        if coin == "btc":
            continue
        cm_src = src_root / "round7" / "data" / f"cm_{coin}.json"
        if cm_src.exists():
            _materialize_cm_variant(cm_src, dst_root / "round7" / "data" / f"cm_{coin}.json", cut_date=cut_date, mode=mode)

    return stats


_INV_CTX: dict[str, Any] = {}


def _init_inv_worker(full_root: str, trunc_root: str, corr_root: str) -> None:
    global _INV_CTX
    _INV_CTX = {
        "full": load_round18_bundle(Path(full_root), cut=False),
        "truncated": load_round18_bundle(Path(trunc_root), cut=False),
        "corrupted": load_round18_bundle(Path(corr_root), cut=False),
    }


def _inv_arch_worker(
    task: tuple[str, int, int, dict[str, Any], str, str, list[int], bool]
) -> tuple[str, str, dict[str, Any]]:
    arch, W, H, cfg, cut_date, variant_name, eval_years, is_primary = task
    bf = _INV_CTX["full"]
    bv = _INV_CTX[variant_name]
    i_cut = idx_of(bf["cal"], cut_date, side="right")
    n_cut = i_cut + 1
    assert bv["n"] >= n_cut

    tier = str(cfg.get("tier", "tier2"))
    prep = str(cfg.get("price_rep", "close"))
    pnorm = str(cfg.get("preprocess", "vol_norm"))
    rule = str(cfg.get("rebalance_rule", "conviction_hysteresis"))

    px_f, _ = get_asset_price_matrix(bf, price_rep=prep, crypto_leg="btc")
    px_v, _ = get_asset_price_matrix(bv, price_rep=prep, crypto_leg="btc")
    Sf, _ = build_tier_channels(bf, tier=tier, price_rep=prep, crypto_leg="btc")
    Sv, _ = build_tier_channels(bv, tier=tier, price_rep=prep, crypto_leg="btc")
    Pf = preprocess_channels(Sf, mode=pnorm)
    Pv = preprocess_channels(Sv, mode=pnorm)

    feat_diff, feat_mm = _max_abs_diff_with_mask(Pf[:n_cut], Pv[:n_cut])

    rep_f = build_window_representations(Pf, W)
    rep_v = build_window_representations(Pv, W)
    tgt_f = build_horizon_targets(px_f, H)
    tgt_v = build_horizon_targets(px_v, H)

    # Check fold scaler mean/std/mask invariance on every walk-forward fold through cut_date
    use_seq = arch in ("GRU_SEQ", "CLASSIC_TDNN", "DILATED_MULTISCALE_TDNN", "SEQ2SEQ_WINDOW_TDNN", "PATCH_ATTENTION_NET")
    scaler_diff = 0.0
    scaler_mm = 0
    for yr in eval_years:
        a = idx_of(bf["cal"], f"{yr}-01-01")
        cutoff = a - 1
        max_k = cutoff - H
        if max_k < 0:
            continue
        mf = rep_f["valid_x"].copy() & tgt_f["valid_y"].copy()
        mv = rep_v["valid_x"].copy() & tgt_v["valid_y"].copy()
        mf[max_k + 1 :] = False
        mv[max_k + 1 :] = False
        tf_idx = np.flatnonzero(mf)
        tv_idx = np.flatnonzero(mv)
        assert np.array_equal(tf_idx, tv_idx), f"Train index mismatch for {arch} yr={yr}"
        if len(tf_idx) < 40:
            continue
        if use_seq:
            sc_f = fit_seq_scaler(rep_f["X_seq"][tf_idx], min_valid=20)
            sc_v = fit_seq_scaler(rep_v["X_seq"][tv_idx], min_valid=20)
        else:
            sc_f = fit_tab_scaler(rep_f["X_tab"][tf_idx], min_valid=20)
            sc_v = fit_tab_scaler(rep_v["X_tab"][tv_idx], min_valid=20)
        for part_f, part_v in zip(sc_f, sc_v):
            d_p, m_p = _max_abs_diff_with_mask(part_f, part_v)
            scaler_diff = max(scaler_diff, d_p)
            scaler_mm += m_p

    wf_f = walkforward_predict(arch, bf["cal"], rep_f, tgt_f, eval_years=eval_years, seed=0, config=cfg)
    wf_v = walkforward_predict(arch, bv["cal"], rep_v, tgt_v, eval_years=eval_years, seed=0, config=cfg)

    start_dec = bf["i17"] if cut_date == "2019-12-31" else bf["i20"]
    p_diff, p_mm = _max_abs_diff_with_mask(
        wf_f["P_pred"][start_dec - 1 : n_cut],
        wf_v["P_pred"][start_dec - 1 : n_cut],
    )

    # Pre-2020 validation model scores (2017-01-03 .. 2019-12-31, label maturity <= 2019-12-31)
    i17, i19_end = bf["i17"], bf["i19_end"]
    val_mask_f = np.zeros(bf["n"], dtype=bool)
    val_mask_f[i17:i19_end] = (np.arange(bf["n"])[i17:i19_end] + H) <= i19_end
    val_mask_v = np.zeros(bv["n"], dtype=bool)
    val_mask_v[i17:i19_end] = (np.arange(bv["n"])[i17:i19_end] + H) <= i19_end
    fm_f = forecast_skill_metrics(wf_f["P_pred"], tgt_f, val_mask_f)
    fm_v = forecast_skill_metrics(wf_v["P_pred"], tgt_v, val_mask_v)

    direct = arch in DIRECT_POLICY_ARCHS
    R_val_f = bf["R_close"][i17:i19_end]
    R_val_v = bv["R_close"][i17:i19_end]
    val_wl_f, val_rm_f, val_wl_v, val_rm_v = [], [], [], []
    for d in range(6):
        w1, r1 = translate_signals_to_weights(wf_f["P_pred"], i17, i19_end, H=H, lag=1 + d, rule=rule, direct_policy=direct)
        w2, r2 = translate_signals_to_weights(wf_v["P_pred"], i17, i19_end, H=H, lag=1 + d, rule=rule, direct_policy=direct)
        val_wl_f.append(w1)
        val_rm_f.append(r1)
        val_wl_v.append(w2)
        val_rm_v.append(r2)
    vs_f = validation_composite_score(val_wl_f, val_rm_f, R_val_f, mean_pairwise_auc=fm_f["mean_pairwise_auc"])
    vs_v = validation_composite_score(val_wl_v, val_rm_v, R_val_v, mean_pairwise_auc=fm_v["mean_pairwise_auc"])
    val_score_diff = float(abs(vs_f["val_score"] - vs_v["val_score"]))
    val_auc_diff = float(abs(fm_f["mean_pairwise_auc"] - fm_v["mean_pairwise_auc"]))
    val_final_diff = float(abs(vs_f["lag0"]["final"] - vs_v["lag0"]["final"]))

    # Portfolio weights, share/unit holdings, and step-local net wealth through close of cut_date
    w_f, rm_f = translate_signals_to_weights(wf_f["P_pred"], start_dec, i_cut, H=H, lag=1, rule=rule, direct_policy=direct)
    w_v, rm_v = translate_signals_to_weights(wf_v["P_pred"], start_dec, i_cut, H=H, lag=1, rule=rule, direct_policy=direct)
    weight_diff, _ = _max_abs_diff_with_mask(w_f, w_v)
    rm_diff = int(np.sum(rm_f != rm_v))

    tr_f = trace_ledger_with_units(
        w_f, bf["R_close"][start_dec:i_cut], bf["pv_close"][start_dec:i_cut], cost=COST, capital=START_CAPITAL, rebal_mask=rm_f
    )
    tr_v = trace_ledger_with_units(
        w_v, bv["R_close"][start_dec:i_cut], bv["pv_close"][start_dec:i_cut], cost=COST, capital=START_CAPITAL, rebal_mask=rm_v
    )
    unit_diff, _ = _max_abs_diff_with_mask(tr_f["held_units"], tr_v["held_units"])
    dollar_diff, _ = _max_abs_diff_with_mask(tr_f["held_dollars"], tr_v["held_dollars"])
    wealth_diff, _ = _max_abs_diff_with_mask(tr_f["wealth"], tr_v["wealth"])

    passed = bool(
        feat_mm == 0
        and feat_diff == 0.0
        and scaler_mm == 0
        and scaler_diff == 0.0
        and p_mm == 0
        and p_diff == 0.0
        and val_score_diff == 0.0
        and val_auc_diff == 0.0
        and val_final_diff == 0.0
        and weight_diff == 0.0
        and rm_diff == 0
        and unit_diff == 0.0
        and dollar_diff == 0.0
        and wealth_diff == 0.0
    )

    label = f"{arch}__LOCKED" if is_primary else arch
    return (
        variant_name,
        label,
        {
            "arch": arch,
            "W": W,
            "H": H,
            "tier": tier,
            "price_rep": prep,
            "max_feature_abs_diff": feat_diff,
            "feature_mask_mismatches": feat_mm,
            "max_scaler_abs_diff": scaler_diff,
            "scaler_mask_mismatches": scaler_mm,
            "max_forecast_prob_abs_diff": p_diff,
            "forecast_mask_mismatches": p_mm,
            "pre2020_val_score_ref": float(vs_f["val_score"]),
            "pre2020_val_score_abs_diff": val_score_diff,
            "pre2020_val_auc_abs_diff": val_auc_diff,
            "pre2020_val_lag0_final_abs_diff": val_final_diff,
            "max_weight_abs_diff": weight_diff,
            "differing_rebalance_sessions": rm_diff,
            "max_share_unit_abs_diff": unit_diff,
            "max_held_dollar_abs_diff": dollar_diff,
            "max_net_wealth_abs_diff": wealth_diff,
            "passed": passed,
        },
    )


def _check_feature_and_scaler_matrix(bf: dict[str, Any], bv: dict[str, Any], n_cut: int) -> dict[str, Any]:
    """Verify exact 0.0 diff across raw/5-min proxy, tier2/tier3 channels, and all 4 scalers."""
    btc5_diffs: dict[str, float] = {}
    for k in ("vw_proxy_full", "vw_proxy_rth", "vw_proxy_morning", "open_0930", "close_1600", "vol_session"):
        d, mm = _max_abs_diff_with_mask(bf["btc5"][k][:n_cut], bv["btc5"][k][:n_cut])
        assert mm == 0 and d == 0.0, f"btc5[{k}] diff={d}, mm={mm}"
        btc5_diffs[k] = d

    px_diff, px_mm = _max_abs_diff_with_mask(bf["pv_close"][:n_cut], bv["pv_close"][:n_cut])
    pvw_diff, pvw_mm = _max_abs_diff_with_mask(bf["pv_vw"][:n_cut], bv["pv_vw"][:n_cut])
    e_diff, e_mm = _max_abs_diff_with_mask(bf["E"].values[:n_cut], bv["E"].values[:n_cut])
    assert px_mm == 0 and pvw_mm == 0 and e_mm == 0

    tier_scaler_diffs: dict[str, Any] = {}
    max_all_feat = max(px_diff, pvw_diff, e_diff, max(btc5_diffs.values()))
    max_all_scaler = 0.0
    for tier, prep in (("tier2", "close"), ("tier3", "vw_proxy_5m")):
        Sf, _ = build_tier_channels(bf, tier=tier, price_rep=prep, crypto_leg="btc")
        Sv, _ = build_tier_channels(bv, tier=tier, price_rep=prep, crypto_leg="btc")
        raw_d, raw_mm = _max_abs_diff_with_mask(Sf[:n_cut], Sv[:n_cut])
        assert raw_mm == 0
        max_all_feat = max(max_all_feat, raw_d)
        sc_map: dict[str, float] = {}
        for pnorm in ("vol_norm", "rolling_rank", "expanding_z", "ewma_detrend"):
            Pf = preprocess_channels(Sf, mode=pnorm)
            Pv = preprocess_channels(Sv, mode=pnorm)
            pd_v, pm_v = _max_abs_diff_with_mask(Pf[:n_cut], Pv[:n_cut])
            assert pm_v == 0
            sc_map[pnorm] = pd_v
            max_all_scaler = max(max_all_scaler, pd_v)
        tier_scaler_diffs[f"{tier}_{prep}"] = {"raw_max_abs_diff": raw_d, "scalers": sc_map}

    # Verify JOINT_OR_ALARM raw forecasts through cut_date too
    # (note: data18.py:582 causal_stress_ridge checks ok30=(cal+30d)<=cal[-1],
    # which can differ on the single last truncated boundary row n_cut-1 when
    # cal[k]+30d lands on a holiday and searchsorted snaps back to cal[-1]).
    lead_d, lead_mm = _max_abs_diff_with_mask(bf["lead_fc"][:n_cut], bv["lead_fc"][:n_cut])
    stress_d, stress_mm = _max_abs_diff_with_mask(bf["stress_fc"][:n_cut], bv["stress_fc"][:n_cut])
    cstress_d, cstress_mm = _max_abs_diff_with_mask(bf["causal_stress_fc"][:n_cut], bv["causal_stress_fc"][:n_cut])
    cstress_interior_d, cstress_interior_mm = _max_abs_diff_with_mask(
        bf["causal_stress_fc"][: n_cut - 1], bv["causal_stress_fc"][: n_cut - 1]
    )
    assert lead_mm == 0 and stress_mm == 0 and cstress_mm == 0 and cstress_interior_mm == 0

    return {
        "raw_pv_close_max_abs_diff": px_diff,
        "raw_pv_vw_proxy_max_abs_diff": pvw_diff,
        "raw_macro_E_max_abs_diff": e_diff,
        "btc_5min_proxy_diffs": btc5_diffs,
        "tier_and_scaler_diffs": tier_scaler_diffs,
        "prior_round_forecast_diffs": {
            "lead_fc": lead_d,
            "stress_fc": stress_d,
            "causal_stress_fc_through_t_cut": cstress_d,
            "causal_stress_fc_interior_before_t_cut": cstress_interior_d,
            "causal_stress_fc_boundary_note": (
                "Non-zero diff only on the single final truncated session row t_cut when "
                "data18.py:582 ok30=(cal+30d)<=cal[-1] clips a holiday-snapped j30 label; "
                "never enters any Round 18 feature, scaler, model, or t_cut decision (lag>=1)."
                if cstress_d > 0.0
                else "Exact 0.0 everywhere including boundary row."
            ),
        },
        "max_raw_and_tier_feature_diff": float(max_all_feat),
        "max_all_scaler_diff": float(max_all_scaler),
        "passed": bool(
            max_all_feat == 0.0
            and max_all_scaler == 0.0
            and lead_d == 0.0
            and stress_d == 0.0
            and cstress_interior_d == 0.0
        ),
    }


def run_multi_cutoff_invariance(data_root: Path, locked_primary: dict[str, Any], workers: int) -> dict[str, Any]:
    """Run full-pipeline truncation and extreme post-cutoff corruption checks at 2019-12-31 & 2022-12-30."""
    p_arch = str(locked_primary["arch"])
    p_W = int(locked_primary["W"])
    p_H = int(locked_primary["H"])
    p_cfg = dict(locked_primary["config"])
    tier3_cfg = {**p_cfg, "tier": "tier3", "price_rep": "vw_proxy_5m", "preprocess": "vol_norm", "epochs": 20}
    all_models = [*NEURAL_ARCHS, "RIDGE_RELATIVE"]

    bf = load_round18_bundle(data_root, cut=False)
    cutoff_reports: dict[str, Any] = {}
    all_passed = True

    for cut_date in CUTOFF_DATES:
        t_c = time.perf_counter()
        i_cut = idx_of(bf["cal"], cut_date, side="right")
        n_cut = i_cut + 1
        eval_years = [2017, 2018, 2019] if cut_date == "2019-12-31" else [2017, 2018, 2019, 2020, 2021, 2022]

        with tempfile.TemporaryDirectory(prefix=f"r18_inv_{cut_date}_") as tmp_dir:
            trunc_root = Path(tmp_dir) / "truncated"
            corr_root = Path(tmp_dir) / "corrupted"
            trunc_stats = materialize_variant_root(data_root, trunc_root, cut_date, mode="truncated")
            corr_stats = materialize_variant_root(data_root, corr_root, cut_date, mode="corrupted")

            b_tr = load_round18_bundle(trunc_root, cut=False)
            b_co = load_round18_bundle(corr_root, cut=False)
            feat_tr = _check_feature_and_scaler_matrix(bf, b_tr, n_cut)
            feat_co = _check_feature_and_scaler_matrix(bf, b_co, n_cut)

            tasks = []
            for variant_name in ("truncated", "corrupted"):
                # Locked primary config (tier2 close) + matched linear RIDGE
                tasks.append((p_arch, p_W, p_H, p_cfg, cut_date, variant_name, eval_years, True))
                tasks.append(("RIDGE_RELATIVE", p_W, p_H, p_cfg, cut_date, variant_name, eval_years, True))
                # Full 10-model tier3 + 5-min bar-volume-weighted proxy sweep
                for m in all_models:
                    tasks.append((m, p_W, p_H, tier3_cfg, cut_date, variant_name, eval_years, False))

            per_variant: dict[str, dict[str, Any]] = {"truncated": {}, "corrupted": {}}
            with ProcessPoolExecutor(
                max_workers=workers,
                initializer=_init_inv_worker,
                initargs=(str(data_root), str(trunc_root), str(corr_root)),
            ) as ex:
                for vname, mlabel, mres in ex.map(_inv_arch_worker, tasks):
                    per_variant[vname][mlabel] = mres

        summary_v: dict[str, Any] = {}
        for vname, feat_rep, m_stats in (
            ("truncated", feat_tr, trunc_stats),
            ("corrupted", feat_co, corr_stats),
        ):
            m_dict = per_variant[vname]
            max_feat = max(
                feat_rep["max_raw_and_tier_feature_diff"],
                max(r["max_feature_abs_diff"] for r in m_dict.values()),
            )
            max_scaler = max(
                feat_rep["max_all_scaler_diff"],
                max(r["max_scaler_abs_diff"] for r in m_dict.values()),
            )
            max_val_score = max(r["pre2020_val_score_abs_diff"] for r in m_dict.values())
            max_val_auc = max(r["pre2020_val_auc_abs_diff"] for r in m_dict.values())
            max_val_final = max(r["pre2020_val_lag0_final_abs_diff"] for r in m_dict.values())
            max_fc = max(r["max_forecast_prob_abs_diff"] for r in m_dict.values())
            max_w = max(r["max_weight_abs_diff"] for r in m_dict.values())
            max_units = max(r["max_share_unit_abs_diff"] for r in m_dict.values())
            max_dollars = max(r["max_held_dollar_abs_diff"] for r in m_dict.values())
            max_wealth = max(r["max_net_wealth_abs_diff"] for r in m_dict.values())
            v_ok = bool(feat_rep["passed"] and all(r["passed"] for r in m_dict.values()))
            all_passed = all_passed and v_ok
            summary_v[vname] = {
                "raw_archive_stats": m_stats,
                "feature_and_scaler_matrix": feat_rep,
                "max_raw_tier3_5min_feature_diff": float(max_feat),
                "max_rolling_and_fold_scaler_diff": float(max_scaler),
                "max_pre2020_val_score_diff": float(max_val_score),
                "max_pre2020_val_auc_diff": float(max_val_auc),
                "max_pre2020_val_lag0_final_diff": float(max_val_final),
                "max_neural_and_ridge_forecast_diff": float(max_fc),
                "max_portfolio_weight_diff": float(max_w),
                "max_share_unit_holding_diff": float(max_units),
                "max_held_dollar_diff": float(max_dollars),
                "max_step_local_net_wealth_diff": float(max_wealth),
                "models_tested": len(m_dict),
                "passed": v_ok,
                "per_model": m_dict,
            }

        cutoff_reports[cut_date] = {
            "cutoff_date": cut_date,
            "cutoff_index": int(i_cut),
            "sessions_through_cutoff": int(n_cut),
            "eval_years_checked": eval_years,
            "decision_window": [
                str(bf["cal"][bf["i17"] if cut_date == "2019-12-31" else bf["i20"]].date()),
                cut_date,
            ],
            "elapsed_seconds": round(time.perf_counter() - t_c, 2),
            "variants": summary_v,
        }
        print(
            f"[wave2] Cutoff {cut_date}: trunc_ok={summary_v['truncated']['passed']} "
            f"corr_ok={summary_v['corrupted']['passed']} ({cutoff_reports[cut_date]['elapsed_seconds']:.1f}s)",
            flush=True,
        )

    return {
        "passed": bool(all_passed),
        "shock_specification": {
            "price_shock": "Alternating 100x spikes and 0.01x (-99%) crashes on every post-cutoff session across daily p, 5-min BTC, 1h 6-coin, Yahoo OHLCV, and Coin Metrics archives",
            "volume_shock": "50x volume surges on every post-cutoff 5-min BTC, 1h 6-coin, and Yahoo OHLCV bar",
            "rate_and_macro_shock": "+5000 bps (+50.0 percentage points) added to all post-cutoff macro/rate columns (NaNs replaced with +50.0); drift alternating +5.0/-5.0; prior-round forecast arrays set to 50.0/100.0",
        },
        "sealed_loader_edge_case_note": (
            "xlm-1h.npz starts 2020-05-28 (0 rows <= 2019-12-31). Under physical truncation at "
            "2019-12-31, sealed data18.py:536 raises IndexError on an empty array via "
            "uniq = np.r_[True, ts[1:] != ts[:-1]]. Because data18.py is sealed in HASHES.txt, "
            "wave2_controls18.py places one zero-volume NaN-price sentinel at ts=0 (1970-01-01, "
            "strictly pre-cutoff and outside the 2011-2026 calendar) when truncating an archive "
            "with 0 pre-cutoff bars; all post-cutoff bars are physically deleted."
        ),
        "cutoffs": cutoff_reports,
    }


# ---------------------------------------------------------------------------
# 2. Paired Multi-Asset Horizon-Overlap Block-Bootstrap Sensitivity
# ---------------------------------------------------------------------------

_BOOT_CTX: dict[str, Any] = {}


def _init_boot_worker(data_root_str: str) -> None:
    global _BOOT_CTX
    b = load_round18_bundle(Path(data_root_str), cut=False)
    px, _ = get_asset_price_matrix(b, price_rep="close", crypto_leg="btc")
    S_raw, _ = build_tier_channels(b, tier="tier2", price_rep="close", crypto_leg="btc")
    S_norm = preprocess_channels(S_raw, mode="vol_norm")
    _BOOT_CTX = {"bundle": b, "px": px, "S_norm": S_norm}


def _boot_seed_worker(task: tuple[str, int, int, dict[str, Any], int]) -> tuple[str, int, np.ndarray]:
    arch, W, H, cfg, seed = task
    ctx = _BOOT_CTX
    win_rep = build_window_representations(ctx["S_norm"], W)
    tgt = build_horizon_targets(ctx["px"], H)
    wf = walkforward_predict(arch, ctx["bundle"]["cal"], win_rep, tgt, eval_years=HOLDOUT_PRED_YEARS, seed=seed, config=cfg)
    return arch, seed, wf["P_pred"]


def paired_circular_block_bootstrap(
    g_a: np.ndarray,
    g_b: np.ndarray,
    block_len: int,
    B: int = BOOT_RESAMPLES,
    seed: int = WAVE2_SEED,
    chunk_size: int = 2000,
) -> dict[str, float]:
    """Paired circular moving time-block bootstrap on daily log-wealth increment difference."""
    diff = np.asarray(g_a, dtype=np.float64) - np.asarray(g_b, dtype=np.float64)
    T = len(diff)
    L = int(block_len)
    n_blocks = int(math.ceil(T / L))
    obs = float(252.0 * np.mean(diff))

    # Circularly extend diff by L-1 so every starting index s in 0..T-1 is contiguous
    ext = np.concatenate([diff, diff[: max(0, L - 1)]])
    cs = np.r_[0.0, np.cumsum(ext)]
    rng = np.random.default_rng(seed)

    # Full block sums: block_sum[s] = sum(ext[s : s + L])
    block_sum = cs[L : L + T] - cs[:T]
    rem = T - (n_blocks - 1) * L
    rem_sum = cs[rem : rem + T] - cs[:T]

    boot = np.empty(B, dtype=np.float64)
    pos = 0
    while pos < B:
        m = min(chunk_size, B - pos)
        starts = rng.integers(0, T, size=(m, n_blocks))
        if rem == L:
            tot = block_sum[starts].sum(axis=1)
        else:
            tot = block_sum[starts[:, :-1]].sum(axis=1) + rem_sum[starts[:, -1]]
        boot[pos : pos + m] = 252.0 * (tot / float(T))
        pos += m

    boot_mean = float(np.mean(boot))
    boot_std = float(np.std(boot, ddof=1))
    ci_lo, ci_hi = np.quantile(boot, [0.025, 0.975])
    centered = boot - boot_mean
    p_centered = float((1 + np.sum(np.abs(centered) >= abs(obs) - 1e-15)) / (1 + B))
    p_one_sided_pos = float((1 + np.sum(boot <= 0.0)) / (1 + B))
    p_one_sided_neg = float((1 + np.sum(boot >= 0.0)) / (1 + B))
    p_percentile_2s = float(min(1.0, 2.0 * min(p_one_sided_pos, p_one_sided_neg)))
    return {
        "block_length": L,
        "n_blocks_per_resample": n_blocks,
        "resamples": int(B),
        "point_diff_ann_log_growth": obs,
        "boot_mean_ann_log_growth": boot_mean,
        "boot_se_ann_log_growth": boot_std,
        "ci95_low": float(ci_lo),
        "ci95_high": float(ci_hi),
        "p_two_sided_centered_null": p_centered,
        "p_two_sided_percentile": p_percentile_2s,
    }


def paired_nonoverlapping_block_bootstrap(
    g_a: np.ndarray,
    g_b: np.ndarray,
    block_len: int = 252,
    B: int = BOOT_RESAMPLES,
    seed: int = WAVE2_SEED + 999,
) -> dict[str, float]:
    """Non-overlapping contiguous block bootstrap diagnostic at L=252."""
    diff = np.asarray(g_a, dtype=np.float64) - np.asarray(g_b, dtype=np.float64)
    T = len(diff)
    L = int(block_len)
    k_full = T // L
    # Partition into k_full non-overlapping blocks of length L (plus trailing remainder block if any)
    blocks = [diff[i * L : (i + 1) * L] for i in range(k_full)]
    if T > k_full * L:
        blocks.append(diff[k_full * L :])
    b_sums = np.array([float(np.sum(bl)) for bl in blocks], dtype=np.float64)
    b_lens = np.array([float(len(bl)) for bl in blocks], dtype=np.float64)
    obs = float(252.0 * np.mean(diff))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(blocks), size=(B, len(blocks)))
    boot = 252.0 * (b_sums[idx].sum(axis=1) / b_lens[idx].sum(axis=1))
    ci_lo, ci_hi = np.quantile(boot, [0.025, 0.975])
    p_centered = float((1 + np.sum(np.abs(boot - float(np.mean(boot))) >= abs(obs) - 1e-15)) / (1 + B))
    return {
        "block_length": L,
        "n_nonoverlapping_blocks": len(blocks),
        "resamples": int(B),
        "point_diff_ann_log_growth": obs,
        "ci95_low": float(ci_lo),
        "ci95_high": float(ci_hi),
        "p_two_sided_centered_null": p_centered,
    }


def _daily_log_increments_lags(
    W_lags: list[np.ndarray],
    rm_lags: list[np.ndarray],
    R_hold: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, list[float]]:
    lag_incs = []
    lag_finals = []
    for Wl, rml in zip(W_lags, rm_lags):
        led = wealth_ledger(Wl, R_hold, cost=COST, capital=START_CAPITAL, rebal_mask=rml)
        wc = led["wealth"]
        lag_incs.append(np.diff(np.log(np.maximum(wc, 1e-12))))
        lag_finals.append(float(wc[-1]))
    g_lag0 = lag_incs[0]
    g_0_5d = np.mean(np.stack(lag_incs, axis=0), axis=0)
    return g_lag0, g_0_5d, lag_finals


def run_block_bootstrap_sensitivity(
    data_root: Path,
    locked_primary: dict[str, Any],
    test18_data: dict[str, Any],
    workers: int,
) -> dict[str, Any]:
    """Run paired circular MBB sensitivity across L in {21, 63, 126, 252} for Round 18 winner."""
    t0 = time.perf_counter()
    p_arch = str(locked_primary["arch"])
    W_star = int(locked_primary["W"])
    H_star = int(locked_primary["H"])
    p_cfg = dict(locked_primary["config"])
    rule_p = str(p_cfg.get("rebalance_rule", "conviction_hysteresis"))
    direct_p = p_arch in DIRECT_POLICY_ARCHS

    b = load_round18_bundle(data_root, cut=False)
    i0, i1 = b["i20"], b["i_end"]
    R_hold = b["R_close"][i0:i1]

    jobs = [(p_arch, W_star, H_star, p_cfg, s) for s in SEEDS] + [
        ("RIDGE_RELATIVE", W_star, H_star, p_cfg, 0)
    ]
    nn_preds: list[np.ndarray] = []
    ridge_pred: np.ndarray | None = None
    with ProcessPoolExecutor(
        max_workers=min(workers, len(jobs)),
        initializer=_init_boot_worker,
        initargs=(str(data_root),),
    ) as ex:
        for arch_k, _s, pred in ex.map(_boot_seed_worker, jobs):
            if arch_k == p_arch:
                nn_preds.append(pred)
            else:
                ridge_pred = pred
    assert ridge_pred is not None and len(nn_preds) == len(SEEDS)
    P_ens = np.nanmean(np.stack(nn_preds, axis=0), axis=0)

    def _lags_from_prob(P: np.ndarray, direct: bool) -> tuple[list[np.ndarray], list[np.ndarray]]:
        wls, rmls = [], []
        for d in range(6):
            wl, rml = translate_signals_to_weights(P, i0, i1, H=H_star, lag=1 + d, rule=rule_p, direct_policy=direct)
            wls.append(wl)
            rmls.append(rml)
        return wls, rmls

    def _lags_from_bench(name: str) -> tuple[list[np.ndarray], list[np.ndarray]]:
        wls, rmls = [], []
        for d in range(6):
            wl, rml = build_benchmark_allocation(name, b, i0, i1, lag=1 + d)
            wls.append(wl)
            rmls.append(rml)
        return wls, rmls

    series_map: dict[str, tuple[np.ndarray, np.ndarray, list[float]]] = {
        p_arch: _daily_log_increments_lags(*_lags_from_prob(P_ens, direct_p), R_hold),
        "RIDGE_RELATIVE_MATCHED_WH": _daily_log_increments_lags(*_lags_from_prob(ridge_pred, False), R_hold),
        "BUY_HOLD_BTC": _daily_log_increments_lags(*_lags_from_bench("BUY_HOLD_BTC"), R_hold),
        "EQUAL_WEIGHT": _daily_log_increments_lags(*_lags_from_bench("EQUAL_WEIGHT"), R_hold),
        "JOINT_OR_ALARM": _daily_log_increments_lags(*_lags_from_bench("JOINT_OR_ALARM"), R_hold),
    }

    # Verify exact parity with published test18.json
    parity_checks: dict[str, Any] = {}
    for name, (g0, g05, finals) in series_map.items():
        pub = test18_data["models_holdout"][name]["portfolio"]
        diff_lag0 = float(abs(finals[0] - pub["final"]))
        diff_m05 = float(abs(float(np.mean(finals)) - pub["mean_0_5d_final"]))
        assert diff_lag0 < 1e-4 and diff_m05 < 1e-4, (
            f"Replay mismatch for {name}: lag0_diff={diff_lag0}, m05_diff={diff_m05}"
        )
        parity_checks[name] = {
            "final_lag0_usd": float(finals[0]),
            "mean_0_5d_final_usd": float(np.mean(finals)),
            "ann_log_growth_lag0": float(252.0 * np.mean(g0)),
            "ann_log_growth_0_5d_mean": float(252.0 * np.mean(g05)),
            "diff_vs_test18_lag0_usd": diff_lag0,
            "diff_vs_test18_0_5d_usd": diff_m05,
        }

    nn_g0, nn_g05, _ = series_map[p_arch]
    comparators = ("RIDGE_RELATIVE_MATCHED_WH", "BUY_HOLD_BTC", "EQUAL_WEIGHT", "JOINT_OR_ALARM")
    results: dict[str, Any] = {}

    for c_idx, comp in enumerate(comparators):
        c_g0, c_g05, _ = series_map[comp]
        comp_out: dict[str, Any] = {"lag0": {}, "delay_mean_0_5d": {}}
        for s_idx, (s_key, ga, gb) in enumerate((("lag0", nn_g0, c_g0), ("delay_mean_0_5d", nn_g05, c_g05))):
            by_L: dict[str, Any] = {}
            for l_idx, L in enumerate(BLOCK_LENGTHS):
                seed_l = WAVE2_SEED + 1000 * c_idx + 100 * s_idx + L
                by_L[f"L{L}"] = paired_circular_block_bootstrap(ga, gb, block_len=L, B=BOOT_RESAMPLES, seed=seed_l)
            nonov = paired_nonoverlapping_block_bootstrap(
                ga, gb, block_len=252, B=BOOT_RESAMPLES, seed=WAVE2_SEED + 50_000 + 100 * c_idx + s_idx
            )
            comp_out[s_key] = {
                "circular_mbb": by_L,
                "nonoverlapping_L252_diagnostic": nonov,
            }
        results[comp] = comp_out

    return {
        "winner": f"{p_arch}(W={W_star},H={H_star})",
        "holdout_window": [str(b["cal"][i0].date()), str(b["cal"][i1].date())],
        "holdout_sessions": int(len(R_hold)),
        "bootstrap_method": "Paired circular moving time-block bootstrap on daily log-wealth increment differences (two-sided centered-null p-value; percentile 95% CI)",
        "resamples": BOOT_RESAMPLES,
        "block_lengths": list(BLOCK_LENGTHS),
        "deterministic_seed_base": WAVE2_SEED,
        "test18_replay_parity": parity_checks,
        "comparisons": results,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }


# ---------------------------------------------------------------------------
# 3. Empirical Audit of Round 17 data17.py:433-494 is_discrete_weights(W)
# ---------------------------------------------------------------------------

def _r17_neural_worker(
    task: tuple[str, str, str, int, dict[str, Any], str]
) -> tuple[str, int, np.ndarray, np.ndarray | None]:
    label, arch, fkey, seed, params, data_root_str = task
    if str(R17_DIR) not in sys.path:
        sys.path.insert(0, str(R17_DIR))
    from data17 import load_btc_bundle
    from policies17 import run_policy_walkforward

    b17 = load_btc_bundle(Path(data_root_str), cut=False)
    res = run_policy_walkforward(
        arch,
        b17,
        seed=seed,
        years=list(range(2015, 2027)),
        feature_key=fkey,
        params=params,
        return_last_model=False,
    )
    return label, seed, res["W_dec"], res.get("Q_dec")


def _audit_single_r17_strategy(
    name: str,
    group: str,
    W: np.ndarray,
    R: np.ndarray,
    pub_final: float,
    pub_trades: int,
    wealth_weights_fn: Any,
    is_discrete_fn: Any,
    cost17: np.ndarray,
) -> dict[str, Any]:
    disc = bool(is_discrete_fn(W))
    w17, turn17, tr17 = wealth_weights_fn(W, R, cost=cost17)
    rm_match = np.ones(len(W), dtype=bool)
    rm_match[1:] = np.abs(W[1:] - W[:-1]).sum(axis=1) > 1e-9
    w18_match = wealth_ledger(W, R, cost=COST, capital=START_CAPITAL, rebal_mask=rm_match)["wealth"]
    w18_daily = wealth_ledger(W, R, cost=COST, capital=START_CAPITAL, rebal_mask=None)["wealth"]

    replay_err = float(abs(w17[-1] - pub_final))
    diff_usd = float(w17[-1] - w18_match[-1])
    diff_bps = float(10_000.0 * diff_usd / max(w17[-1], 1e-9))
    max_path_usd = float(np.max(np.abs(w17 - w18_match)))
    max_path_bps = float(np.max(10_000.0 * np.abs(w17 - w18_match) / np.maximum(w17, 1e-9)))
    diff_daily_usd = float(w17[-1] - w18_daily[-1])

    return {
        "strategy": name,
        "group": group,
        "is_discrete_weights": disc,
        "r17_branch_taken": "wealth_discrete_multiplicative" if disc else "continuous_step_local",
        "published_trades": int(pub_trades),
        "replayed_trades": int(tr17),
        "published_final_usd": float(pub_final),
        "r17_replayed_final_usd": float(w17[-1]),
        "replay_match_abs_err_usd": replay_err,
        "r18_matched_mask_final_usd": float(w18_match[-1]),
        "diff_r17_minus_r18_matched_usd": diff_usd,
        "diff_r17_minus_r18_matched_bps": diff_bps,
        "max_path_abs_diff_usd": max_path_usd,
        "max_path_abs_diff_bps": max_path_bps,
        "r18_daily_rebal_final_usd": float(w18_daily[-1]),
        "diff_r17_minus_r18_daily_rebal_usd": diff_daily_usd,
        "ann_turnover_r17": float(turn17),
    }


def run_round17_ledger_audit(data_root: Path, workers: int) -> dict[str, Any]:
    """Audit Round 17 data17.py:433-494 is_discrete_weights() branching across all 22 published strategies."""
    t0 = time.perf_counter()
    if str(R17_DIR) not in sys.path:
        sys.path.insert(0, str(R17_DIR))
    from data17 import COST as COST17, is_discrete_weights, load_btc_bundle, wealth_weights
    from policies17 import extract_lagged_weights, rollout_q_policy
    from rules17 import (
        bench_adaptive_vol_target,
        bench_always_btc,
        bench_const_rebal_50_50,
        bench_joint_or_alarm,
        bench_leading_rhythm_bubble,
        bench_learned_rhythm,
        bench_ma_200,
        bench_market_stress,
        bench_stop_loss_15x,
        rule_drawdown_cooling_hybrid,
        rule_fractional_kelly_conviction,
        rule_hysteresis_deadband_joint,
        rule_regime_filtered_trend_stress,
    )

    # 1. Synthetic 3-step causality violation check
    R_zero = np.zeros((3, 3), dtype=np.float64)
    W_a = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float64)
    W_b = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.5, 0.5, 0.0]], dtype=np.float64)
    wa17, _, _ = wealth_weights(W_a, R_zero, cost=COST17, capital=START_CAPITAL)
    wb17, _, _ = wealth_weights(W_b, R_zero, cost=COST17, capital=START_CAPITAL)
    wa18 = wealth_ledger(W_a, R_zero, cost=COST, capital=START_CAPITAL)["wealth"]
    wb18 = wealth_ledger(W_b, R_zero, cost=COST, capital=START_CAPITAL)["wealth"]
    syn_diff_17 = float(wa17[2] - wb17[2])
    syn_diff_18 = float(abs(wa18[2] - wb18[2]))
    assert abs(syn_diff_17 - 0.0998) < 1e-6 and syn_diff_18 == 0.0

    synthetic = {
        "paths": {
            "path_a": "BTC -> MSCI -> MSCI",
            "path_b": "BTC -> MSCI -> [0.5, 0.5, 0.0]",
        },
        "r17_function_audited": "research/round-17-policy/data17.py:433-494 (is_discrete_weights / wealth_discrete / wealth_weights)",
        "path_a_is_discrete": bool(is_discrete_weights(W_a)),
        "path_b_is_discrete": bool(is_discrete_weights(W_b)),
        "r17_path_a_step2_usd": float(wa17[2]),
        "r17_path_b_step2_usd": float(wb17[2]),
        "r17_step2_diff_usd_a_minus_b": syn_diff_17,
        "r17_step2_diff_bps_of_start_capital": float(10_000.0 * syn_diff_17 / START_CAPITAL),
        "r18_path_a_step2_usd": float(wa18[2]),
        "r18_path_b_step2_usd": float(wb18[2]),
        "r18_step2_abs_diff_usd": syn_diff_18,
        "algebraic_explanation": (
            "wealth_discrete multiplies (1 - c_prev)(1 - c_cur) = 1 - c_prev - c_cur + c_prev*c_cur "
            "(giving $99,550.5998 for BTC->MSCI on Path A), whereas wealth_weights continuous branch "
            "and Round 18 wealth_ledger use 1 - (c_prev + c_cur) (giving $99,550.5000 on both paths); "
            "difference is c_0 * c_1 * $99,800 = $0.0998 (0.00998 bps of $100,000 start capital)."
        ),
    }

    # 2. Replay all 22 published Round 17 strategies from test17.json
    test17 = json.loads((R17_DIR / "test17.json").read_text(encoding="utf-8"))
    locked17 = test17["locked_params"]
    b17 = load_btc_bundle(data_root, cut=False)
    i0, i1 = b17["i20"], b17["i_end"]
    R17 = b17["R_all"][i0:i1]

    det_specs: list[tuple[str, str, np.ndarray]] = [
        ("Always Bitcoin", "bench", bench_always_btc(b17, i0, i1, lag=1)),
        ("Constant Rebalanced 50/50", "bench", bench_const_rebal_50_50(b17, i0, i1, lag=1)),
        ("200-Day Moving Average", "bench", bench_ma_200(b17, i0, i1, lag=1)),
        ("Stop-Loss 1.5x Swing", "bench", bench_stop_loss_15x(b17, i0, i1, lag=1)),
        ("Adaptive Volatility Targeting", "bench", bench_adaptive_vol_target(b17, i0, i1, lag=1)),
        ("Learned Rhythm", "bench", bench_learned_rhythm(b17, i0, i1, lag=1)),
        ("Market Stress & Credit", "bench", bench_market_stress(b17, i0, i1, lag=1)),
        ("Leading Rhythm+Bubble", "bench", bench_leading_rhythm_bubble(b17, i0, i1, lag=1, seed="all")),
        ("Joint OR-Alarm Model", "bench", bench_joint_or_alarm(b17, i0, i1, lag=1, seed="all")),
        (
            "HYSTERESIS_DEADBAND_JOINT",
            "rule",
            rule_hysteresis_deadband_joint(b17, i0, i1, lag=1, seed="all", **locked17["HYSTERESIS_DEADBAND_JOINT"]),
        ),
        (
            "FRACTIONAL_KELLY_CONVICTION",
            "rule",
            rule_fractional_kelly_conviction(
                b17, i0, i1, lag=1, seed="all", rhythm_free=False, **locked17["FRACTIONAL_KELLY_CONVICTION"]
            ),
        ),
        (
            "DRAWDOWN_COOLING_HYBRID",
            "rule",
            rule_drawdown_cooling_hybrid(
                b17, i0, i1, lag=1, seed="all", rhythm_free=False, **locked17["DRAWDOWN_COOLING_HYBRID"]
            ),
        ),
        (
            "REGIME_FILTERED_TREND_STRESS",
            "rule",
            rule_regime_filtered_trend_stress(
                b17, i0, i1, lag=1, use_macro_stress=True, **locked17["REGIME_FILTERED_TREND_STRESS"]
            ),
        ),
        (
            "FRACTIONAL_KELLY_RF",
            "rule_rf",
            rule_fractional_kelly_conviction(
                b17, i0, i1, lag=1, rhythm_free=True, **locked17["FRACTIONAL_KELLY_RF"]
            ),
        ),
        (
            "DRAWDOWN_COOLING_RF",
            "rule_rf",
            rule_drawdown_cooling_hybrid(
                b17, i0, i1, lag=1, rhythm_free=True, **locked17["DRAWDOWN_COOLING_RF"]
            ),
        ),
    ]

    neural_specs: list[tuple[str, str, str, dict[str, Any]]] = [
        ("DIFF_WEALTH_POLICY", "DIFF_WEALTH_POLICY", "X_btc", locked17["DIFF_WEALTH_POLICY"]),
        ("STATEFUL_HYSTERESIS_NET", "STATEFUL_HYSTERESIS_NET", "X_btc", locked17["STATEFUL_HYSTERESIS_NET"]),
        ("TDNN_DIRECT_POLICY", "TDNN_DIRECT_POLICY", "X_seq", locked17["TDNN_DIRECT_POLICY"]),
        ("COST_AWARE_Q_POLICY", "COST_AWARE_Q_POLICY", "X_btc", locked17["COST_AWARE_Q_POLICY"]),
        ("NEAT_TINY_POLICY", "NEAT_TINY_POLICY", "X_btc", locked17["NEAT_TINY_POLICY"]),
        ("DIFF_WEALTH_POLICY_SIGNALS", "DIFF_WEALTH_POLICY", "X_sig", locked17["DIFF_WEALTH_POLICY"]),
        ("STATEFUL_HYSTERESIS_SIGNALS", "STATEFUL_HYSTERESIS_NET", "X_sig", locked17["STATEFUL_HYSTERESIS_NET"]),
    ]
    n_tasks = [
        (label, arch, fkey, s, params, str(data_root))
        for label, arch, fkey, params in neural_specs
        for s in SEEDS
    ]
    raw_neural: dict[str, dict[int, tuple[np.ndarray, np.ndarray | None]]] = {
        label: {} for label, _, _, _ in neural_specs
    }
    print(f"[wave2] Replaying {len(n_tasks)} Round 17 neural policy jobs (7 models x 9 seeds)...", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for label, s, w_dec, q_dec in ex.map(_r17_neural_worker, n_tasks):
            raw_neural[label][s] = (w_dec, q_dec)

    all_rows: list[dict[str, Any]] = []
    for name, grp, W in det_specs:
        pub = test17["strategies"][name]
        all_rows.append(
            _audit_single_r17_strategy(
                name, grp, W, R17, pub["final"], pub["trades"], wealth_weights, is_discrete_weights, COST17
            )
        )

    for label, arch, _fkey, params in neural_specs:
        if arch == "COST_AWARE_Q_POLICY":
            q_ens = np.mean([raw_neural[label][s][1][i0 - 1 : i1 - 1] for s in SEEDS], axis=0)
            W_ens = rollout_q_policy(q_ens, kappa=params.get("kappa", 0.50))
        else:
            W_ens = np.mean(
                [extract_lagged_weights(raw_neural[label][s][0], i0, i1, lag=1) for s in SEEDS], axis=0
            )
        pub = test17["strategies"][label]
        all_rows.append(
            _audit_single_r17_strategy(
                label, "neural", W_ens, R17, pub["final"], pub["trades"], wealth_weights, is_discrete_weights, COST17
            )
        )

    disc_rows = [r for r in all_rows if r["is_discrete_weights"]]
    frac_rows = [r for r in all_rows if not r["is_discrete_weights"]]
    max_replay_err = max(r["replay_match_abs_err_usd"] for r in all_rows)
    max_diff_usd_all = max(abs(r["diff_r17_minus_r18_matched_usd"]) for r in all_rows)
    max_diff_bps_all = max(abs(r["diff_r17_minus_r18_matched_bps"]) for r in all_rows)
    max_disc_row = max(disc_rows, key=lambda r: abs(r["diff_r17_minus_r18_matched_usd"]))
    max_disc_bps_row = max(disc_rows, key=lambda r: abs(r["diff_r17_minus_r18_matched_bps"]))
    max_frac_usd = max((abs(r["diff_r17_minus_r18_matched_usd"]) for r in frac_rows), default=0.0)
    max_frac_bps = max((abs(r["diff_r17_minus_r18_matched_bps"]) for r in frac_rows), default=0.0)

    # Catalog published Round 17 artifacts present (explicitly noting ablation17.json absence)
    r17_artifacts = sorted(p.name for p in R17_DIR.glob("*.json"))
    return {
        "synthetic_3step_causality_test": synthetic,
        "published_round17_json_files": r17_artifacts,
        "ablation17_json_present": (R17_DIR / "ablation17.json").exists(),
        "total_strategies_replayed": len(all_rows),
        "discrete_count": len(disc_rows),
        "fractional_count": len(frac_rows),
        "max_replay_match_err_vs_test17_usd": float(max_replay_err),
        "summary_matched_rebal_schedule": {
            "max_abs_diff_usd_all_22": float(max_diff_usd_all),
            "max_abs_diff_bps_all_22": float(max_diff_bps_all),
            "max_abs_diff_discrete_usd": float(abs(max_disc_row["diff_r17_minus_r18_matched_usd"])),
            "max_abs_diff_discrete_usd_strategy": max_disc_row["strategy"],
            "max_abs_diff_discrete_bps": float(abs(max_disc_bps_row["diff_r17_minus_r18_matched_bps"])),
            "max_abs_diff_discrete_bps_strategy": max_disc_bps_row["strategy"],
            "max_abs_diff_fractional_usd": float(max_frac_usd),
            "max_abs_diff_fractional_bps": float(max_frac_bps),
        },
        "note_on_rebalance_schedule": (
            "Matched-schedule comparison passes rebal_mask[t] = (|W[t] - W[t-1]|_1 > 1e-9) to Round 18 "
            "wealth_ledger() to isolate the fee formula from rebalancing frequency. For fractional strategies "
            "that emit constant target weights on hold days (e.g. Constant Rebalanced 50/50, Adaptive Volatility "
            "Targeting, Fractional Kelly, Drawdown Cooling), omitting rebal_mask changes the strategy into daily "
            "rebalance-to-target and is reported separately as diff_r17_minus_r18_daily_rebal_usd. "
            "The 5 PyTorch float32-softmax fractional ensembles show 0.003-0.154 bps (max $29.33) residual diffs "
            "even under matched rebal_mask because data17.py:wealth_weights does not call project_simplex(W) on "
            "rows summing to 1 +/- 1.12e-7, leaking ~1e-7 of equity into uninvested cash on each rebalance step."
        ),
        "per_strategy": all_rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 18 Wave-2 additive methodological and Round 17 audit controls.")
    parser.add_argument("--data-root", default=None, help="Path to cached research data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=min(10, os.cpu_count() or 4), help="Worker processes.")
    parser.add_argument(
        "--stage",
        choices=("all", "invariance", "bootstrap", "r17audit"),
        default="all",
        help="Run all stages or a single stage (merging into wave2_controls18.json).",
    )
    parser.add_argument("--check", action="store_true", help="Zero-data clean startup self-check.")
    args = parser.parse_args()

    if args.check:
        R_z = np.zeros((3, 3), dtype=np.float64)
        W_a = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float64)
        W_b = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.5, 0.5, 0.0]], dtype=np.float64)
        la = wealth_ledger(W_a, R_z, cost=COST, capital=START_CAPITAL)["wealth"]
        lb = wealth_ledger(W_b, R_z, cost=COST, capital=START_CAPITAL)["wealth"]
        assert float(abs(la[2] - lb[2])) == 0.0
        boot_chk = paired_circular_block_bootstrap(
            np.array([0.001, 0.002, -0.001, 0.0005] * 25),
            np.zeros(100),
            block_len=10,
            B=200,
            seed=42,
        )
        assert boot_chk["resamples"] == 200
        print(
            json.dumps(
                {
                    "status": "ok",
                    "mode": "zero-data-check",
                    "script": "wave2_controls18.py",
                    "r18_step2_diff": float(abs(la[2] - lb[2])),
                    "bootstrap_smoke_point_diff": round(boot_chk["point_diff_ann_log_growth"], 6),
                }
            )
        )
        return

    t0 = time.perf_counter()
    root = resolve_data_root(args.data_root)
    val18 = json.loads((HERE / "val18.json").read_text(encoding="utf-8"))
    test18 = json.loads((HERE / "test18.json").read_text(encoding="utf-8"))
    locked_primary = val18["locked_primary"]

    out_path = HERE / "wave2_controls18.json"
    if args.stage != "all" and out_path.exists():
        payload = json.loads(out_path.read_text(encoding="utf-8"))
    else:
        payload = {
            "metadata": {
                "round": 18,
                "stage": "wave2_additive_controls",
                "locked_primary": f"{locked_primary['arch']}(W={locked_primary['W']},H={locked_primary['H']})",
                "sealed_hashes_untouched": True,
                "cutoffs": list(CUTOFF_DATES),
                "bootstrap_resamples": BOOT_RESAMPLES,
                "bootstrap_block_lengths": list(BLOCK_LENGTHS),
            }
        }

    if args.stage in ("all", "invariance"):
        payload["control_w2_1_multi_cutoff_truncation_and_corruption"] = run_multi_cutoff_invariance(
            root, locked_primary, workers=args.workers
        )
    if args.stage in ("all", "bootstrap"):
        payload["control_w2_2_horizon_overlap_block_bootstrap"] = run_block_bootstrap_sensitivity(
            root, locked_primary, test18, workers=args.workers
        )
    if args.stage in ("all", "r17audit"):
        payload["control_w2_3_round17_is_discrete_weights_audit"] = run_round17_ledger_audit(
            root, workers=args.workers
        )

    all_ok = True
    if "control_w2_1_multi_cutoff_truncation_and_corruption" in payload:
        all_ok = all_ok and bool(payload["control_w2_1_multi_cutoff_truncation_and_corruption"]["passed"])
    payload["all_wave2_controls_passed"] = bool(all_ok)
    payload["metadata"]["last_run_stage"] = args.stage
    payload["metadata"]["last_run_elapsed_seconds"] = round(time.perf_counter() - t0, 2)

    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": "ok",
                "stage": args.stage,
                "output": out_path.name,
                "all_wave2_controls_passed": payload["all_wave2_controls_passed"],
                "elapsed_seconds": payload["metadata"]["last_run_elapsed_seconds"],
            }
        )
    )


if __name__ == "__main__":
    main()
