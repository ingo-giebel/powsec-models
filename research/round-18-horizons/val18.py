#!/usr/bin/env python3
"""Round 18 strictly pre-2020 (<= 2019-12-31) nested validation and hyperparameter lock.

Physical Pre-2020 Isolation:
  Slices all price, channel, and return arrays strictly at index i19_end (2019-12-31)
  before constructing targets or running any fit, guaranteeing that every multi-horizon
  endpoint t + H and validation portfolio return matures on or before 2019-12-31.

Supports zero-data clean startup check via --check.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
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
    WINDOWS,
    build_horizon_targets,
    build_tier_channels,
    build_window_representations,
    forecast_skill_metrics,
    get_asset_price_matrix,
    load_round18_bundle,
    portfolio_metrics,
    preprocess_channels,
    resolve_data_root,
    validation_composite_score,
)
from models18 import (
    DEPTH_WIDTH_CONFIGS,
    DIRECT_POLICY_ARCHS,
    EPOCH_BUDGETS,
    LOSSES,
    NEURAL_ARCHS,
    OPTIMIZERS,
    REBALANCE_RULES,
    build_benchmark_allocation,
    translate_signals_to_weights,
    walkforward_predict,
)

HERE = Path(__file__).resolve().parent
VAL_PRED_YEARS = [2016, 2017, 2018, 2019]
VAL_SEEDS = (0, 1, 2)

# Global worker context populated once per worker process
_PRE_CTX: dict[str, Any] = {}


def _init_val_worker(data_root_str: str) -> None:
    global _PRE_CTX
    b = load_round18_bundle(Path(data_root_str), cut=False)
    n_pre = b["i19_end"] + 1  # Strictly <= 2019-12-31
    cal_pre = b["cal"][:n_pre]
    R_pre = b["R_close"][: b["i19_end"]]  # Last interval ends at P[i19_end] = 2019-12-31

    # Precompute default Tier 2 / close / vol_norm window representations and targets
    px_close, _ = get_asset_price_matrix(b, price_rep="close", crypto_leg="btc")
    px_pre = px_close[:n_pre]
    S_t2, _ = build_tier_channels(b, tier="tier2", price_rep="close", crypto_leg="btc")
    S_t2_pre = preprocess_channels(S_t2[:n_pre], mode="vol_norm")

    win_reps = {W: build_window_representations(S_t2_pre, W) for W in WINDOWS}
    targets = {H: build_horizon_targets(px_pre, H) for H in HORIZONS}

    _PRE_CTX = {
        "bundle": b,
        "n_pre": n_pre,
        "i17": b["i17"],
        "i19_end": b["i19_end"],
        "cal_pre": cal_pre,
        "R_pre": R_pre,
        "px_pre": px_pre,
        "win_reps": win_reps,
        "targets": targets,
    }


def _eval_pre2020_predictions(
    P_ens: np.ndarray,
    H: int,
    arch: str,
    rule: str,
    ctx: dict[str, Any],
) -> dict[str, Any]:
    i17 = ctx["i17"]
    i19_end = ctx["i19_end"]
    R_val = ctx["R_pre"][i17:i19_end]
    tgt = ctx["targets"][H]

    val_mask = np.zeros(ctx["n_pre"], dtype=bool)
    val_mask[i17:i19_end] = True
    f_metrics = forecast_skill_metrics(P_ens, tgt, val_mask)

    direct = arch in DIRECT_POLICY_ARCHS
    W_lags, rm_lags = [], []
    for d in range(6):
        Wl, rml = translate_signals_to_weights(
            P_ens, i17, i19_end, H=H, lag=1 + d, rule=rule, direct_policy=direct
        )
        W_lags.append(Wl)
        rm_lags.append(rml)

    v_comp = validation_composite_score(
        W_lags, rm_lags, R_val, mean_pairwise_auc=f_metrics["mean_pairwise_auc"]
    )
    return {
        "forecast": f_metrics,
        "portfolio": v_comp,
        "val_score": v_comp["val_score"],
    }


def _run_val_cell_job(task: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    ctx = _PRE_CTX
    key = task["key"]
    arch = task["arch"]
    W = int(task["W"])
    H = int(task["H"])
    cfg = dict(task["config"])
    rule = str(cfg.get("rebalance_rule", "conviction_hysteresis"))
    tier = str(cfg.get("tier", "tier2"))
    price_rep = str(cfg.get("price_rep", "close"))
    preproc = str(cfg.get("preprocess", "vol_norm"))

    if tier == "tier2" and price_rep == "close" and preproc == "vol_norm":
        win_rep = ctx["win_reps"][W]
        tgt = ctx["targets"][H]
    else:
        b = ctx["bundle"]
        n_pre = ctx["n_pre"]
        px_m, _ = get_asset_price_matrix(b, price_rep=price_rep, crypto_leg="btc")
        S_raw, _ = build_tier_channels(b, tier=tier, price_rep=price_rep, crypto_leg="btc")
        S_p = preprocess_channels(S_raw[:n_pre], mode=preproc)
        win_rep = build_window_representations(S_p, W)
        tgt = build_horizon_targets(px_m[:n_pre], H)

    if arch == "RIDGE_RELATIVE":
        wf = walkforward_predict(
            arch,
            ctx["cal_pre"],
            win_rep,
            tgt,
            eval_years=VAL_PRED_YEARS,
            seed=0,
            config=cfg,
            max_train_cutoff_idx=ctx["i19_end"],
        )
        P_ens = wf["P_pred"]
        mat_dates = wf["max_label_maturity_used"]
    else:
        p_seeds = []
        mat_dates = {}
        for s in VAL_SEEDS:
            wf = walkforward_predict(
                arch,
                ctx["cal_pre"],
                win_rep,
                tgt,
                eval_years=VAL_PRED_YEARS,
                seed=s,
                config=cfg,
                max_train_cutoff_idx=ctx["i19_end"],
            )
            p_seeds.append(wf["P_pred"])
            if s == 0:
                mat_dates = wf["max_label_maturity_used"]
        P_ens = np.nanmean(np.stack(p_seeds, axis=0), axis=0)

    scored = _eval_pre2020_predictions(P_ens, H=H, arch=arch, rule=rule, ctx=ctx)
    return (
        key,
        {
            "arch": arch,
            "W": W,
            "H": H,
            "config": cfg,
            "max_train_label_maturity": mat_dates,
            **scored,
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 18 strictly pre-2020 validation and lock.")
    parser.add_argument("--data-root", default=None, help="Path to cached data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=min(12, os.cpu_count() or 4), help="Worker processes.")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup check and exit.")
    args = parser.parse_args()

    if args.check:
        print(
            json.dumps(
                {
                    "status": "ok",
                    "mode": "zero-data-check",
                    "grid_cells": len(WINDOWS) * len(HORIZONS),
                    "architectures": len(NEURAL_ARCHS),
                    "cutoff": "2019-12-31",
                }
            )
        )
        return

    t0 = time.perf_counter()
    root = resolve_data_root(args.data_root)
    b = load_round18_bundle(root, cut=False)
    i17, i19_end = b["i17"], b["i19_end"]
    R_val = b["R_close"][i17:i19_end]

    # 1. Pre-2020 static & prior-round benchmark scores (strictly 2017-01-03 .. 2019-12-31)
    bench_pre2020: dict[str, Any] = {}
    for bname in ("BUY_HOLD_BTC", "BUY_HOLD_MSCI", "BUY_HOLD_TBILL", "SIXTY_FORTY", "EQUAL_WEIGHT", "JOINT_OR_ALARM"):
        W_lags, rm_lags = [], []
        for d in range(6):
            Wl, rml = build_benchmark_allocation(bname, b, i17, i19_end, lag=1 + d)
            W_lags.append(Wl)
            rm_lags.append(rml)
        bench_pre2020[bname] = validation_composite_score(W_lags, rm_lags, R_val, mean_pairwise_auc=0.50)

    # 2. Stage A: Complete 7 x 6 = 42 (W x H) pre-2020 grid for RIDGE_RELATIVE (endpoint + excursion)
    #    and multi-scale neural reference DILATED_MULTISCALE_TDNN
    base_nn_cfg = {
        "tier": "tier2",
        "price_rep": "close",
        "preprocess": "vol_norm",
        "target_mode": "endpoint",
        "optimizer": "adamw",
        "loss": "huber_excess",
        "depth_width": "2x64",
        "epochs": 25,
        "rebalance_rule": "conviction_hysteresis",
    }

    stage_a_tasks: list[dict[str, Any]] = []
    for W in WINDOWS:
        for H in HORIZONS:
            stage_a_tasks.append({
                "key": f"RIDGE_EP__W{W}_H{H}",
                "arch": "RIDGE_RELATIVE",
                "W": W,
                "H": H,
                "config": {**base_nn_cfg, "target_mode": "endpoint"},
            })
            stage_a_tasks.append({
                "key": f"RIDGE_EX__W{W}_H{H}",
                "arch": "RIDGE_RELATIVE",
                "W": W,
                "H": H,
                "config": {**base_nn_cfg, "target_mode": "excursion"},
            })
            stage_a_tasks.append({
                "key": f"NN_GRID__W{W}_H{H}",
                "arch": "DILATED_MULTISCALE_TDNN",
                "W": W,
                "H": H,
                "config": base_nn_cfg,
            })

    stage_a_res: dict[str, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_val_worker, initargs=(str(root),)) as ex:
        for k, res in ex.map(_run_val_cell_job, stage_a_tasks):
            stage_a_res[k] = res

    # Best pre-2020 window W*(H) per horizon H from Stage A neural grid
    best_W_for_H: dict[int, int] = {}
    for H in HORIZONS:
        best_w = max(
            WINDOWS,
            key=lambda w: stage_a_res[f"NN_GRID__W{w}_H{H}"]["val_score"],
        )
        best_W_for_H[H] = int(best_w)

    # 3. Stage B: All 9 NN architectures across all 6 horizons at W*(H) + pre-2020 design screen
    stage_b_tasks: list[dict[str, Any]] = []
    for arch in NEURAL_ARCHS:
        loss_default = "cost_aware_log_utility" if arch in DIRECT_POLICY_ARCHS else "huber_excess"
        for H in HORIZONS:
            stage_b_tasks.append({
                "key": f"ARCH_H__{arch}__H{H}",
                "arch": arch,
                "W": best_W_for_H[H],
                "H": H,
                "config": {**base_nn_cfg, "loss": loss_default},
            })

    # Pre-2020 design variations around top Stage A cell (W0, H0)
    best_grid_key = max(
        (f"NN_GRID__W{W}_H{H}" for W in WINDOWS for H in HORIZONS),
        key=lambda k: stage_a_res[k]["val_score"],
    )
    w0 = int(stage_a_res[best_grid_key]["W"])
    h0 = int(stage_a_res[best_grid_key]["H"])

    for tier in ("tier1", "tier2", "tier3"):
        stage_b_tasks.append({"key": f"VAR_TIER__{tier}", "arch": "DILATED_MULTISCALE_TDNN", "W": w0, "H": h0, "config": {**base_nn_cfg, "tier": tier}})
    for prep in ("close", "open_close", "vw_proxy_5m"):
        stage_b_tasks.append({"key": f"VAR_PREP__{prep}", "arch": "DILATED_MULTISCALE_TDNN", "W": w0, "H": h0, "config": {**base_nn_cfg, "price_rep": prep}})
    for pmode in ("vol_norm", "rolling_rank", "expanding_z", "ewma_detrend"):
        stage_b_tasks.append({"key": f"VAR_NORM__{pmode}", "arch": "DILATED_MULTISCALE_TDNN", "W": w0, "H": h0, "config": {**base_nn_cfg, "preprocess": pmode}})
    for opt_n in OPTIMIZERS:
        stage_b_tasks.append({"key": f"VAR_OPT__{opt_n}", "arch": "DILATED_MULTISCALE_TDNN", "W": w0, "H": h0, "config": {**base_nn_cfg, "optimizer": opt_n}})
    for loss_n in LOSSES:
        stage_b_tasks.append({"key": f"VAR_LOSS__{loss_n}", "arch": "DILATED_MULTISCALE_TDNN", "W": w0, "H": h0, "config": {**base_nn_cfg, "loss": loss_n}})
    for dw in DEPTH_WIDTH_CONFIGS:
        stage_b_tasks.append({"key": f"VAR_DW__{dw}", "arch": "DILATED_MULTISCALE_TDNN", "W": w0, "H": h0, "config": {**base_nn_cfg, "depth_width": dw}})
    for ep in EPOCH_BUDGETS:
        stage_b_tasks.append({"key": f"VAR_EP__{ep}", "arch": "DILATED_MULTISCALE_TDNN", "W": w0, "H": h0, "config": {**base_nn_cfg, "epochs": ep}})
    for rrule in REBALANCE_RULES:
        stage_b_tasks.append({"key": f"VAR_RULE__{rrule}", "arch": "DILATED_MULTISCALE_TDNN", "W": w0, "H": h0, "config": {**base_nn_cfg, "rebalance_rule": rrule}})

    stage_b_res: dict[str, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_val_worker, initargs=(str(root),)) as ex:
        for k, res in ex.map(_run_val_cell_job, stage_b_tasks):
            stage_b_res[k] = res

    # 4. Assemble strictly pre-2020 locked configurations
    best_per_arch: dict[str, Any] = {}
    for arch in NEURAL_ARCHS:
        cand_keys = [f"ARCH_H__{arch}__H{H}" for H in HORIZONS]
        bk = max(cand_keys, key=lambda k: stage_b_res[k]["val_score"])
        best_per_arch[arch] = stage_b_res[bk]

    ridge_best_key = max(
        (f"RIDGE_EP__W{W}_H{H}" for W in WINDOWS for H in HORIZONS),
        key=lambda k: stage_a_res[k]["val_score"],
    )
    best_per_arch["RIDGE_RELATIVE"] = stage_a_res[ridge_best_key]

    best_per_horizon: dict[str, Any] = {}
    for H in HORIZONS:
        cand_keys = [f"ARCH_H__{arch}__H{H}" for arch in NEURAL_ARCHS]
        bk = max(cand_keys, key=lambda k: stage_b_res[k]["val_score"])
        best_per_horizon[str(H)] = stage_b_res[bk]

    top_arch_name = max(NEURAL_ARCHS, key=lambda a: best_per_arch[a]["val_score"])
    top_arch_entry = best_per_arch[top_arch_name]

    # Pre-2020 winning individual design factors
    best_factors = {
        "tier": max(("tier1", "tier2", "tier3"), key=lambda x: stage_b_res[f"VAR_TIER__{x}"]["val_score"]),
        "price_rep": max(("close", "open_close", "vw_proxy_5m"), key=lambda x: stage_b_res[f"VAR_PREP__{x}"]["val_score"]),
        "preprocess": max(("vol_norm", "rolling_rank", "expanding_z", "ewma_detrend"), key=lambda x: stage_b_res[f"VAR_NORM__{x}"]["val_score"]),
        "optimizer": max(OPTIMIZERS, key=lambda x: stage_b_res[f"VAR_OPT__{x}"]["val_score"]),
        "loss": max(LOSSES, key=lambda x: stage_b_res[f"VAR_LOSS__{x}"]["val_score"]),
        "depth_width": max(tuple(DEPTH_WIDTH_CONFIGS), key=lambda x: stage_b_res[f"VAR_DW__{x}"]["val_score"]),
        "epochs": int(max(EPOCH_BUDGETS, key=lambda x: stage_b_res[f"VAR_EP__{x}"]["val_score"])),
        "rebalance_rule": max(REBALANCE_RULES, key=lambda x: stage_b_res[f"VAR_RULE__{x}"]["val_score"]),
    }

    locked_primary = {
        "arch": top_arch_name,
        "W": int(top_arch_entry["W"]),
        "H": int(top_arch_entry["H"]),
        "config": dict(top_arch_entry["config"]),
        "pre2020_val_score": float(top_arch_entry["val_score"]),
        "pre2020_mean_pairwise_auc": float(top_arch_entry["forecast"]["mean_pairwise_auc"]),
        "pre2020_lag0_final": float(top_arch_entry["portfolio"]["lag0"]["final"]),
        "pre2020_mean_0_5d_final": float(top_arch_entry["portfolio"]["mean_0_5d_final"]),
    }

    payload = {
        "metadata": {
            "round": 18,
            "stage": "pre2020_nested_validation",
            "pre2020_cutoff_date": str(b["cal"][i19_end].date()),
            "validation_return_span": f"{b['cal'][i17].date()}..{b['cal'][i19_end].date()}",
            "validation_seeds": list(VAL_SEEDS),
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        },
        "locked_primary": locked_primary,
        "best_W_per_H": {str(k): int(v) for k, v in best_W_for_H.items()},
        "best_factors_screen": best_factors,
        "best_per_arch": best_per_arch,
        "best_per_horizon": best_per_horizon,
        "pre2020_benchmarks": bench_pre2020,
        "grid_wx_h_neural": {
            f"W{W}_H{H}": stage_a_res[f"NN_GRID__W{W}_H{H}"]
            for W in WINDOWS
            for H in HORIZONS
        },
        "grid_wx_h_ridge_endpoint": {
            f"W{W}_H{H}": stage_a_res[f"RIDGE_EP__W{W}_H{H}"]
            for W in WINDOWS
            for H in HORIZONS
        },
        "grid_wx_h_ridge_excursion": {
            f"W{W}_H{H}": stage_a_res[f"RIDGE_EX__W{W}_H{H}"]
            for W in WINDOWS
            for H in HORIZONS
        },
        "arch_horizon_table": {
            f"{arch}__H{H}": stage_b_res[f"ARCH_H__{arch}__H{H}"]
            for arch in NEURAL_ARCHS
            for H in HORIZONS
        },
        "variation_screen_pre2020": {
            k: v for k, v in stage_b_res.items() if k.startswith("VAR_")
        },
    }

    out_path = HERE / "val18.json"
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": "ok",
                "val18_json": str(out_path.name),
                "locked_primary": locked_primary,
                "elapsed_seconds": payload["metadata"]["elapsed_seconds"],
            }
        )
    )


if __name__ == "__main__":
    main()
