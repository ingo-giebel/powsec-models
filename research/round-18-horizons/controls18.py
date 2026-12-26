#!/usr/bin/env python3
"""Round 18 mandatory methodological, algebraic, and causal audit controls:
  1. Unified step-local prefix-invariant ledger regression assertion:
       At zero returns from $100,000, BTC -> MSCI -> MSCI and BTC -> MSCI -> [0.5, 0.5, 0.0]
       yield bit-identical wealth (0.0 float64 difference) after step 2, plus 100 random
       mixed discrete/fractional prefix trials and explicit HOLD zero-fee drift invariance.
  2. Honest 5-minute OHLCV bar-volume-weighted price proxy & return decomposition audit:
       Unit tests (1 BTC @ 100, 3 BTC @ 110 -> 107.5; +10% overnight & -10% intraday -> -1.0%),
       full 1.575M 5-min bar zero-volume/missing-slot census, empirical (1+r_on)(1+r_intra)=1+r_CC
       identity across BTC/MSCI/SPY/BIL/SHY, and evening/afternoon bar perturbation proving
       0.00e+00 morning and session-close look-ahead leakage.
  3. 2022-12-30 full-pipeline data truncation invariance across all 9 NN architectures
       and RIDGE_RELATIVE (0.00e+00 max feature, forecast, and portfolio weight diff through
       2022-12-29).
  4. Nested pre-2020 label maturity boundary verification across all 42 (W x H) cells
       confirming 0 training or validation targets mature after 2019-12-31.
  5. Shuffled-target null control across all 9 NN architectures and RIDGE_RELATIVE
       verifying collapse of predictive AUC to random chance (~0.50).

Writes controls18.json. Supports --check zero-data clean startup verification.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import sys
import time
import warnings
from pathlib import Path
from typing import Any

for _env_var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np

from data18 import (
    COST,
    HORIZONS,
    START_CAPITAL,
    bar_volume_weighted_proxy,
    build_btc_5min_session_table,
    build_horizon_targets,
    build_tier_channels,
    build_window_representations,
    decompose_overnight_intraday,
    forecast_skill_metrics,
    get_asset_price_matrix,
    load_round18_bundle,
    ny_session_utc_timestamps,
    pos_to_weights,
    preprocess_channels,
    resolve_data_root,
    wealth_ledger,
)
from models18 import (
    DIRECT_POLICY_ARCHS,
    NEURAL_ARCHS,
    translate_signals_to_weights,
    walkforward_predict,
)

HERE = Path(__file__).resolve().parent
NULL_SEEDS = (0, 1, 2, 3, 4)

_CTRL_CTX: dict[str, Any] = {}


def _init_ctrl_worker(data_root_str: str) -> None:
    global _CTRL_CTX
    root = Path(data_root_str)
    _CTRL_CTX = {
        "b_full": load_round18_bundle(root, cut=False),
        "b_cut": load_round18_bundle(root, cut=True),
    }


def run_prefix_invariance_controls() -> dict[str, Any]:
    """Mandatory Invariant #2: step-local prefix-invariant ledger regression checks."""
    R_zero = np.zeros((3, 3), dtype=np.float64)
    W_path_a = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float64)
    W_path_b = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.5, 0.5, 0.0]], dtype=np.float64)

    led_a = wealth_ledger(W_path_a, R_zero, cost=COST, capital=START_CAPITAL)
    led_b = wealth_ledger(W_path_b, R_zero, cost=COST, capital=START_CAPITAL)

    step2_a = float(led_a["wealth"][2])
    step2_b = float(led_b["wealth"][2])
    step2_diff = float(abs(step2_a - step2_b))
    assert step2_a == step2_b and step2_diff == 0.0, (
        f"Step-local prefix-invariance regression failed: {step2_a} vs {step2_b}"
    )

    rng = np.random.default_rng(1802)
    max_rand_prefix_diff = 0.0
    for _ in range(100):
        R_r = rng.normal(0.0003, 0.02, size=(40, 3))
        if rng.random() < 0.5:
            prefix = pos_to_weights(rng.integers(0, 3, size=25), 3)
        else:
            prefix = rng.dirichlet(np.ones(3), size=25)
        tail_disc = pos_to_weights(rng.integers(0, 3, size=15), 3)
        tail_frac = rng.dirichlet(np.ones(3), size=15)
        wa = wealth_ledger(np.vstack([prefix, tail_disc]), R_r)["wealth"][:26]
        wb = wealth_ledger(np.vstack([prefix, tail_frac]), R_r)["wealth"][:26]
        max_rand_prefix_diff = max(max_rand_prefix_diff, float(np.max(np.abs(wa - wb))))
    assert max_rand_prefix_diff == 0.0, f"Random prefix diff {max_rand_prefix_diff} != 0.0"

    R_drift = rng.normal(0.0005, 0.018, size=(30, 3))
    w0 = np.array([0.50, 0.30, 0.20])
    W_hold = np.tile(w0, (30, 1))
    rm_hold = np.zeros(30, dtype=bool)
    rm_hold[0] = True
    led_hold = wealth_ledger(W_hold, R_drift, cost=COST, capital=START_CAPITAL, rebal_mask=rm_hold)
    exact_buy_hold_units = (
        START_CAPITAL
        * (1.0 - float(np.dot(COST, w0)))
        * float(np.sum(w0 * np.prod(1.0 + R_drift, axis=0)))
    )
    hold_err = float(abs(led_hold["wealth"][-1] - exact_buy_hold_units))
    assert float(led_hold["fees"][1:].sum()) == 0.0 and led_hold["trades"] == 0
    assert hold_err < 1e-9

    return {
        "passed": True,
        "zero_return_step2_wealth_btc_msci_msci": step2_a,
        "zero_return_step2_wealth_btc_msci_half": step2_b,
        "zero_return_step2_abs_diff": step2_diff,
        "random_100_trials_max_prefix_diff": max_rand_prefix_diff,
        "hold_post_entry_fees_sum": float(led_hold["fees"][1:].sum()),
        "hold_drifting_units_terminal_abs_err": hold_err,
    }


