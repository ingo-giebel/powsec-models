#!/usr/bin/env python3
"""Round 17 pre-2020 hyperparameter validation & candidate locking (strictly <= 2019-12-31).

Tunes all Part-1 rule improvement parameters and Part-2 neural policy regularization/risk
parameters exclusively on pre-2020 validation data and writes locked configs to val17.json
before any 2020-2026 holdout scoring runs.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

for _v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

from data17 import (
    COST,
    core_metrics,
    load_btc_bundle,
    resolve_data_root,
    val_score,
)
from policies17 import (
    extract_lagged_weights,
    rollout_q_policy,
    run_policy_walkforward,
)
from rules17 import (
    bench_always_btc,
    bench_joint_or_alarm,
    bench_market_stress,
    rule_drawdown_cooling_hybrid,
    rule_fractional_kelly_conviction,
    rule_hysteresis_deadband_joint,
    rule_regime_filtered_trend_stress,
)

HERE = Path(__file__).resolve().parent
VAL_YEARS_NEURAL = [2015, 2016, 2017, 2018, 2019]
VAL_SEEDS_NEURAL = (0, 1, 2)  # 3 deterministic seeds for pre-2020 hyperparameter sweep


def _eval_neural_cfg(task: tuple[str, str, dict[str, Any], str]) -> tuple[str, dict[str, Any], dict[str, Any]]:
    arch, feat_key, params, data_root_str = task
    b = load_btc_bundle(Path(data_root_str), cut=True)  # cut7 ends 2022-12-30; slice strictly <= 2019-12-31
    i16, i_val_end = b["i16"], b["i20"] - 1
    R_val = b["R_all"][i16:i_val_end]
    hold_val = core_metrics(bench_always_btc(b, i16, i_val_end), R_val, cost=COST)["final"]

    seed_scores = []
    W_seeds_lags = [[] for _ in range(6)]
    Q_seeds_lags = [[] for _ in range(6)]

    for s in VAL_SEEDS_NEURAL:
        res = run_policy_walkforward(arch, b, seed=s, years=VAL_YEARS_NEURAL, feature_key=feat_key, params=params)
        lags_w = [extract_lagged_weights(res["W_dec"], i16, i_val_end, lag=1 + d) for d in range(6)]
        seed_scores.append(val_score(lags_w, R_val, cost=COST))
        for d in range(6):
            W_seeds_lags[d].append(lags_w[d])
            if res["Q_dec"] is not None:
                Q_seeds_lags[d].append(res["Q_dec"][i16 - (1 + d) : i_val_end - (1 + d)])

    # Ensemble validation score
    if arch == "COST_AWARE_Q_POLICY":
        ens_lags = [
            rollout_q_policy(np.mean(Q_seeds_lags[d], axis=0), kappa=params.get("kappa", 0.50))
            for d in range(6)
        ]
    else:
        ens_lags = [np.mean(W_seeds_lags[d], axis=0) for d in range(6)]
    ens_m0 = core_metrics(ens_lags[0], R_val, cost=COST, hold_btc_final=hold_val)
    ens_later = [core_metrics(w, R_val, cost=COST)["final"] for w in ens_lags]
    sc = val_score(ens_lags, R_val, cost=COST)
    info = {
        "params": params,
        "val_score": float(sc),
        "mean_seed_val_score": float(np.mean(seed_scores)),
        "final": ens_m0["final"],
        "mean_later": float(np.mean(ens_later)),
        "ann_log_growth": ens_m0["ann_log_growth"],
        "max_dd": ens_m0["max_dd"],
        "trades": ens_m0["trades"],
        "ann_turnover": ens_m0["ann_turnover"],
    }
    return arch, params, info


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 17 pre-2020 validation and hyperparameter locking.")
    parser.add_argument("--data-root", default=None, help="Path to cached raw data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=10, help="Parallel worker processes.")
    parser.add_argument("--check", action="store_true", help="Zero-data startup check.")
    args = parser.parse_args()
    if args.check:
        print(json.dumps({"status": "ok", "mode": "zero-data-check", "script": "val17.py"}))
        return

    t0 = time.time()
    root = resolve_data_root(args.data_root)
    b = load_btc_bundle(root, cut=False)
    i14, i16, i_val_end = b["i14"], b["i16"], b["i20"] - 1
    assert b["cal"][i_val_end] == b["cal"][b["i20"] - 1]
    assert str(b["cal"][i_val_end].date()) <= "2019-12-31", "Validation window leaked past 2019!"

    R_14 = b["R_all"][i14:i_val_end]
    R_16 = b["R_all"][i16:i_val_end]
    hold_14 = core_metrics(bench_always_btc(b, i14, i_val_end), R_14, cost=COST)
    hold_16 = core_metrics(bench_always_btc(b, i16, i_val_end), R_16, cost=COST)
    joint_16_lags = [bench_joint_or_alarm(b, i16, i_val_end, lag=1 + d, year_causal=True) for d in range(6)]
    joint_16_m = core_metrics(joint_16_lags[0], R_16, cost=COST, hold_btc_final=hold_16["final"])
    stress_16_lags = [bench_market_stress(b, i16, i_val_end, lag=1 + d, use_causal=True) for d in range(6)]
    stress_16_m = core_metrics(stress_16_lags[0], R_16, cost=COST, hold_btc_final=hold_16["final"])

    print(
        f"[val17] Pre-2020 validation windows: 2014..2019 ({i_val_end - i14}d, BTC=${hold_14['final']:,.0f}, DD={hold_14['max_dd']:.1%}) | "
        f"2016..2019 ({i_val_end - i16}d, BTC=${hold_16['final']:,.0f}, Joint=${joint_16_m['final']:,.0f} score={val_score(joint_16_lags, R_16):.3f})",
        flush=True,
    )

    locked: dict[str, Any] = {}
    sweeps: dict[str, list[dict[str, Any]]] = {}

    # 1. HYSTERESIS_DEADBAND_JOINT (2016..2019, strictly year-causal Leading + causal Stress)
    rows = []
    for exit_threshold in (0.25, 0.50):
        for enter_threshold in (0.50, 0.75, 1.00):
            if enter_threshold < exit_threshold:
                continue
            for confirm_out in (1, 2, 3):
                for min_hold in (5, 10, 15, 21):
                    p_cfg = {
                        "exit_threshold": exit_threshold,
                        "enter_threshold": enter_threshold,
                        "confirm_out": confirm_out,
                        "min_hold": min_hold,
                    }
                    lags_w = [
                        rule_hysteresis_deadband_joint(b, i16, i_val_end, lag=1 + d, year_causal=True, **p_cfg)
                        for d in range(6)
                    ]
                    m0 = core_metrics(lags_w[0], R_16, cost=COST, hold_btc_final=hold_16["final"])
                    sc = val_score(lags_w, R_16, cost=COST)
                    rows.append({
                        "params": p_cfg,
                        "val_score": sc,
                        "final": m0["final"],
                        "mean_later": float(np.mean([core_metrics(w, R_16)["final"] for w in lags_w])),
                        "max_dd": m0["max_dd"],
                        "trades": m0["trades"],
                    })
    rows.sort(key=lambda x: -x["val_score"])
    sweeps["HYSTERESIS_DEADBAND_JOINT"] = rows[:10]
    locked["HYSTERESIS_DEADBAND_JOINT"] = rows[0]["params"]
    print("  HYSTERESIS_DEADBAND_JOINT locked:", rows[0]["params"], f"val_score={rows[0]['val_score']:.4f} final=${rows[0]['final']:,.0f} DD={rows[0]['max_dd']:.1%}", flush=True)

    # 2. FRACTIONAL_KELLY_CONVICTION (2016..2019) + FRACTIONAL_KELLY_RF (2014..2019)
    rows = []
    for k_frac in (0.25, 0.50, 0.75, 1.00):
        for gamma in (0.0, 0.5, 1.0):
            for band in (0.10, 0.15, 0.20):
                p_cfg = {"k_frac": k_frac, "gamma": gamma, "band": band}
                lags_w = [
                    rule_fractional_kelly_conviction(b, i16, i_val_end, lag=1 + d, year_causal=True, rhythm_free=False, **p_cfg)
                    for d in range(6)
                ]
                m0 = core_metrics(lags_w[0], R_16, cost=COST, hold_btc_final=hold_16["final"])
                sc = val_score(lags_w, R_16, cost=COST)
                rows.append({
                    "params": p_cfg,
                    "val_score": sc,
                    "final": m0["final"],
                    "mean_later": float(np.mean([core_metrics(w, R_16)["final"] for w in lags_w])),
                    "max_dd": m0["max_dd"],
                    "trades": m0["trades"],
                })
    rows.sort(key=lambda x: -x["val_score"])
    sweeps["FRACTIONAL_KELLY_CONVICTION"] = rows[:10]
    locked["FRACTIONAL_KELLY_CONVICTION"] = rows[0]["params"]
    print("  FRACTIONAL_KELLY_CONVICTION locked:", rows[0]["params"], f"val_score={rows[0]['val_score']:.4f} final=${rows[0]['final']:,.0f} DD={rows[0]['max_dd']:.1%}", flush=True)

    rows_rf = []
    for k_frac in (0.25, 0.50, 0.75, 1.00):
        for band in (0.10, 0.15, 0.20):
            p_cfg = {"k_frac": k_frac, "gamma": 0.5, "band": band}
            lags_w = [
                rule_fractional_kelly_conviction(b, i14, i_val_end, lag=1 + d, year_causal=True, rhythm_free=True, **p_cfg)
                for d in range(6)
            ]
            m0 = core_metrics(lags_w[0], R_14, cost=COST, hold_btc_final=hold_14["final"])
            sc = val_score(lags_w, R_14, cost=COST)
            rows_rf.append({"params": p_cfg, "val_score": sc, "final": m0["final"], "max_dd": m0["max_dd"], "trades": m0["trades"]})
    rows_rf.sort(key=lambda x: -x["val_score"])
    locked["FRACTIONAL_KELLY_RF"] = rows_rf[0]["params"]

    # 3. DRAWDOWN_COOLING_HYBRID (2016..2019) + DRAWDOWN_COOLING_RF (2014..2019)
    rows = []
    for dd_mult in (1.5, 2.0, 2.5):
        for ladder_days in (5, 10, 15):
            p_cfg = {"dd_mult": dd_mult, "ladder_days": ladder_days}
            lags_w = [
                rule_drawdown_cooling_hybrid(b, i16, i_val_end, lag=1 + d, year_causal=True, rhythm_free=False, **p_cfg)
                for d in range(6)
            ]
            m0 = core_metrics(lags_w[0], R_16, cost=COST, hold_btc_final=hold_16["final"])
            sc = val_score(lags_w, R_16, cost=COST)
            rows.append({
                "params": p_cfg,
                "val_score": sc,
                "final": m0["final"],
                "mean_later": float(np.mean([core_metrics(w, R_16)["final"] for w in lags_w])),
                "max_dd": m0["max_dd"],
                "trades": m0["trades"],
            })
    rows.sort(key=lambda x: -x["val_score"])
    sweeps["DRAWDOWN_COOLING_HYBRID"] = rows
    locked["DRAWDOWN_COOLING_HYBRID"] = rows[0]["params"]
    print("  DRAWDOWN_COOLING_HYBRID locked:", rows[0]["params"], f"val_score={rows[0]['val_score']:.4f} final=${rows[0]['final']:,.0f} DD={rows[0]['max_dd']:.1%}", flush=True)

    rows_rf = []
    for dd_mult in (1.5, 2.0, 2.5):
        for ladder_days in (5, 10, 15):
            p_cfg = {"dd_mult": dd_mult, "ladder_days": ladder_days}
            lags_w = [
                rule_drawdown_cooling_hybrid(b, i14, i_val_end, lag=1 + d, year_causal=True, rhythm_free=True, **p_cfg)
                for d in range(6)
            ]
            m0 = core_metrics(lags_w[0], R_14, cost=COST, hold_btc_final=hold_14["final"])
            sc = val_score(lags_w, R_14, cost=COST)
            rows_rf.append({"params": p_cfg, "val_score": sc, "final": m0["final"], "max_dd": m0["max_dd"], "trades": m0["trades"]})
    rows_rf.sort(key=lambda x: -x["val_score"])
    locked["DRAWDOWN_COOLING_RF"] = rows_rf[0]["params"]

    # 4. REGIME_FILTERED_TREND_STRESS (100% rhythm-free, tuned strictly on 2014..2019!)
    rows = []
    for trend_enter in (0.0, 0.25, 0.50):
        for trend_exit in (-0.50, -0.25, 0.0):
            if trend_enter < trend_exit:
                continue
            for stress_cut in (-0.5, 0.0, 0.5):
                for vol_cut in (0.25, 0.50, 0.75):
                    p_cfg = {
                        "trend_enter": trend_enter,
                        "trend_exit": trend_exit,
                        "stress_cut": stress_cut,
                        "vol_cut": vol_cut,
                        "band": 0.15,
                    }
                    lags_w = [
                        rule_regime_filtered_trend_stress(b, i14, i_val_end, lag=1 + d, use_macro_stress=True, **p_cfg)
                        for d in range(6)
                    ]
                    m0 = core_metrics(lags_w[0], R_14, cost=COST, hold_btc_final=hold_14["final"])
                    sc = val_score(lags_w, R_14, cost=COST)
                    rows.append({
                        "params": p_cfg,
                        "val_score": sc,
                        "final": m0["final"],
                        "mean_later": float(np.mean([core_metrics(w, R_14)["final"] for w in lags_w])),
                        "max_dd": m0["max_dd"],
                        "trades": m0["trades"],
                    })
    rows.sort(key=lambda x: -x["val_score"])
    sweeps["REGIME_FILTERED_TREND_STRESS"] = rows[:10]
    locked["REGIME_FILTERED_TREND_STRESS"] = rows[0]["params"]
    print("  REGIME_FILTERED_TREND_STRESS locked:", rows[0]["params"], f"val_score={rows[0]['val_score']:.4f} final=${rows[0]['final']:,.0f} DD={rows[0]['max_dd']:.1%}", flush=True)

    # 5. Part 2 — Neural Policy Hyperparameter Validation (strictly <= 2019-12-31 across 3 seeds)
    neural_grids: dict[str, list[dict[str, Any]]] = {
        "DIFF_WEALTH_POLICY": [
            {"lam_dd": ld, "lam_down": lw, "tau": tau}
            for ld in (0.5, 1.5, 3.0)
            for lw in (1.0, 2.5)
            for tau in (0.7, 1.0)
        ],
        "STATEFUL_HYSTERESIS_NET": [
            {"lam_dd": ld, "lam_down": lw, "tau": tau}
            for ld in (0.5, 1.5, 3.0)
            for lw in (1.0, 2.5)
            for tau in (0.7, 1.0)
        ],
        "TDNN_DIRECT_POLICY": [
            {"lam_dd": ld, "lam_down": lw, "tau": tau}
            for ld in (0.5, 1.5, 3.0)
            for lw in (1.0, 2.5)
            for tau in (1.0,)
        ],
        "COST_AWARE_Q_POLICY": [
            {"gamma": g, "kappa": k, "lam_down": lw}
            for g in (0.85, 0.92, 0.96)
            for k in (0.25, 0.50, 1.00)
            for lw in (1.0,)
        ],
        "NEAT_TINY_POLICY": [
            {"lam_dd": ld, "edge_pen": ep, "tau": tau}
            for ld in (0.5, 1.0, 2.0)
            for ep in (0.005,)
            for tau in (0.7, 1.0)
        ],
    }

    tasks = []
    for arch, cfgs in neural_grids.items():
        for cfg in cfgs:
            tasks.append((arch, "X_btc", cfg, str(root)))

    print(f"[val17] Running {len(tasks)} neural pre-2020 validation jobs across {args.workers} workers...", flush=True)
    by_arch: dict[str, list[dict[str, Any]]] = {a: [] for a in neural_grids}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for arch, cfg, info in ex.map(_eval_neural_cfg, tasks):
            by_arch[arch].append(info)

    for arch, res_list in by_arch.items():
        res_list.sort(key=lambda x: -x["val_score"])
        sweeps[arch] = res_list
        locked[arch] = res_list[0]["params"]
        best = res_list[0]
        print(
            f"  {arch:26s} locked: {best['params']} val_score={best['val_score']:.4f} "
            f"final=${best['final']:,.0f} DD={best['max_dd']:.1%} trades={best['trades']}",
            flush=True,
        )

    out = {
        "validation_windows": {
            "rhythm_free": [str(b["cal"][i14].date()), str(b["cal"][i_val_end].date())],
            "forecast_aligned": [str(b["cal"][i16].date()), str(b["cal"][i_val_end].date())],
        },
        "baselines_pre2020": {
            "HOLD_BTC_2014_2019": hold_14,
            "HOLD_BTC_2016_2019": hold_16,
            "JOINT_OR_ALARM_2016_2019": joint_16_m | {"val_score": val_score(joint_16_lags, R_16)},
            "MARKET_STRESS_2016_2019": stress_16_m | {"val_score": val_score(stress_16_lags, R_16)},
        },
        "locked_params": locked,
        "sweeps": sweeps,
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    dest = HERE / "val17.json"
    dest.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"[val17] Wrote locked hyperparameters to {dest} in {out['elapsed_seconds']}s.", flush=True)


if __name__ == "__main__":
    main()
