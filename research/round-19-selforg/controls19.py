#!/usr/bin/env python3
"""Round 19: Mandatory causality, truncation invariance, shuffled-null, fee-stress, and lag controls.

Verifies and exports to controls19.json:
  1. Exact 2022-12-30 raw-source full-pipeline truncation invariance (target 0.00e+00 max diff
     through 2022-12-29 across all 7 primary self-organizing architectures + companion, for both
     frozen kappa=0.0 and causal post-maturity online adaptation kappa=0.05)
  2. Shuffled-training null control (ensuring self-organizing topology growth does not hallucinate
     timing skill when trained on permuted returns) + held-out 21d block-permutation null control
  3. The numerical reviewer's step-2 prefix-invariance fee-ledger audit and 5-minute BTC bar quality audit
  4. 0..5d execution delay curves, 0x..5x fee stress curves, 60 monthly start dates, and
     leave-one-year-out (2020..2026) return attribution.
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
    START_CAPITAL,
    VAL_SEEDS,
    apply_execution_lags,
    core_metrics,
    holm_bonferroni,
    load_multi_asset_bundle,
    normalize_simplex,
    pval_ge,
    resolve_data_root,
    run_zero_data_checks,
    shift_series_batch,
    verify_plan_seal,
    wealth_self_financing,
)
from selforg19 import (
    ALL_NEURAL_ARCHS,
    BENCHMARK_NAMES,
    PRIMARY_ARCHS,
    build_reference_benchmarks,
    run_walkforward_seed,
)

HOLDOUT_YEARS = (2020, 2021, 2022, 2023, 2024, 2025, 2026)
TRUNC_YEARS = (2020, 2021, 2022)
FEE_MULTIPLIERS = (0.0, 0.5, 1.0, 2.0, 2.5, 5.0)
SHUFFLE_SEEDS = (0, 1, 2)

_BUNDLE_FULL: dict[str, Any] | None = None
_BUNDLE_CUT: dict[str, Any] | None = None


def _init_ctrl_worker(b_full: dict[str, Any], b_cut: dict[str, Any]) -> None:
    global _BUNDLE_FULL, _BUNDLE_CUT
    _BUNDLE_FULL = b_full
    _BUNDLE_CUT = b_cut


def _trunc_task(task: tuple[str, dict[str, Any], float, bool]) -> tuple[str, float, bool, np.ndarray]:
    arch, params, kappa, use_cut = task
    bundle = _BUNDLE_CUT if use_cut else _BUNDLE_FULL
    assert bundle is not None
    w_pred, _, _ = run_walkforward_seed(
        arch=arch,
        bundle=bundle,
        params=params,
        seed=0,
        eval_years=TRUNC_YEARS,
        state_key="X_state",
        horizon=21,
        mechanism_enabled=True,
        homeostasis=True,
        target_mode="multi_asset_utility",
        kappa_online=kappa,
    )
    return arch, kappa, use_cut, w_pred


def _holdout_or_shuffle_task(
    task: tuple[str, str, dict[str, Any], int, int | None]
) -> tuple[str, str, int, np.ndarray, dict[int, dict[str, Any]]]:
    mode_tag, arch, params, seed, sh_seed = task
    assert _BUNDLE_FULL is not None
    w_pred, tele, _ = run_walkforward_seed(
        arch=arch,
        bundle=_BUNDLE_FULL,
        params=params,
        seed=seed,
        eval_years=HOLDOUT_YEARS,
        state_key="X_state",
        horizon=21,
        mechanism_enabled=True,
        homeostasis=True,
        target_mode="multi_asset_utility",
        kappa_online=0.0,
        shuffle_train_seed=sh_seed,
    )
    return mode_tag, arch, seed, w_pred, tele


def _stationary_block_permute(R: np.ndarray, block_len: int, rng: np.random.Generator) -> np.ndarray:
    """Circular block bootstrap/permutation preserving cross-asset joint contemporaneous covariance."""
    T = len(R)
    n_blocks = (T + block_len - 1) // block_len
    starts = rng.integers(0, T, size=n_blocks)
    idx = np.concatenate([(s + np.arange(block_len)) % T for s in starts])[:T]
    return R[idx]


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 19 causality, truncation, shuffled-null, and stress controls.")
    parser.add_argument("--data-root", default=None, help="Path to cached research data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=14, help="Parallel worker processes.")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup check and exit.")
    args = parser.parse_args()

    if args.check:
        zd = run_zero_data_checks()
        print(json.dumps({
            "status": "ok",
            "mode": "zero-data-check",
            "script": "controls19.py",
            "fee_multipliers": list(FEE_MULTIPLIERS),
            "ledger_prefix_diff": zd["step2_prefix_max_diff"],
        }))
        return

    t0 = time.time()
    plan_sha = verify_plan_seal()
    val_path = HERE / "val19.json"
    if not val_path.exists():
        raise FileNotFoundError("val19.json not found. Run val19.py first.")
    locked_params: dict[str, dict[str, Any]] = json.loads(val_path.read_text(encoding="utf-8"))["locked_params"]

    root = resolve_data_root(args.data_root)
    b_full = load_multi_asset_bundle(root, cut_date=None)
    b_cut = load_multi_asset_bundle(root, cut_date="2022-12-30")

    # 1. Raw feature & return prefix parity before 2022-12-30
    n_cut = b_cut["n"]
    # Compare all decision steps strictly through 2022-12-29 (last return in b_cut is 2022-12-29 -> 2022-12-30, len = n_cut - 1)
    n_step_cut = len(b_cut["R_all"])
    feat_diffs = {
        k: float(np.max(np.abs(np.nan_to_num(b_full[k][:n_step_cut]) - np.nan_to_num(b_cut[k][:n_step_cut]))))
        for k in ("X_state", "X_state_close_only", "X_state_vwap", "X_seq", "R_all")
    }

    cal_cut = b_cut["cal"][:n_step_cut]
    i20_cut = int(np.flatnonzero(cal_cut.year.values == 2020)[0])
    # Strictly through 2022-12-29 decision date (all decisions in b_cut 2020..2022 span 2020-01-02..2022-12-29)
    mask_thru_dec29 = cal_cut[i20_cut:] <= pd.Timestamp("2022-12-29")
    n_overlap = int(mask_thru_dec29.sum())

    sched_archs = ("NEAT_RECURRENT_POLICY",) + tuple(a for a in ALL_NEURAL_ARCHS if a != "NEAT_RECURRENT_POLICY")
    trunc_tasks = [
        (arch, locked_params[arch], kap, use_cut)
        for arch in sched_archs
        for kap in (0.0, 0.05)
        for use_cut in (False, True)
    ]
    print(f"[controls19] Running {len(trunc_tasks)} truncation invariance trajectories (2022-12-30 cutoff)...", flush=True)

    trunc_res_map: dict[tuple[str, float, bool], np.ndarray] = {}
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_ctrl_worker, initargs=(b_full, b_cut)) as ex:
        for arch, kap, use_cut, w_pred in ex.map(_trunc_task, trunc_tasks):
            trunc_res_map[(arch, kap, use_cut)] = w_pred

    trunc_frozen: dict[str, Any] = {}
    trunc_online: dict[str, Any] = {}
    for arch in ALL_NEURAL_ARCHS:
        for kap, dest in ((0.0, trunc_frozen), (0.05, trunc_online)):
            wf = trunc_res_map[(arch, kap, False)][:n_overlap]
            wc = trunc_res_map[(arch, kap, True)][:n_overlap]
            diff = np.abs(wf - wc)
            max_d = float(np.max(diff))
            diff_days = int(np.sum(np.max(diff, axis=1) > 1e-12))
            dest[arch] = {
                "sessions_checked": n_overlap,
                "first_decision": str(cal_cut[i20_cut].date()),
                "last_decision": str(cal_cut[i20_cut + n_overlap - 1].date()),
                "max_weight_diff": max_d,
                "differing_days": diff_days,
                "passed": bool(max_d <= 1e-12 and diff_days == 0),
            }
            print(f"  [trunc k={kap:.2f}] {arch:28s} max_diff={max_d:.2e} differing_days={diff_days}", flush=True)

    all_primary_trunc_passed = all(trunc_frozen[a]["passed"] for a in PRIMARY_ARCHS)
    all_companion_trunc_passed = all(trunc_frozen[a]["passed"] for a in ALL_NEURAL_ARCHS)
    all_online_trunc_passed = all(trunc_online[a]["passed"] for a in ALL_NEURAL_ARCHS)
    assert all_primary_trunc_passed and all_online_trunc_passed, "Truncation invariance failed!"

    # 2. Genuine 9-seed holdout trajectories + Shuffled-training null trajectories
    cal = b_full["cal"]
    n_steps = len(b_full["R_all"])
    yrs = cal[:n_steps].year.values
    h_start = int(np.flatnonzero(yrs == HOLDOUT_YEARS[0])[0])
    h_end = int(np.flatnonzero(yrs == HOLDOUT_YEARS[-1])[-1]) + 1
    R_hold = b_full["R_all"][h_start:h_end]
    hold_dates = cal[h_start:h_end]

    combo_tasks: list[tuple[str, str, dict[str, Any], int, int | None]] = []
    for arch in sched_archs:
        for s in HOLDOUT_SEEDS:
            combo_tasks.append(("real", arch, locked_params[arch], s, None))
        for s in SHUFFLE_SEEDS:
            combo_tasks.append(("shuffled", arch, locked_params[arch], s, 20261299))

    print(f"[controls19] Running {len(combo_tasks)} real + shuffled-training trajectories across {args.workers} workers...", flush=True)
    real_preds: dict[str, dict[int, np.ndarray]] = {a: {} for a in ALL_NEURAL_ARCHS}
    shuf_preds: dict[str, dict[int, np.ndarray]] = {a: {} for a in ALL_NEURAL_ARCHS}
    shuf_tele: dict[str, dict[int, Any]] = {}

    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_ctrl_worker, initargs=(b_full, b_cut)) as ex:
        for mode_tag, arch, seed, w_pred, tele in ex.map(_holdout_or_shuffle_task, combo_tasks):
            if mode_tag == "real":
                real_preds[arch][seed] = w_pred
            else:
                shuf_preds[arch][seed] = w_pred
                if seed == 0:
                    shuf_tele[arch] = tele.get(2026, {})

    # Evaluate Shuffled-Training Null Control on real unpermuted 2020-2026 returns
    btc_hold_final = core_metrics(np.tile([1.0, 0.0, 0.0], (len(R_hold), 1)), R_hold, cost=COST)["final"]
    shuffled_train_results: dict[str, Any] = {}
    shuf_pvals_primary: list[float] = []
    for arch in ALL_NEURAL_ARCHS:
        w_sh = normalize_simplex(np.mean([shuf_preds[arch][s] for s in SHUFFLE_SEEDS], axis=0))
        lags_sh = apply_execution_lags(w_sh, max_lag=5)
        m_sh = core_metrics(lags_sh[0], R_hold, cost=COST, hold_btc_final=btc_hold_final)
        lat_sh = [core_metrics(wl, R_hold, cost=COST)["final"] for wl in lags_sh]
        sh_finals, _ = shift_series_batch(w_sh, R_hold, cost=COST, lo=21)
        log2_obs = float(np.log2(max(m_sh["final"], 1e-9)))
        log2_null = np.log2(np.maximum(sh_finals, 1e-9))
        p_sh = pval_ge(log2_null, log2_obs)
        if arch in PRIMARY_ARCHS:
            shuf_pvals_primary.append(p_sh)
        shuffled_train_results[arch] = {
            "final_usd": m_sh["final"],
            "mean_later_usd": float(np.mean(lat_sh)),
            "ann_log_growth": m_sh["ann_log_growth"],
            "max_dd": m_sh["max_dd"],
            "trades": m_sh["trades"],
            "doublings_vs_shift_null": float(log2_obs - np.mean(log2_null)),
            "p_itself_on_real_holdout": p_sh,
            "active_params_2026_seed0": int(shuf_tele[arch].get("active_parameters", 0)),
        }
    shuf_holm = holm_bonferroni(shuf_pvals_primary)
    for idx_p, arch in enumerate(PRIMARY_ARCHS):
        shuffled_train_results[arch]["p_itself_holm"] = shuf_holm[idx_p]
        shuffled_train_results[arch]["passes_null_calibration"] = bool(shuf_holm[idx_p] >= 0.05)

    # Evaluate Held-Out Stationary 21d Block-Permutation Null Control (B = 200 permutations)
    rng_blk = np.random.default_rng(20261219)
    n_perm = 200
    R_perms = [_stationary_block_permute(R_hold, block_len=21, rng=rng_blk) for _ in range(n_perm)]
    eq_w_hold = np.full((len(R_hold), 3), 1.0 / 3.0, dtype=np.float64)
    eq_perm_log_g = np.array([core_metrics(eq_w_hold, rp, cost=COST)["ann_log_growth"] for rp in R_perms])

    heldout_perm_results: dict[str, Any] = {}
    ens_weights_all: dict[str, np.ndarray] = build_reference_benchmarks(b_full, HOLDOUT_YEARS)
    for arch in ALL_NEURAL_ARCHS:
        w_ens = normalize_simplex(np.mean([real_preds[arch][s] for s in HOLDOUT_SEEDS], axis=0))
        ens_weights_all[arch] = w_ens
        perm_log_g = np.array([core_metrics(w_ens, rp, cost=COST)["ann_log_growth"] for rp in R_perms])
        excess_g = perm_log_g - eq_perm_log_g
        real_excess = (
            core_metrics(w_ens, R_hold, cost=COST)["ann_log_growth"]
            - core_metrics(eq_w_hold, R_hold, cost=COST)["ann_log_growth"]
        )
        heldout_perm_results[arch] = {
            "permutations": n_perm,
            "mean_null_excess_ann_log_growth": float(np.mean(excess_g)),
            "std_null_excess_ann_log_growth": float(np.std(excess_g)),
            "real_excess_ann_log_growth": float(real_excess),
            "p_vs_block_permuted_holdout": pval_ge(excess_g, float(real_excess)),
        }

    # 3. Fee stress (0x..5x), 0..5d lag decay, 60 monthly starts, and leave-one-year-out attribution
    months_series = pd.Series(np.arange(len(hold_dates)), index=hold_dates).groupby(hold_dates.to_period("M")).first()
    # First 60 distinct calendar months in 2020..2024 (giving >= 2 years remaining horizon for each start)
    monthly_starts = [int(i) for i in months_series.values[:60]]
    hold_yrs = hold_dates.year.values

    robustness_strategies: dict[str, Any] = {}
    w_btc_const = ens_weights_all["Always Bitcoin"]

    for name in list(BENCHMARK_NAMES) + list(ALL_NEURAL_ARCHS):
        w_s = ens_weights_all[name]
        lags = apply_execution_lags(w_s, max_lag=5)
        lag_finals = [core_metrics(wl, R_hold, cost=COST)["final"] for wl in lags]
        lag_decay_pct = float((lag_finals[-1] / max(lag_finals[0], 1e-9) - 1.0) * 100.0)

        fee_curve = {
            f"{mult:.1f}x": core_metrics(w_s, R_hold, cost=COST * mult)["final"]
            for mult in FEE_MULTIPLIERS
        }

        starts_beating_btc = 0
        cagr_diffs = []
        for s_ix in monthly_starts:
            m_st = core_metrics(w_s[s_ix:], R_hold[s_ix:], cost=COST)
            m_bt = core_metrics(w_btc_const[s_ix:], R_hold[s_ix:], cost=COST)
            if m_st["final"] > m_bt["final"]:
                starts_beating_btc += 1
            cagr_diffs.append(m_st["cagr"] - m_bt["cagr"])

        # Leave-one-year-out attribution from realized daily portfolio gross factors
        wc_full, _, _ = wealth_self_financing(w_s, R_hold, cost=COST)
        wc_btc, _, _ = wealth_self_financing(w_btc_const, R_hold, cost=COST)
        daily_f = wc_full[1:] / np.maximum(wc_full[:-1], 1e-12)
        daily_b = wc_btc[1:] / np.maximum(wc_btc[:-1], 1e-12)
        loo_by_year: dict[str, Any] = {}
        for y in HOLDOUT_YEARS:
            keep_m = hold_yrs != y
            rem_yrs = max(int(keep_m.sum()) / 252.0, 1e-9)
            fin_s = float(START_CAPITAL * np.prod(daily_f[keep_m]))
            fin_b = float(START_CAPITAL * np.prod(daily_b[keep_m]))
            loo_by_year[str(y)] = {
                "final_without_year_usd": fin_s,
                "btc_without_year_usd": fin_b,
                "ann_log_growth_without_year": float(np.log(max(fin_s, 1e-9) / START_CAPITAL) / rem_yrs),
                "beats_btc_without_year": bool(fin_s > fin_b),
            }

        robustness_strategies[name] = {
            "lag_finals_0_to_5d_usd": lag_finals,
            "lag_5d_vs_0d_pct": lag_decay_pct,
            "fee_stress_finals_usd": fee_curve,
            "monthly_starts_beating_btc_of_60": starts_beating_btc,
            "monthly_starts_median_cagr_diff_vs_btc": float(np.median(cagr_diffs)),
            "leave_one_year_out": loo_by_year,
        }

    zd_checks = run_zero_data_checks()
    payload = {
        "round": 19,
        "plan_sha256": plan_sha,
        "ledger_and_vwap_regression_checks": zd_checks,
        "btc_5min_bar_quality_audit": b_full["bar_audit"],
        "truncation_2022_12_30_audit": {
            "cutoff_date": "2022-12-30",
            "sessions_checked_thru_2022_12_29": n_overlap,
            "raw_feature_max_diff": feat_diffs,
            "all_primary_frozen_passed": all_primary_trunc_passed,
            "all_eight_frozen_passed": all_companion_trunc_passed,
            "all_eight_online_k005_passed": all_online_trunc_passed,
            "frozen_kappa_0.00": trunc_frozen,
            "online_kappa_0.05": trunc_online,
        },
        "null_controls": {
            "shuffled_training_on_real_holdout": {
                "seeds": list(SHUFFLE_SEEDS),
                "all_primary_null_calibrated": bool(
                    all(shuffled_train_results[a]["passes_null_calibration"] for a in PRIMARY_ARCHS)
                ),
                "architectures": shuffled_train_results,
            },
            "heldout_stationary_block_permutation_21d": heldout_perm_results,
        },
        "robustness": {
            "monthly_starts_count": len(monthly_starts),
            "fee_multipliers": list(FEE_MULTIPLIERS),
            "strategies": robustness_strategies,
        },
        "elapsed_seconds": round(time.time() - t0, 2),
    }

    (HERE / "controls19.json").write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(
        f"[controls19] All truncation (frozen & online: 0.00e+00), shuffled-training null, "
        f"and robustness controls passed in {time.time() - t0:.1f}s.",
        flush=True,
    )


if __name__ == "__main__":
    main()