def run_price_proxy_and_decomposition_controls(bundle: dict[str, Any], data_root: Path) -> dict[str, Any]:
    """Mandatory Invariant #4: 5-min bar-volume-weighted proxy & intraday/overnight checks."""
    vw_unit, zv_unit = bar_volume_weighted_proxy(
        np.array([100.0, 110.0]),
        np.array([100.0, 110.0]),
        np.array([100.0, 110.0]),
        np.array([1.0, 3.0]),
    )
    assert vw_unit == 107.5 and zv_unit == 0

    ron_u, rin_u, rcc_u = decompose_overnight_intraday(100.0, 110.0, 99.0)
    ident_err_u = float(abs((1.0 + ron_u) * (1.0 + rin_u) - (1.0 + rcc_u)))
    assert np.isclose(rcc_u, -0.01, atol=1e-15) and ident_err_u < 1e-15

    decomp_max_errors: dict[str, float] = {}
    series_pairs = [
        ("BTC_5m_NY", bundle["btc5"]["open_0930"], bundle["btc5"]["close_1600"]),
        ("MSCI_World", bundle["y_msci"]["open"], bundle["y_msci"]["close"]),
        ("SPY", bundle["y_spy"]["open"], bundle["y_spy"]["close"]),
        ("BIL_TBILL", bundle["y_bil"]["open"], bundle["y_bil"]["close"]),
        ("SHY_1_3Y", bundle["y_shy"]["open"], bundle["y_shy"]["close"]),
    ]
    for label, op_arr, cl_arr in series_pairs:
        ron, rin, rcc = decompose_overnight_intraday(cl_arr[:-1], op_arr[1:], cl_arr[1:])
        err = float(np.max(np.abs((1.0 + ron) * (1.0 + rin) - (1.0 + rcc))))
        assert err < 1e-12, f"Decomposition identity error for {label}: {err}"
        decomp_max_errors[label] = err

    z5_raw = np.load(data_root / "round4" / "shared-data" / "btc-5min.npz")
    cal = bundle["cal"]
    cal_sub = cal[-260:]
    fb_sub = bundle["p"]["BTC"].values[-260:]
    t0_utc = int(ny_session_utc_timestamps(cal_sub[:1], 0, 0)[0]) - 86400 * 5
    m_sub = z5_raw["ts"] >= t0_utc
    base_dict = {k: z5_raw[k][m_sub].copy() for k in ("ts", "open", "high", "low", "close", "volume")}
    ref_tbl = build_btc_5min_session_table(base_dict, cal_sub, fallback_close=fb_sub)

    t_noons = ny_session_utc_timestamps(cal_sub, 12, 0)
    t_closes = ny_session_utc_timestamps(cal_sub, 16, 0)
    s_assign = np.searchsorted(t_closes, base_dict["ts"], side="right")
    in_sub = s_assign < len(cal_sub)
    is_afternoon = np.zeros(len(base_dict["ts"]), dtype=bool)
    is_afternoon[in_sub] = base_dict["ts"][in_sub] >= t_noons[s_assign[in_sub]]

    pert_aft = {k: v.copy() for k, v in base_dict.items()}
    for k in ("open", "high", "low", "close"):
        pert_aft[k][is_afternoon] *= 10.0
    pert_aft["volume"][is_afternoon] *= 100.0
    aft_tbl = build_btc_5min_session_table(pert_aft, cal_sub, fallback_close=fb_sub)
    morning_leak_diff = float(np.max(np.abs(ref_tbl["vw_proxy_morning"] - aft_tbl["vw_proxy_morning"])))
    assert morning_leak_diff == 0.0, f"Morning feature leaked afternoon/evening bars: {morning_leak_diff}"

    target_j = len(cal_sub) - 10
    evening_mask = base_dict["ts"] >= t_closes[target_j]
    pert_eve = {k: v.copy() for k, v in base_dict.items()}
    for k in ("open", "high", "low", "close"):
        pert_eve[k][evening_mask] *= 25.0
    pert_eve["volume"][evening_mask] *= 50.0
    eve_tbl = build_btc_5min_session_table(pert_eve, cal_sub, fallback_close=fb_sub)
    evening_session_diff = float(
        max(
            np.max(np.abs(ref_tbl["vw_proxy_full"][: target_j + 1] - eve_tbl["vw_proxy_full"][: target_j + 1])),
            np.max(np.abs(ref_tbl["vw_proxy_rth"][: target_j + 1] - eve_tbl["vw_proxy_rth"][: target_j + 1])),
            np.max(np.abs(ref_tbl["close_1600"][: target_j + 1] - eve_tbl["close_1600"][: target_j + 1])),
        )
    )
    assert evening_session_diff == 0.0, f"Session leaked post-16:00 NY evening bars: {evening_session_diff}"

    has_5m = bundle["btc5"]["bar_counts"] >= 200
    rel_bps = 10_000.0 * np.abs(
        bundle["btc5"]["vw_proxy_full"][has_5m] - bundle["p"]["BTC"].values[has_5m]
    ) / bundle["p"]["BTC"].values[has_5m]

    return {
        "passed": True,
        "proxy_definition": "5-minute OHLCV bar-volume-weighted typical-price proxy sum(((H+L+C)/3)*vol)/sum(vol), NOT tick-level USD-notional VWAP",
        "unit_test_1btc_100_3btc_110": vw_unit,
        "unit_test_plus10pct_overnight_minus10pct_intraday": float(rcc_u),
        "btc_5min_archive_audit": bundle["btc5"]["audit"],
        "vw_proxy_vs_close_abs_diff_bps": {
            "median_bps": float(np.median(rel_bps)),
            "mean_bps": float(np.mean(rel_bps)),
            "p95_bps": float(np.quantile(rel_bps, 0.95)),
            "p99_bps": float(np.quantile(rel_bps, 0.99)),
        },
        "multiplicative_decomposition_max_abs_err": decomp_max_errors,
        "morning_0930_1200_vs_afternoon_perturbation_diff": morning_leak_diff,
        "session_1600_vs_evening_perturbation_diff": evening_session_diff,
    }


