#!/usr/bin/env python3
"""Round 19: Strictly pre-2020 hyperparameter validation and primary candidate lock (<= 2019-12-31).

Evaluates all 7 primary self-organizing architectures (+ PLASTIC_REWIRING_TDNN companion) across
their pre-registered 4-point grids on 2016-01-04 .. 2019-12-31 (3 deterministic seeds 0..2,
annual causal expanding refits where every training outcome matures on or before Dec 31 of y - 1),
locks the top-scoring configuration per architecture, and locks the single highest-scoring
pre-2020 primary candidate before any 2020-2026 holdout run.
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

from data19 import (
    COST,
    HERE,
    VAL_SEEDS,
    apply_execution_lags,
    core_metrics,
    load_multi_asset_bundle,
    normalize_simplex,
    resolve_data_root,
    val_score,
    verify_plan_seal,
)
from selforg19 import (
    ALL_NEURAL_ARCHS,
    COMPANION_ARCHS,
    PRIMARY_ARCHS,
    VALIDATION_GRIDS,
    build_reference_benchmarks,
    run_walkforward_seed,
)

VAL_YEARS = (2016, 2017, 2018, 2019)
_SHARED_BUNDLE: dict[str, Any] | None = None


def _init_val_worker(bundle: dict[str, Any]) -> None:
    global _SHARED_BUNDLE
    _SHARED_BUNDLE = bundle


def _eval_val_task(task: tuple[str, int, dict[str, Any], int]) -> tuple[str, int, int, np.ndarray, dict[int, dict[str, Any]]]:
    arch, cfg_idx, params, seed = task
    assert _SHARED_BUNDLE is not None
    w_pred, tele, _ = run_walkforward_seed(
        arch=arch,
        bundle=_SHARED_BUNDLE,
        params=params,
        seed=seed,
        eval_years=VAL_YEARS,
        state_key="X_state",
        horizon=21,
        mechanism_enabled=True,
        homeostasis=True,
        target_mode="multi_asset_utility",
        kappa_online=0.0,
    )
    return arch, cfg_idx, seed, w_pred, tele


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 19 strictly pre-2020 validation and candidate lock.")
    parser.add_argument("--data-root", default=None, help="Path to cached research data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=12, help="Parallel worker processes.")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup check and exit.")
    args = parser.parse_args()

    if args.check:
        grid_counts = {k: len(v) for k, v in VALIDATION_GRIDS.items()}
        assert set(ALL_NEURAL_ARCHS) == set(VALIDATION_GRIDS.keys())
        print(json.dumps({
            "status": "ok",
            "mode": "zero-data-check",
            "script": "val19.py",
            "val_years": list(VAL_YEARS),
            "val_seeds": list(VAL_SEEDS),
            "grid_counts": grid_counts,
        }))
        return

    t0 = time.time()
    plan_sha = verify_plan_seal()
    root = resolve_data_root(args.data_root)
    # Truncate raw data strictly at 2019-12-31 so post-2019 prices cannot even exist in memory!
    bundle_val = load_multi_asset_bundle(root, cut_date="2019-12-31")
    cal = bundle_val["cal"]
    n_steps = len(bundle_val["R_all"])
    yrs = cal[:n_steps].year.values
    v_start = int(np.flatnonzero(yrs == VAL_YEARS[0])[0])
    v_end = int(np.flatnonzero(yrs == VAL_YEARS[-1])[-1]) + 1
    R_val = bundle_val["R_all"][v_start:v_end]

    last_return_maturity = str(cal[v_end].date())
    assert last_return_maturity <= "2019-12-31", f"Validation leak past 2019-12-31: {last_return_maturity}"

    # Schedule longest-running NEAT tasks first (LPT order) to prevent tail worker stragglers
    sched_archs = ("NEAT_RECURRENT_POLICY",) + tuple(a for a in ALL_NEURAL_ARCHS if a != "NEAT_RECURRENT_POLICY")
    tasks: list[tuple[str, int, dict[str, Any], int]] = []
    for arch in sched_archs:
        for cfg_idx, params in enumerate(VALIDATION_GRIDS[arch]):
            for seed in VAL_SEEDS:
                tasks.append((arch, cfg_idx, params, seed))

    print(f"[val19] Running {len(tasks)} pre-2020 causal refit trajectories across {args.workers} workers...", flush=True)
    seed_preds: dict[tuple[str, int], dict[int, np.ndarray]] = {}
    sample_tele: dict[tuple[str, int], dict[int, dict[str, Any]]] = {}

    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_val_worker, initargs=(bundle_val,)) as ex:
        for arch, cfg_idx, seed, w_pred, tele in ex.map(_eval_val_task, tasks):
            seed_preds.setdefault((arch, cfg_idx), {})[seed] = w_pred
            if seed == 0:
                sample_tele[(arch, cfg_idx)] = tele

    # Verify every annual training cutoff matured strictly <= (y - 1)-12-31
    for (arch, cfg_idx), tele_yr in sample_tele.items():
        for y, t_info in tele_yr.items():
            assert t_info["last_train_maturity_date"] <= f"{y - 1}-12-31", (
                f"{arch} cfg {cfg_idx} year {y} leaked training maturity {t_info['last_train_maturity_date']}"
            )

    sweeps: dict[str, list[dict[str, Any]]] = {}
    locked_params: dict[str, dict[str, Any]] = {}
    locked_scores: dict[str, float] = {}

    btc_hold_val = core_metrics(np.tile([1.0, 0.0, 0.0], (len(R_val), 1)), R_val)["final"]

    for arch in ALL_NEURAL_ARCHS:
        rows = []
        for cfg_idx, params in enumerate(VALIDATION_GRIDS[arch]):
            w_ens = normalize_simplex(np.mean([seed_preds[(arch, cfg_idx)][s] for s in VAL_SEEDS], axis=0))
            w_lags = apply_execution_lags(w_ens, max_lag=5)
            sc = val_score(w_lags, R_val, cost=COST)
            m0 = core_metrics(w_lags[0], R_val, cost=COST, hold_btc_final=btc_hold_val)
            later_finals = [core_metrics(wl, R_val, cost=COST)["final"] for wl in w_lags]
            rows.append({
                "config_index": cfg_idx,
                "params": params,
                "val_score": sc,
                "final_usd": m0["final"],
                "mean_later_usd": float(np.mean(later_finals)),
                "ann_log_growth": m0["ann_log_growth"],
                "max_dd": m0["max_dd"],
                "sharpe": m0["sharpe"],
                "trades": m0["trades"],
                "ann_turnover": m0["ann_turnover"],
            })
        rows.sort(key=lambda r: r["val_score"], reverse=True)
        sweeps[arch] = rows
        locked_params[arch] = rows[0]["params"]
        locked_scores[arch] = float(rows[0]["val_score"])
        print(
            f"  [lock] {arch:28s} score={rows[0]['val_score']:+.4f} "
            f"final=${rows[0]['final_usd']:,.0f} DD={rows[0]['max_dd']*100:.1f}% params={rows[0]['params']}",
            flush=True,
        )

    # Reference benchmarks on the exact 2016-2019 validation slice
    bench_weights = build_reference_benchmarks(bundle_val, VAL_YEARS)
    benchmarks_val: dict[str, Any] = {}
    for b_name, w_b in bench_weights.items():
        b_lags = apply_execution_lags(w_b, max_lag=5)
        b_sc = val_score(b_lags, R_val, cost=COST)
        bm0 = core_metrics(b_lags[0], R_val, cost=COST, hold_btc_final=btc_hold_val)
        benchmarks_val[b_name] = {
            "val_score": b_sc,
            "final_usd": bm0["final"],
            "mean_later_usd": float(np.mean([core_metrics(wl, R_val, cost=COST)["final"] for wl in b_lags])),
            "ann_log_growth": bm0["ann_log_growth"],
            "max_dd": bm0["max_dd"],
            "sharpe": bm0["sharpe"],
            "trades": bm0["trades"],
            "ann_turnover": bm0["ann_turnover"],
        }

    selected_primary = max(PRIMARY_ARCHS, key=lambda a: locked_scores[a])
    payload = {
        "round": 19,
        "plan_sha256": plan_sha,
        "validation_window": [str(cal[v_start].date()), last_return_maturity],
        "validation_sessions": int(len(R_val)),
        "validation_years": list(VAL_YEARS),
        "validation_seeds": list(VAL_SEEDS),
        "primary_architectures": list(PRIMARY_ARCHS),
        "companion_architectures": list(COMPANION_ARCHS),
        "selected_primary_candidate": selected_primary,
        "selected_primary_val_score": locked_scores[selected_primary],
        "locked_params": locked_params,
        "locked_val_scores": locked_scores,
        "sweeps": sweeps,
        "reference_benchmarks_val": benchmarks_val,
        "elapsed_seconds": round(time.time() - t0, 2),
    }

    out_path = HERE / "val19.json"
    out_path.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(
        f"[val19] Locked selected primary candidate: {selected_primary} "
        f"(val_score={locked_scores[selected_primary]:+.4f}) in {time.time() - t0:.1f}s.",
        flush=True,
    )


if __name__ == "__main__":
    main()
