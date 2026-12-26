#!/usr/bin/env python3
"""Round 19: Four systematic factorial ablations & matched mechanism-removal controls (ablation19.py).

Dimensions evaluated across all 7 primary self-organizing architectures (+ PLASTIC_REWIRING_TDNN)
using pre-2020 locked hyperparameters from val19.json and 9 deterministic seeds (0..8):
  - Dimension A: Matched 1-to-1 Mechanism-Removal Static Controls (mechanism_enabled True vs False)
  - Dimension B: Homeostatic Activation Normalization (homeostasis True vs False across 2020-2026
                 and across 2020 COVID, 2021-2022 tightening, and 2024-2026 ETF regimes)
  - Dimension C: Target (multi-asset cost-aware utility vs Round 15 binary crash hazard),
                 Horizon (5d, 21d, 63d), and 5-min BTC Bar-Volume-Weighted Price Proxy vs Daily Close
  - Dimension D: Test-Time Causal Post-Maturity Online Plasticity Rate (kappa in {0.0, 0.05, 0.15})
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import sys
import time
from typing import Any
import warnings

for _env_var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

from data19 import (
    COST,
    HERE,
    HOLDOUT_SEEDS,
    apply_execution_lags,
    core_metrics,
    load_multi_asset_bundle,
    normalize_simplex,
    pval_ge,
    resolve_data_root,
    shift_series_batch,
    verify_plan_seal,
)
from selforg19 import ALL_NEURAL_ARCHS, PRIMARY_ARCHS, run_walkforward_seed

HOLDOUT_YEARS = (2020, 2021, 2022, 2023, 2024, 2025, 2026)

STATIC_CONTROL_DESCRIPTIONS: dict[str, str] = {
    "KOHONEN_KSOM_REGIME": "Frozen initial random prototypes (eta=0, zero Kohonen neighborhood or conscience updates) + identical policy readout",
    "GROWING_NEURAL_GAS_POLICY": "Frozen static ring graph at matched node capacity (zero node insertion, zero edge aging/pruning) + identical graph readout",
    "FASTWEIGHT_OJA_HOMEOSTATIC": "Slow structural network with fast associative plasticity disabled (eta_fast=0, A_t=0) at identical hidden capacity",
    "SELFSURGERY_GROW_PRUNE": "Fixed 16-unit sparse hidden layer with neuron mitosis, utility pruning, and synaptic cutting disabled",
    "MORPHACT_BASIS_POLICY": "Fixed ReLU activation basis and frozen sparse input mask (zero 5-basis mixture learning, zero edge rewiring)",
    "MODULAR_SPLIT_ROUTER": "Fixed 3 specialist modules with frozen uniform 1/3 routing (zero competitive top-2 router, zero module mitosis/pruning)",
    "NEAT_RECURRENT_POLICY": "Fixed 0-hidden feedforward topology with 1-tick pass (add_node=0, cyclic connections disabled, weight evolution only)",
    "PLASTIC_REWIRING_TDNN": "Causal 63-day dilated Conv1d with frozen initial sparse mask (synaptic birth/death SET rewiring disabled)",
}

_SHARED_BUNDLE: dict[str, Any] | None = None


def _init_ablation_worker(bundle: dict[str, Any]) -> None:
    global _SHARED_BUNDLE
    _SHARED_BUNDLE = bundle


def _run_variant_task(
    task: tuple[str, str, dict[str, Any], int, str, int, bool, bool, str, float]
) -> tuple[str, str, int, np.ndarray, int]:
    variant_key, arch, params, seed, state_key, horizon, mech, homeo, target_mode, kappa = task
    assert _SHARED_BUNDLE is not None
    w_pred, tele, _ = run_walkforward_seed(
        arch=arch,
        bundle=_SHARED_BUNDLE,
        params=params,
        seed=seed,
        eval_years=HOLDOUT_YEARS,
        state_key=state_key,
        horizon=horizon,
        mechanism_enabled=mech,
        homeostasis=homeo,
        target_mode=target_mode,
        kappa_online=kappa,
    )
    act_params_2026 = int(tele[2026]["active_parameters"]) if 2026 in tele else 0
    return variant_key, arch, seed, w_pred, act_params_2026


def _summarize_variant(
    seed_weights: dict[int, np.ndarray],
    R_eval: np.ndarray,
    btc_hold_final: float,
    compute_shifts: bool = True,
) -> tuple[dict[str, Any], np.ndarray, list[float]]:
    w_ens = normalize_simplex(np.mean([seed_weights[s] for s in HOLDOUT_SEEDS], axis=0))
    lags = apply_execution_lags(w_ens, max_lag=5)
    m0 = core_metrics(lags[0], R_eval, cost=COST, hold_btc_final=btc_hold_final)
    later = [core_metrics(wl, R_eval, cost=COST)["final"] for wl in lags]
    later_g = [core_metrics(wl, R_eval, cost=COST)["ann_log_growth"] for wl in lags]

    seed_mean_laters = []
    for s in HOLDOUT_SEEDS:
        s_lags = apply_execution_lags(seed_weights[s], max_lag=5)
        seed_mean_laters.append(float(np.mean([core_metrics(wl, R_eval, cost=COST)["final"] for wl in s_lags])))

    res: dict[str, Any] = {
        "final": m0["final"],
        "mean_later": float(np.mean(later)),
        "ann_log_growth": m0["ann_log_growth"],
        "mean_later_ann_log_growth": float(np.mean(later_g)),
        "sharpe": m0["sharpe"],
        "calmar": m0["calmar"],
        "max_dd": m0["max_dd"],
        "trades": m0["trades"],
        "ann_turnover": m0["ann_turnover"],
        "mean_weights": m0["mean_weights"],
        "seeds_beating_btc_mean_later": int(sum(x > btc_hold_final for x in seed_mean_laters)),
    }
    if compute_shifts:
        sh_f, _ = shift_series_batch(w_ens, R_eval, cost=COST, lo=21)
        res["p_itself"] = pval_ge(np.log2(np.maximum(sh_f, 1e-9)), float(np.log2(max(m0["final"], 1e-9))))
    return res, w_ens, seed_mean_laters


def _regime_slice_metrics(W_ens: np.ndarray, R_hold: np.ndarray, dates: pd.DatetimeIndex) -> dict[str, Any]:
    d_str = np.array([str(d.date()) for d in dates])
    slices = {
        "covid_2020": (d_str >= "2020-01-02") & (d_str <= "2020-12-31"),
        "tightening_2021_2022": (d_str >= "2021-01-01") & (d_str <= "2022-12-31"),
        "etf_regime_2024_2026": d_str >= "2024-01-01",
    }
    out: dict[str, Any] = {}
    for rk, mask in slices.items():
        m = core_metrics(W_ens[mask], R_hold[mask], cost=COST)
        out[rk] = {
            "sessions": int(mask.sum()),
            "ann_log_growth": m["ann_log_growth"],
            "max_dd": m["max_dd"],
            "sharpe": m["sharpe"],
            "ann_turnover": m["ann_turnover"],
        }
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 19 four-dimension factorial ablation study.")
    parser.add_argument("--data-root", default=None, help="Path to cached research data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=14, help="Parallel worker processes.")
    parser.add_argument("--stage", default="all", choices=("all", "AB", "CD"), help="Run all or staged halves.")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup check and exit.")
    args = parser.parse_args()

    if args.check:
        assert set(STATIC_CONTROL_DESCRIPTIONS.keys()) == set(ALL_NEURAL_ARCHS)
        print(json.dumps({
            "status": "ok",
            "mode": "zero-data-check",
            "script": "ablation19.py",
            "dimensions": ["A_mechanism_removal", "B_homeostasis", "C_target_horizon_vwap", "D_online_kappa"],
            "architectures": len(ALL_NEURAL_ARCHS),
        }))
        return

    t0 = time.time()
    plan_sha = verify_plan_seal()
    val_path = HERE / "val19.json"
    if not val_path.exists():
        raise FileNotFoundError("val19.json not found. Run val19.py first.")
    locked_params: dict[str, dict[str, Any]] = json.loads(val_path.read_text(encoding="utf-8"))["locked_params"]

    root = resolve_data_root(args.data_root)
    bundle = load_multi_asset_bundle(root, cut_date=None)
    cal = bundle["cal"]
    n_steps = len(bundle["R_all"])
    yrs = cal[:n_steps].year.values
    h_start = int(np.flatnonzero(yrs == HOLDOUT_YEARS[0])[0])
    h_end = int(np.flatnonzero(yrs == HOLDOUT_YEARS[-1])[-1]) + 1
    R_hold = bundle["R_all"][h_start:h_end]
    holdout_dates = cal[h_start:h_end]
    btc_hold_final = core_metrics(np.tile([1.0, 0.0, 0.0], (len(R_hold), 1)), R_hold, cost=COST)["final"]

    # Matched 1,752-session window (2020-01-02 .. 2026-12-22) for causal next-session 5-min VWAP-proxy execution
    R_hold_1752 = R_hold[:-1]
    R_vwap_next_1752 = bundle["R_vwap_next_session"][h_start : h_end - 1]
    btc_hold_1752_close = core_metrics(np.tile([1.0, 0.0, 0.0], (len(R_hold_1752), 1)), R_hold_1752, cost=COST)["final"]
    btc_hold_1752_vwap = core_metrics(np.tile([1.0, 0.0, 0.0], (len(R_vwap_next_1752), 1)), R_vwap_next_1752, cost=COST)["final"]

    # Specification of single-factor variants:
    # (variant_key, state_key, horizon, mech, homeo, target_mode, kappa)
    variants_ab = [
        ("baseline", "X_state", 21, True, True, "multi_asset_utility", 0.0),
        ("static_no_mech", "X_state", 21, False, True, "multi_asset_utility", 0.0),
        ("no_homeostasis", "X_state", 21, True, False, "multi_asset_utility", 0.0),
    ]
    variants_cd = [
        ("baseline", "X_state", 21, True, True, "multi_asset_utility", 0.0),
        ("target_crash_binary", "X_state", 21, True, True, "crash_hazard_binary", 0.0),
        ("horizon_5d", "X_state", 5, True, True, "multi_asset_utility", 0.0),
        ("horizon_63d", "X_state", 63, True, True, "multi_asset_utility", 0.0),
        ("price_close_only", "X_state_close_only", 21, True, True, "multi_asset_utility", 0.0),
        ("price_vwap_5min", "X_state_vwap", 21, True, True, "multi_asset_utility", 0.0),
        ("online_kappa_005", "X_state", 21, True, True, "multi_asset_utility", 0.05),
        ("online_kappa_015", "X_state", 21, True, True, "multi_asset_utility", 0.15),
    ]

    if args.stage == "AB":
        active_variants = variants_ab
    elif args.stage == "CD":
        active_variants = variants_cd
    else:
        seen_keys: set[str] = set()
        active_variants = []
        for row in variants_ab + variants_cd:
            if row[0] not in seen_keys:
                seen_keys.add(row[0])
                active_variants.append(row)

    sched_archs = ("NEAT_RECURRENT_POLICY",) + tuple(a for a in ALL_NEURAL_ARCHS if a != "NEAT_RECURRENT_POLICY")
    tasks = [
        (v_key, arch, locked_params[arch], seed, st_key, hor, mech, homeo, t_mode, kap)
        for arch in sched_archs
        for (v_key, st_key, hor, mech, homeo, t_mode, kap) in active_variants
        for seed in HOLDOUT_SEEDS
    ]
    print(
        f"[ablation19] Stage={args.stage}: running {len(tasks)} single-factor seed trajectories across {args.workers} workers...",
        flush=True,
    )

    weights_map: dict[tuple[str, str], dict[int, np.ndarray]] = {}
    params_count_map: dict[tuple[str, str], list[int]] = {}

    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_ablation_worker, initargs=(bundle,)) as ex:
        for v_key, arch, seed, w_pred, act_p in ex.map(_run_variant_task, tasks):
            weights_map.setdefault((v_key, arch), {})[seed] = w_pred
            params_count_map.setdefault((v_key, arch), []).append(act_p)

    out_path = HERE / "ablation19.json"
    existing: dict[str, Any] = (
        json.loads(out_path.read_text(encoding="utf-8")) if (args.stage != "all" and out_path.exists()) else {}
    )

    base_summaries: dict[str, dict[str, Any]] = {}
    base_ens_w: dict[str, np.ndarray] = {}
    base_seed_laters: dict[str, list[float]] = {}
    for arch in ALL_NEURAL_ARCHS:
        s_b, w_b, sl_b = _summarize_variant(weights_map[("baseline", arch)], R_hold, btc_hold_final)
        base_summaries[arch] = s_b
        base_ens_w[arch] = w_b
        base_seed_laters[arch] = sl_b

    dim_a = existing.get("dimension_A_mechanism_removal", {})
    dim_b = existing.get("dimension_B_homeostatic_normalization", {})
    dim_c = existing.get("dimension_C_target_horizon_and_5min_vwap_proxy", {})
    dim_d = existing.get("dimension_D_test_time_online_adaptation", {})

    if args.stage in ("all", "AB"):
        dim_a_archs: dict[str, Any] = {}
        for arch in ALL_NEURAL_ARCHS:
            s_st, _, sl_st = _summarize_variant(weights_map[("static_no_mech", arch)], R_hold, btc_hold_final)
            s_so = base_summaries[arch]
            wins = int(sum(a > b for a, b in zip(base_seed_laters[arch], sl_st)))
            dim_a_archs[arch] = {
                "static_control_description": STATIC_CONTROL_DESCRIPTIONS[arch],
                "self_organizing": s_so,
                "static_matched_control": s_st,
                "active_params_2026_mean": {
                    "self_organizing": round(float(np.mean(params_count_map[("baseline", arch)])), 1),
                    "static_matched_control": round(float(np.mean(params_count_map[("static_no_mech", arch)])), 1),
                },
                "delta_selforg_minus_static": {
                    "final_usd": float(s_so["final"] - s_st["final"]),
                    "mean_later_usd": float(s_so["mean_later"] - s_st["mean_later"]),
                    "ann_log_growth": float(s_so["ann_log_growth"] - s_st["ann_log_growth"]),
                    "max_dd": float(s_so["max_dd"] - s_st["max_dd"]),
                    "sharpe": float(s_so["sharpe"] - s_st["sharpe"]),
                    "trades": int(s_so["trades"] - s_st["trades"]),
                    "p_itself_diff": float(s_so["p_itself"] - s_st["p_itself"]),
                    "paired_seed_wins_mean_later_of_9": wins,
                },
            }
            print(
                f"  [Dim A] {arch:28s} SelfOrg 0-5d=${s_so['mean_later']:10,.0f} vs Static=${s_st['mean_later']:10,.0f} "
                f"(delta=${s_so['mean_later']-s_st['mean_later']:+10,.0f}, wins={wins}/9)",
                flush=True,
            )
        dim_a = {
            "primary_archs_beating_static_mean_later": int(
                sum(dim_a_archs[a]["delta_selforg_minus_static"]["mean_later_usd"] > 0 for a in PRIMARY_ARCHS)
            ),
            "primary_archs_improving_max_dd_vs_static": int(
                sum(dim_a_archs[a]["delta_selforg_minus_static"]["max_dd"] > 0 for a in PRIMARY_ARCHS)
            ),
            "architectures": dim_a_archs,
        }

        dim_b_archs: dict[str, Any] = {}
        for arch in ALL_NEURAL_ARCHS:
            s_un, w_un, sl_un = _summarize_variant(weights_map[("no_homeostasis", arch)], R_hold, btc_hold_final)
            s_hm = base_summaries[arch]
            reg_hm = _regime_slice_metrics(base_ens_w[arch], R_hold, holdout_dates)
            reg_un = _regime_slice_metrics(w_un, R_hold, holdout_dates)
            wins_h = int(sum(a > b for a, b in zip(base_seed_laters[arch], sl_un)))
            dim_b_archs[arch] = {
                "homeostatic_normalized": s_hm,
                "unnormalized_activations": s_un,
                "regimes_homeostatic": reg_hm,
                "regimes_unnormalized": reg_un,
                "delta_homeostatic_minus_unnormalized": {
                    "mean_later_usd": float(s_hm["mean_later"] - s_un["mean_later"]),
                    "ann_log_growth": float(s_hm["ann_log_growth"] - s_un["ann_log_growth"]),
                    "max_dd": float(s_hm["max_dd"] - s_un["max_dd"]),
                    "sharpe": float(s_hm["sharpe"] - s_un["sharpe"]),
                    "paired_seed_wins_mean_later_of_9": wins_h,
                    "covid_2020_ann_log_growth_delta": float(reg_hm["covid_2020"]["ann_log_growth"] - reg_un["covid_2020"]["ann_log_growth"]),
                    "tightening_2021_2022_max_dd_delta": float(reg_hm["tightening_2021_2022"]["max_dd"] - reg_un["tightening_2021_2022"]["max_dd"]),
                    "etf_2024_2026_ann_log_growth_delta": float(reg_hm["etf_regime_2024_2026"]["ann_log_growth"] - reg_un["etf_regime_2024_2026"]["ann_log_growth"]),
                },
            }
        dim_b = {
            "primary_archs_improved_mean_later_by_homeostasis": int(
                sum(dim_b_archs[a]["delta_homeostatic_minus_unnormalized"]["mean_later_usd"] > 0 for a in PRIMARY_ARCHS)
            ),
            "primary_archs_improved_2021_2022_dd_by_homeostasis": int(
                sum(dim_b_archs[a]["delta_homeostatic_minus_unnormalized"]["tightening_2021_2022_max_dd_delta"] > 0 for a in PRIMARY_ARCHS)
            ),
            "architectures": dim_b_archs,
        }

    if args.stage in ("all", "CD"):
        c1_target: dict[str, Any] = {}
        c2_horizons: dict[str, Any] = {}
        c3_vwap: dict[str, Any] = {}
        dim_d_archs: dict[str, Any] = {}

        for arch in ALL_NEURAL_ARCHS:
            s_base = base_summaries[arch]
            s_crash, _, sl_crash = _summarize_variant(weights_map[("target_crash_binary", arch)], R_hold, btc_hold_final)
            c1_target[arch] = {
                "multi_asset_relative_utility_21d": s_base,
                "round15_crash_hazard_binary_21d": s_crash,
                "delta_multi_asset_minus_crash_binary": {
                    "mean_later_usd": float(s_base["mean_later"] - s_crash["mean_later"]),
                    "ann_log_growth": float(s_base["ann_log_growth"] - s_crash["ann_log_growth"]),
                    "max_dd": float(s_base["max_dd"] - s_crash["max_dd"]),
                    "sharpe": float(s_base["sharpe"] - s_crash["sharpe"]),
                    "paired_seed_wins_of_9": int(sum(a > b for a, b in zip(base_seed_laters[arch], sl_crash))),
                },
            }

            s_h5, _, _ = _summarize_variant(weights_map[("horizon_5d", arch)], R_hold, btc_hold_final)
            s_h63, _, _ = _summarize_variant(weights_map[("horizon_63d", arch)], R_hold, btc_hold_final)
            c2_horizons[arch] = {
                "H5_short_weekly": s_h5,
                "H21_monthly_default": s_base,
                "H63_quarterly": s_h63,
                "best_horizon_by_mean_later": max(
                    (("5d", s_h5["mean_later"]), ("21d", s_base["mean_later"]), ("63d", s_h63["mean_later"])),
                    key=lambda kv: kv[1],
                )[0],
            }

            s_cl_only, _, _ = _summarize_variant(weights_map[("price_close_only", arch)], R_hold, btc_hold_final)
            s_vw_feat, _, _ = _summarize_variant(weights_map[("price_vwap_5min", arch)], R_hold, btc_hold_final)
            # Matched 1,752-session strictly causal execution comparison (Daily Close vs Next-Session 5-min VWAP-Proxy)
            cl_1752_seeds = {s: weights_map[("price_close_only", arch)][s][:-1] for s in HOLDOUT_SEEDS}
            vw_1752_seeds = {s: weights_map[("price_vwap_5min", arch)][s][:-1] for s in HOLDOUT_SEEDS}
            s_cl_exec_1752, _, _ = _summarize_variant(cl_1752_seeds, R_hold_1752, btc_hold_1752_close, compute_shifts=False)
            s_vw_exec_1752, _, _ = _summarize_variant(vw_1752_seeds, R_vwap_next_1752, btc_hold_1752_vwap, compute_shifts=False)
            c3_vwap[arch] = {
                "daily_close_only_1753": s_cl_only,
                "hybrid_state_close_exec_1753": s_base,
                "vwap_5min_features_close_exec_1753": s_vw_feat,
                "matched_1752_daily_close_execution": s_cl_exec_1752,
                "matched_1752_causal_next_session_5min_vwap_proxy_execution": s_vw_exec_1752,
                "delta_vwap_features_minus_close_only_mean_later_usd": float(s_vw_feat["mean_later"] - s_cl_only["mean_later"]),
                "delta_next_session_vwap_exec_minus_close_exec_1752_mean_later_usd": float(
                    s_vw_exec_1752["mean_later"] - s_cl_exec_1752["mean_later"]
                ),
            }

            s_k005, _, _ = _summarize_variant(weights_map[("online_kappa_005", arch)], R_hold, btc_hold_final)
            s_k015, _, _ = _summarize_variant(weights_map[("online_kappa_015", arch)], R_hold, btc_hold_final)
            dim_d_archs[arch] = {
                "kappa_0.00_frozen": s_base,
                "kappa_0.05_weak_causal_online": s_k005,
                "kappa_0.15_moderate_causal_online": s_k015,
                "delta_k005_minus_frozen_mean_later_usd": float(s_k005["mean_later"] - s_base["mean_later"]),
                "delta_k015_minus_frozen_mean_later_usd": float(s_k015["mean_later"] - s_base["mean_later"]),
            }
            print(
                f"  [Dim C/D] {arch:28s} Multi=${s_base['mean_later']:9,.0f} vs CrashBin=${s_crash['mean_later']:9,.0f} | "
                f"k0.05=${s_k005['mean_later']:9,.0f} k0.15=${s_k015['mean_later']:9,.0f}",
                flush=True,
            )

        dim_c = {
            "C1_target_multi_asset_vs_round15_crash_binary": {
                "primary_archs_multi_asset_beats_crash_binary": int(
                    sum(c1_target[a]["delta_multi_asset_minus_crash_binary"]["mean_later_usd"] > 0 for a in PRIMARY_ARCHS)
                ),
                "architectures": c1_target,
            },
            "C2_horizon_variation_5d_21d_63d": c2_horizons,
            "C3_price_proxy_5min_vwap_vs_daily_close": {
                "matched_fully_observed_5min_intervals": int(len(R_hold_1752)),
                "architectures": c3_vwap,
            },
        }
        dim_d = {
            "primary_archs_improved_by_k005": int(
                sum(dim_d_archs[a]["delta_k005_minus_frozen_mean_later_usd"] > 0 for a in PRIMARY_ARCHS)
            ),
            "primary_archs_improved_by_k015": int(
                sum(dim_d_archs[a]["delta_k015_minus_frozen_mean_later_usd"] > 0 for a in PRIMARY_ARCHS)
            ),
            "architectures": dim_d_archs,
        }

    payload = {
        "round": 19,
        "plan_sha256": plan_sha,
        "window": [str(cal[h_start].date()), str(cal[h_end].date())],
        "sessions": int(len(R_hold)),
        "seeds": list(HOLDOUT_SEEDS),
        "dimension_A_mechanism_removal": dim_a,
        "dimension_B_homeostatic_normalization": dim_b,
        "dimension_C_target_horizon_and_5min_vwap_proxy": dim_c,
        "dimension_D_test_time_online_adaptation": dim_d,
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    out_path.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"[ablation19] Stage={args.stage} saved to ablation19.json in {time.time() - t0:.1f}s.", flush=True)


if __name__ == "__main__":
    main()