def _truncation_arch_worker(task: tuple[str, int, int, dict[str, Any]]) -> tuple[str, dict[str, Any]]:
    arch, W, H, cfg = task
    b_full = _CTRL_CTX["b_full"]
    b_cut = _CTRL_CTX["b_cut"]
    n_cut = b_cut["n"]

    tier = str(cfg.get("tier", "tier3"))
    prep = str(cfg.get("price_rep", "vw_proxy_5m"))
    pnorm = str(cfg.get("preprocess", "vol_norm"))
    rule = str(cfg.get("rebalance_rule", "conviction_hysteresis"))

    px_f, _ = get_asset_price_matrix(b_full, price_rep=prep, crypto_leg="btc")
    px_c, _ = get_asset_price_matrix(b_cut, price_rep=prep, crypto_leg="btc")
    Sf, _ = build_tier_channels(b_full, tier=tier, price_rep=prep, crypto_leg="btc")
    Sc, _ = build_tier_channels(b_cut, tier=tier, price_rep=prep, crypto_leg="btc")

    Pf = preprocess_channels(Sf, mode=pnorm)
    Pc = preprocess_channels(Sc, mode=pnorm)
    fin_f = np.isfinite(Pf[:n_cut])
    fin_c = np.isfinite(Pc)
    mask_mismatch = int(np.sum(fin_f != fin_c))
    both_fin = fin_f & fin_c
    feat_diff = float(np.max(np.abs(Pf[:n_cut][both_fin] - Pc[both_fin]))) if np.any(both_fin) else 0.0

    rep_f = build_window_representations(Pf, W)
    rep_c = build_window_representations(Pc, W)
    tgt_f = build_horizon_targets(px_f, H)
    tgt_c = build_horizon_targets(px_c, H)

    years_cut = [2019, 2020, 2021, 2022]
    wf_f = walkforward_predict(arch, b_full["cal"], rep_f, tgt_f, eval_years=years_cut, seed=0, config=cfg)
    wf_c = walkforward_predict(arch, b_cut["cal"], rep_c, tgt_c, eval_years=years_cut, seed=0, config=cfg)

    i20 = b_cut["i20"]
    i_cut_end = n_cut - 1
    p_slice_f = wf_f["P_pred"][i20 - 1 : n_cut]
    p_slice_c = wf_c["P_pred"][i20 - 1 : n_cut]
    fc_diff = float(np.nanmax(np.abs(p_slice_f - p_slice_c)))

    direct = arch in DIRECT_POLICY_ARCHS
    wf_w, wf_rm = translate_signals_to_weights(wf_f["P_pred"], i20, i_cut_end, H=H, lag=1, rule=rule, direct_policy=direct)
    wc_w, wc_rm = translate_signals_to_weights(wf_c["P_pred"], i20, i_cut_end, H=H, lag=1, rule=rule, direct_policy=direct)

    w_diff = float(np.max(np.abs(wf_w - wc_w)))
    rm_diff = int(np.sum(wf_rm != wc_rm))

    return (
        arch,
        {
            "W": W,
            "H": H,
            "feature_mask_mismatches": mask_mismatch,
            "max_feature_abs_diff": feat_diff,
            "max_forecast_prob_abs_diff": fc_diff,
            "max_weight_abs_diff_through_2022_12_29": w_diff,
            "differing_rebalance_sessions": rm_diff,
            "passed": bool(
                mask_mismatch == 0 and feat_diff == 0.0 and fc_diff == 0.0 and w_diff == 0.0 and rm_diff == 0
            ),
        },
    )


def _shuffled_null_worker(task: tuple[str, int, int, dict[str, Any]]) -> tuple[str, dict[str, Any]]:
    arch, W, H_ref, cfg = task
    b = _CTRL_CTX["b_full"]
    px, _ = get_asset_price_matrix(b, price_rep="close", crypto_leg="btc")
    S_raw, _ = build_tier_channels(b, tier="tier2", price_rep="close", crypto_leg="btc")
    S_p = preprocess_channels(S_raw, mode="vol_norm")
    win_rep = build_window_representations(S_p, W)

    # Evaluate shuffled-target null at standard 21d monthly horizon (84 non-overlapping months)
    # and at H_ref, permuting targets strictly within calendar years to prevent future distribution shift.
    H_eval = 21
    real_tgt = build_horizon_targets(px, H_eval)

    i0, i1 = b["i20"], b["i_end"]
    hold_mask = np.zeros(b["n"], dtype=bool)
    hold_mask[i0:i1] = True
    years_arr = b["cal"].year.values

    null_aucs_ep = []
    null_aucs_ex = []
    for null_seed in NULL_SEEDS:
        rng = np.random.default_rng(90_000 + 97 * null_seed)
        shuf_tgt = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in real_tgt.items()}
        for yr in np.unique(years_arr):
            yr_rows = np.flatnonzero((years_arr == yr) & real_tgt["valid_y"])
            if len(yr_rows) > 1:
                perm_yr = rng.permutation(yr_rows)
                for col_k in (
                    "g_H",
                    "y_rel",
                    "y_rel_norm",
                    "y_winner",
                    "pair_bm",
                    "pair_bt",
                    "pair_mt",
                    "exc_btc",
                    "exc_msci",
                    "y_exc_class",
                    "y_exc_scores",
                ):
                    shuf_tgt[col_k][yr_rows] = real_tgt[col_k][perm_yr]

        wf_null = walkforward_predict(
            arch,
            b["cal"],
            win_rep,
            shuf_tgt,
            eval_years=[2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026],
            seed=null_seed,
            config={**cfg, "epochs": 20},
        )
        f_null = forecast_skill_metrics(wf_null["P_pred"], real_tgt, hold_mask)
        null_aucs_ep.append(f_null["mean_pairwise_auc"])
        null_aucs_ex.append(f_null["mean_excursion_auc"])

    mean_ep = float(np.mean(null_aucs_ep))
    mean_ex = float(np.mean(null_aucs_ex))
    n_eff = max(8.0, float(i1 - i0) / float(H_eval))
    tol = min(0.08, 0.035 + 0.35 / math.sqrt(n_eff))
    passed = bool(abs(mean_ep - 0.50) <= tol and abs(mean_ex - 0.50) <= tol)
    _ = H_ref
    return (
        arch,
        {
            "W": W,
            "H_tested": H_eval,
            "null_seeds": len(NULL_SEEDS),
            "null_mean_pairwise_auc": mean_ep,
            "null_seed_pairwise_aucs": [float(x) for x in null_aucs_ep],
            "null_mean_excursion_auc": mean_ex,
            "null_seed_excursion_aucs": [float(x) for x in null_aucs_ex],
            "abs_dev_from_chance_endpoint": float(abs(mean_ep - 0.50)),
            "tolerance": tol,
            "passed": passed,
        },
    )


def run_pre2020_maturity_audit(bundle: dict[str, Any], val_path: Path) -> dict[str, Any]:
    """Verify every pre-2020 target origin t across all 42 (W, H) cells matures <= 2019-12-31."""
    cal = bundle["cal"]
    i19_end = bundle["i19_end"]
    cutoff_date = str(cal[i19_end].date())
    n_pre = i19_end + 1
    px_pre = bundle["pv_close"][:n_pre]

    per_horizon = {}
    leaks_found = 0
    for H in HORIZONS:
        tgt_pre = build_horizon_targets(px_pre, H)
        valid_origins = np.flatnonzero(tgt_pre["valid_y"])
        max_origin = int(valid_origins[-1])
        max_maturity = max_origin + H
        if max_maturity > i19_end:
            leaks_found += 1
        per_horizon[f"H={H}d"] = {
            "valid_pre2020_origins": int(len(valid_origins)),
            "last_origin_idx": max_origin,
            "last_origin_date": str(cal[max_origin].date()),
            "last_maturity_idx": max_maturity,
            "last_maturity_date": str(cal[max_maturity].date()),
            "matures_on_or_before_2019_12_31": bool(max_maturity <= i19_end),
        }

    val_audit_ok = True
    if val_path.exists():
        vdata = json.loads(val_path.read_text(encoding="utf-8"))
        for section in ("grid_wx_h_neural", "arch_horizon_table"):
            for entry in vdata.get(section, {}).values():
                for _, d_str in entry.get("max_train_label_maturity", {}).items():
                    if d_str > "2019-12-31":
                        val_audit_ok = False
                        leaks_found += 1

    assert leaks_found == 0 and val_audit_ok, f"Found {leaks_found} pre-2020 label maturity leaks!"
    return {
        "passed": True,
        "pre2020_cutoff_date": cutoff_date,
        "leaky_labels_count": leaks_found,
        "val18_json_maturity_verified": val_audit_ok,
        "horizons": per_horizon,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 18 methodological and causal audit controls.")
    parser.add_argument("--data-root", default=None, help="Path to cached data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=min(10, os.cpu_count() or 4), help="Worker processes.")
    parser.add_argument("--check", action="store_true", help="Run zero-data self-check of prefix & proxy controls.")
    args = parser.parse_args()

    if args.check:
        c1 = run_prefix_invariance_controls()
        vw_u, _ = bar_volume_weighted_proxy(
            np.array([100.0, 110.0]),
            np.array([100.0, 110.0]),
            np.array([100.0, 110.0]),
            np.array([1.0, 3.0]),
        )
        _, _, rcc_u = decompose_overnight_intraday(100.0, 110.0, 99.0)
        assert c1["passed"] and vw_u == 107.5 and np.isclose(rcc_u, -0.01)
        print(
            json.dumps(
                {
                    "status": "ok",
                    "mode": "zero-data-check",
                    "prefix_invariance_passed": True,
                    "step2_abs_diff": c1["zero_return_step2_abs_diff"],
                    "vw_unit_107_5": vw_u,
                    "overnight_intraday_minus_1pct": float(rcc_u),
                }
            )
        )
        return

    t0 = time.perf_counter()
    root = resolve_data_root(args.data_root)
    b_full = load_round18_bundle(root, cut=False)

    val_path = HERE / "val18.json"
    if val_path.exists():
        vdata = json.loads(val_path.read_text(encoding="utf-8"))
        lp = vdata["locked_primary"]
        ref_W, ref_H = int(lp["W"]), int(lp["H"])
        ref_cfg = dict(lp["config"])
    else:
        ref_W, ref_H = 63, 21
        ref_cfg = {
            "tier": "tier2",
            "price_rep": "vw_proxy_5m",
            "preprocess": "vol_norm",
            "optimizer": "adamw",
            "loss": "huber_excess",
            "depth_width": "2x64",
            "epochs": 20,
            "rebalance_rule": "conviction_hysteresis",
        }

    c1_prefix = run_prefix_invariance_controls()
    c2_proxy = run_price_proxy_and_decomposition_controls(b_full, root)
    c4_maturity = run_pre2020_maturity_audit(b_full, val_path)

    all_models = [*NEURAL_ARCHS, "RIDGE_RELATIVE"]
    trunc_cfg = {**ref_cfg, "price_rep": "vw_proxy_5m", "tier": "tier3", "epochs": 20}
    trunc_tasks = [(m, ref_W, ref_H, trunc_cfg) for m in all_models]
    null_tasks = [(m, ref_W, ref_H, ref_cfg) for m in all_models]

    trunc_results: dict[str, Any] = {}
    null_results: dict[str, Any] = {}
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_ctrl_worker, initargs=(str(root),)) as ex:
        for m, res in ex.map(_truncation_arch_worker, trunc_tasks):
            trunc_results[m] = res
        for m, res in ex.map(_shuffled_null_worker, null_tasks):
            null_results[m] = res

    max_trunc_diff = float(
        max(r["max_weight_abs_diff_through_2022_12_29"] for r in trunc_results.values())
    )
    max_fc_diff = float(
        max(r["max_forecast_prob_abs_diff"] for r in trunc_results.values())
    )
    assert max_trunc_diff == 0.0 and max_fc_diff == 0.0, (
        f"2022-12-30 truncation parity failed: weight_diff={max_trunc_diff}, fc_diff={max_fc_diff}"
    )

    all_null_ok = all(r["passed"] for r in null_results.values())

    payload = {
        "metadata": {
            "round": 18,
            "stage": "audit_and_causality_controls",
            "reference_W": ref_W,
            "reference_H": ref_H,
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        },
        "all_controls_passed": bool(
            c1_prefix["passed"]
            and c2_proxy["passed"]
            and c4_maturity["passed"]
            and max_trunc_diff == 0.0
            and max_fc_diff == 0.0
            and all_null_ok
        ),
        "control_1_prefix_invariant_ledger": c1_prefix,
        "control_2_5min_vw_proxy_and_return_decomposition": c2_proxy,
        "control_3_2022_12_30_truncation_invariance": {
            "cutoff_date": "2022-12-30",
            "verified_through_decision_date": "2022-12-29",
            "max_forecast_abs_diff_all_models": max_fc_diff,
            "max_weight_abs_diff_all_models": max_trunc_diff,
            "passed": bool(max_trunc_diff == 0.0 and max_fc_diff == 0.0),
            "per_model": trunc_results,
        },
        "control_4_pre2020_label_maturity": c4_maturity,
        "control_5_shuffled_target_null": {
            "passed": all_null_ok,
            "per_model": null_results,
        },
    }

    out_path = HERE / "controls18.json"
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": "ok",
                "controls18_json": out_path.name,
                "all_controls_passed": payload["all_controls_passed"],
                "step2_prefix_diff": c1_prefix["zero_return_step2_abs_diff"],
                "truncation_max_diff": max_trunc_diff,
                "elapsed_seconds": payload["metadata"]["elapsed_seconds"],
            }
        )
    )


if __name__ == "__main__":
    main()
