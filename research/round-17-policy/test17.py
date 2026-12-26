#!/usr/bin/env python3
"""Round 17 main holdout evaluation (2020-01-02 to 2026-12-23) with 9 seeds and full controls.

Reads locked pre-2020 hyperparameters from val17.json, evaluates all 9 benchmarks,
4 Part-1 rule improvements, 5 primary Part-2 rhythm-free neural policy architectures,
and 2 signal-fed policy-head ablations, writing test17.json and test17.txt.
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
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
    SEEDS,
    core_metrics,
    full_evaluation,
    holm_bonferroni,
    load_btc_bundle,
    resolve_data_root,
    surprise_timing_setup,
)
from policies17 import (
    extract_lagged_weights,
    rollout_q_policy,
    run_policy_walkforward,
)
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

HERE = Path(__file__).resolve().parent
FULL_YEARS = list(range(2015, 2027))

FAMILY_A_RULES = [
    "HYSTERESIS_DEADBAND_JOINT",
    "FRACTIONAL_KELLY_CONVICTION",
    "DRAWDOWN_COOLING_HYBRID",
    "REGIME_FILTERED_TREND_STRESS",
]

FAMILY_B_NEURAL = [
    "DIFF_WEALTH_POLICY",
    "STATEFUL_HYSTERESIS_NET",
    "TDNN_DIRECT_POLICY",
    "COST_AWARE_Q_POLICY",
    "NEAT_TINY_POLICY",
]


def _train_neural_seed(task: tuple[str, str, str, int, dict[str, Any], str]) -> tuple[str, int, dict[str, Any]]:
    label, arch, feat_key, seed, params, data_root_str = task
    b = load_btc_bundle(Path(data_root_str), cut=False)
    res = run_policy_walkforward(
        arch,
        b,
        seed=seed,
        years=FULL_YEARS,
        feature_key=feat_key,
        params=params,
        return_last_model=(seed == 0),
    )
    return label, seed, res


def _score_strategy_job(
    task: tuple[str, list[np.ndarray], np.ndarray, dict[str, Any], float, np.ndarray, np.ndarray, int]
) -> tuple[str, dict[str, Any]]:
    name, W_lags, R, timing_ctx, hold_btc_final, joint_W0, stress_W0, cseed = task
    res = full_evaluation(
        W_lags=W_lags,
        R=R,
        timing_ctx=timing_ctx,
        hold_btc_final=hold_btc_final,
        joint_W0=joint_W0,
        stress_W0=stress_W0,
        chimp_seed=cseed,
        B_chimps=10_000,
        cost=COST,
    )
    return name, res


def summarize_seed_distribution(
    seed_W_lags: dict[int, list[np.ndarray]],
    R: np.ndarray,
    hold_btc_final: float,
    joint_seed_means: list[float] | None = None,
) -> dict[str, Any]:
    finals = []
    mean_laters = []
    max_dds = []
    for s in SEEDS:
        lags_w = seed_W_lags[s]
        m0 = core_metrics(lags_w[0], R, cost=COST, hold_btc_final=hold_btc_final)
        lat = [core_metrics(w, R, cost=COST)["final"] for w in lags_w]
        finals.append(m0["final"])
        mean_laters.append(float(np.mean(lat)))
        max_dds.append(m0["max_dd"])
    out: dict[str, Any] = {
        "n_seeds": len(SEEDS),
        "runs_final": [float(x) for x in finals],
        "runs_mean_later": [float(x) for x in mean_laters],
        "runs_max_dd": [float(x) for x in max_dds],
        "seed_final_min": float(np.min(finals)),
        "seed_final_median": float(np.median(finals)),
        "seed_final_max": float(np.max(finals)),
        "seed_mean_later_min": float(np.min(mean_laters)),
        "seed_mean_later_median": float(np.median(mean_laters)),
        "seed_mean_later_max": float(np.max(mean_laters)),
        "wins_vs_btc_final": int(sum(x > hold_btc_final for x in finals)),
        "wins_vs_btc_mean_later": int(sum(x > hold_btc_final for x in mean_laters)),
    }
    if joint_seed_means is not None and len(joint_seed_means) == len(mean_laters):
        out["wins_vs_joint_run_by_run"] = int(sum(a > b for a, b in zip(mean_laters, joint_seed_means)))
        out["wins_vs_joint_mean"] = int(sum(a > float(np.mean(joint_seed_means)) for a in mean_laters))
    return out


def format_report_table(results: dict[str, Any], order: list[tuple[str, str]]) -> str:
    lines = [
        "Round 17: Bitcoin Holdout Evaluation (2020-01-02 to 2026-12-23, $100,000 start)",
        "=" * 142,
        f"{'Strategy':32s} {'Group':8s} {'End $k':>8s} {'0-5d $k':>8s} {'LogG':>6s} {'Shrp':>5s} {'Calm':>5s} "
        f"{'MaxDD':>7s} {'Trd':>4s} {'Turn':>5s} {'DblB':>5s} {'pSelf':>6s} {'pChmp':>6s} {'pFall':>6s} {'Score':>6s} {'HlmS':>6s}",
        "-" * 142,
    ]
    for grp, name in order:
        if name not in results:
            continue
        r = results[name]
        hlm = r.get("holm_family", {}).get("p_itself")
        hlm_s = f"{hlm:6.3f}" if hlm is not None else "     -"
        lines.append(
            f"{name:32s} {grp:8s} {r['final']/1e3:8.1f} {r['mean_later']/1e3:8.1f} {r['ann_log_growth']:6.3f} "
            f"{r['sharpe']:5.2f} {r['calmar']:5.2f} {r['max_dd']*100:6.1f}% {r['trades']:4d} {r['ann_turnover']:5.1f} "
            f"{r['doublings_vs_btc']:+5.2f} {r['p_itself']:6.4f} {r['p_chimp']:6.4f} {r['p_fall']:6.4f} "
            f"{r['score']:+6.3f} {hlm_s}"
        )
    lines.append("=" * 142)
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 17 Bitcoin 2020-2026 holdout evaluation.")
    parser.add_argument("--data-root", default=None, help="Path to cached raw data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--cache-dir", default="/tmp/r17-cache", help="Temporary directory for bulky model/weight caches (outside git).")
    parser.add_argument("--workers", type=int, default=10, help="Parallel worker processes.")
    parser.add_argument("--check", action="store_true", help="Zero-data startup check.")
    args = parser.parse_args()
    if args.check:
        print(json.dumps({"status": "ok", "mode": "zero-data-check", "script": "test17.py"}))
        return

    t0 = time.time()
    val_path = HERE / "val17.json"
    if not val_path.exists():
        raise FileNotFoundError("val17.json not found. Run val17.py first to lock pre-2020 hyperparameters.")
    val_data = json.loads(val_path.read_text(encoding="utf-8"))
    locked = val_data["locked_params"]

    root = resolve_data_root(args.data_root)
    b = load_btc_bundle(root, cut=False)
    i0, i1 = b["i20"], b["i_end"]
    R = b["R_all"][i0:i1]
    timing_ctx = surprise_timing_setup(b, i0, i1)

    # 1. Compute all 9 benchmarks + 4 Part-1 rule improvements (+ 2 RF companions)
    all_W_lags: dict[str, list[np.ndarray]] = {}
    seed_W_lags: dict[str, dict[int, list[np.ndarray]]] = {}

    # 9 existing benchmarks
    all_W_lags["Always Bitcoin"] = [bench_always_btc(b, i0, i1, lag=1 + d) for d in range(6)]
    all_W_lags["Constant Rebalanced 50/50"] = [bench_const_rebal_50_50(b, i0, i1, lag=1 + d) for d in range(6)]
    all_W_lags["200-Day Moving Average"] = [bench_ma_200(b, i0, i1, lag=1 + d) for d in range(6)]
    all_W_lags["Stop-Loss 1.5x Swing"] = [bench_stop_loss_15x(b, i0, i1, lag=1 + d) for d in range(6)]
    all_W_lags["Adaptive Volatility Targeting"] = [bench_adaptive_vol_target(b, i0, i1, lag=1 + d) for d in range(6)]
    all_W_lags["Learned Rhythm"] = [bench_learned_rhythm(b, i0, i1, lag=1 + d) for d in range(6)]
    all_W_lags["Market Stress & Credit"] = [bench_market_stress(b, i0, i1, lag=1 + d) for d in range(6)]
    all_W_lags["Leading Rhythm+Bubble"] = [bench_leading_rhythm_bubble(b, i0, i1, lag=1 + d, seed="all") for d in range(6)]
    all_W_lags["Joint OR-Alarm Model"] = [bench_joint_or_alarm(b, i0, i1, lag=1 + d, seed="all") for d in range(6)]

    # Per-seed paths for Leading & Joint
    seed_W_lags["Leading Rhythm+Bubble"] = {
        s: [bench_leading_rhythm_bubble(b, i0, i1, lag=1 + d, seed=s) for d in range(6)] for s in SEEDS
    }
    seed_W_lags["Joint OR-Alarm Model"] = {
        s: [bench_joint_or_alarm(b, i0, i1, lag=1 + d, seed=s) for d in range(6)] for s in SEEDS
    }

    hold_btc_final = core_metrics(all_W_lags["Always Bitcoin"][0], R, cost=COST)["final"]
    joint_seed_means = [
        float(np.mean([core_metrics(w, R, cost=COST)["final"] for w in seed_W_lags["Joint OR-Alarm Model"][s]]))
        for s in SEEDS
    ]

    # 4 Part-1 rule improvements using locked pre-2020 parameters
    p_hyst = locked["HYSTERESIS_DEADBAND_JOINT"]
    all_W_lags["HYSTERESIS_DEADBAND_JOINT"] = [
        rule_hysteresis_deadband_joint(b, i0, i1, lag=1 + d, seed="all", **p_hyst) for d in range(6)
    ]
    seed_W_lags["HYSTERESIS_DEADBAND_JOINT"] = {
        s: [rule_hysteresis_deadband_joint(b, i0, i1, lag=1 + d, seed=s, **p_hyst) for d in range(6)] for s in SEEDS
    }

    p_kelly = locked["FRACTIONAL_KELLY_CONVICTION"]
    all_W_lags["FRACTIONAL_KELLY_CONVICTION"] = [
        rule_fractional_kelly_conviction(b, i0, i1, lag=1 + d, seed="all", rhythm_free=False, **p_kelly) for d in range(6)
    ]
    seed_W_lags["FRACTIONAL_KELLY_CONVICTION"] = {
        s: [rule_fractional_kelly_conviction(b, i0, i1, lag=1 + d, seed=s, rhythm_free=False, **p_kelly) for d in range(6)]
        for s in SEEDS
    }

    p_dd = locked["DRAWDOWN_COOLING_HYBRID"]
    all_W_lags["DRAWDOWN_COOLING_HYBRID"] = [
        rule_drawdown_cooling_hybrid(b, i0, i1, lag=1 + d, seed="all", rhythm_free=False, **p_dd) for d in range(6)
    ]
    seed_W_lags["DRAWDOWN_COOLING_HYBRID"] = {
        s: [rule_drawdown_cooling_hybrid(b, i0, i1, lag=1 + d, seed=s, rhythm_free=False, **p_dd) for d in range(6)]
        for s in SEEDS
    }

    p_reg = locked["REGIME_FILTERED_TREND_STRESS"]
    all_W_lags["REGIME_FILTERED_TREND_STRESS"] = [
        rule_regime_filtered_trend_stress(b, i0, i1, lag=1 + d, use_macro_stress=True, **p_reg) for d in range(6)
    ]

    # Secondary rhythm-free companions for Part-1 ablation clarity
    all_W_lags["FRACTIONAL_KELLY_RF"] = [
        rule_fractional_kelly_conviction(b, i0, i1, lag=1 + d, rhythm_free=True, **locked["FRACTIONAL_KELLY_RF"])
        for d in range(6)
    ]
    all_W_lags["DRAWDOWN_COOLING_RF"] = [
        rule_drawdown_cooling_hybrid(b, i0, i1, lag=1 + d, rhythm_free=True, **locked["DRAWDOWN_COOLING_RF"])
        for d in range(6)
    ]

    # 2. Train & evaluate all 5 primary rhythm-free neural policy architectures (9 seeds each)
    #    plus 2 signal-fed policy-head ablations (9 seeds each) in parallel
    neural_specs: list[tuple[str, str, str, dict[str, Any]]] = [
        ("DIFF_WEALTH_POLICY", "DIFF_WEALTH_POLICY", "X_btc", locked["DIFF_WEALTH_POLICY"]),
        ("STATEFUL_HYSTERESIS_NET", "STATEFUL_HYSTERESIS_NET", "X_btc", locked["STATEFUL_HYSTERESIS_NET"]),
        ("TDNN_DIRECT_POLICY", "TDNN_DIRECT_POLICY", "X_seq", locked["TDNN_DIRECT_POLICY"]),
        ("COST_AWARE_Q_POLICY", "COST_AWARE_Q_POLICY", "X_btc", locked["COST_AWARE_Q_POLICY"]),
        ("NEAT_TINY_POLICY", "NEAT_TINY_POLICY", "X_btc", locked["NEAT_TINY_POLICY"]),
        # Controlled signal-fed ablations (same architecture & locked params, fed X_sig!)
        ("DIFF_WEALTH_POLICY_SIGNALS", "DIFF_WEALTH_POLICY", "X_sig", locked["DIFF_WEALTH_POLICY"]),
        ("STATEFUL_HYSTERESIS_SIGNALS", "STATEFUL_HYSTERESIS_NET", "X_sig", locked["STATEFUL_HYSTERESIS_NET"]),
    ]
    tasks = [
        (label, arch, fkey, s, params, str(root))
        for label, arch, fkey, params in neural_specs
        for s in SEEDS
    ]
    print(f"[test17] Training {len(tasks)} causal walk-forward neural policy jobs ({len(neural_specs)} models x 9 seeds)...", flush=True)
    raw_neural: dict[str, dict[int, dict[str, Any]]] = {label: {} for label, _, _, _ in neural_specs}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for label, s, res in ex.map(_train_neural_seed, tasks):
            raw_neural[label][s] = res

    print(f"[test17] Neural policy training complete in {time.time() - t0:.1f}s. Assembling 9-seed ensembles...", flush=True)
    saved_artifacts: dict[str, Any] = {}
    for label, arch, fkey, params in neural_specs:
        seed_W_lags[label] = {}
        ens_lags = []
        for d in range(6):
            lag = 1 + d
            if arch == "COST_AWARE_Q_POLICY":
                q_list = []
                for s in SEEDS:
                    w_s = extract_lagged_weights(raw_neural[label][s]["W_dec"], i0, i1, lag=lag)
                    seed_W_lags[label].setdefault(s, []).append(w_s)
                    q_list.append(raw_neural[label][s]["Q_dec"][i0 - lag : i1 - lag])
                q_ens = np.mean(q_list, axis=0)
                ens_lags.append(rollout_q_policy(q_ens, kappa=params.get("kappa", 0.50)))
            else:
                w_list = []
                for s in SEEDS:
                    w_s = extract_lagged_weights(raw_neural[label][s]["W_dec"], i0, i1, lag=lag)
                    seed_W_lags[label].setdefault(s, []).append(w_s)
                    w_list.append(w_s)
                ens_lags.append(np.mean(w_list, axis=0))
        all_W_lags[label] = ens_lags
        if "last_artifact" in raw_neural[label][0]:
            saved_artifacts[label] = raw_neural[label][0]["last_artifact"]

    # 3. Full statistical scoring (circular shifts >= 21, paired shifts, 10,000 chimps, surprise timing)
    joint_W0 = all_W_lags["Joint OR-Alarm Model"][0]
    stress_W0 = all_W_lags["Market Stress & Credit"][0]
    score_tasks = [
        (name, W_lags, R, timing_ctx, hold_btc_final, joint_W0, stress_W0, idx)
        for idx, (name, W_lags) in enumerate(all_W_lags.items())
    ]
    print(f"[test17] Running full statistical evaluation (1,712 shifts + 10,000 chimps each) for {len(score_tasks)} strategies...", flush=True)
    results: dict[str, Any] = {}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for name, res in ex.map(_score_strategy_job, score_tasks):
            results[name] = res

    # Attach 9-seed distributions
    for name, s_lags in seed_W_lags.items():
        results[name]["seeds"] = summarize_seed_distribution(
            s_lags,
            R,
            hold_btc_final=hold_btc_final,
            joint_seed_means=(joint_seed_means if name != "Joint OR-Alarm Model" else None),
        )

    # 4. Holm-Bonferroni corrections across pre-registered families
    families = {
        "holm_family_A": FAMILY_A_RULES,
        "holm_family_B": FAMILY_B_NEURAL,
        "holm_family_combined": FAMILY_A_RULES + FAMILY_B_NEURAL,
    }
    for fam_key, members in families.items():
        for metric in ("p_itself", "p_chimp", "p_fall", "p_score"):
            adj = holm_bonferroni([results[m][metric] for m in members])
            for m, val in zip(members, adj):
                results[m].setdefault(fam_key, {})[metric] = val
        # Also adjust paired p_vs_joint for Family A
        if fam_key == "holm_family_A":
            adj_j = holm_bonferroni([results[m]["paired"]["vs_joint"]["p_paired_shift"] for m in members])
            for m, val in zip(members, adj_j):
                results[m][fam_key]["p_vs_joint"] = val

    # Convenience alias: `holm_family` points to each member's primary family (A or B)
    for m in FAMILY_A_RULES:
        results[m]["holm_family"] = results[m]["holm_family_A"]
    for m in FAMILY_B_NEURAL:
        results[m]["holm_family"] = results[m]["holm_family_B"]

    # 5. Pre-registered Pass / Beat Verdict Summary
    joint_mean_later = results["Joint OR-Alarm Model"]["mean_later"]
    joint_dd = results["Joint OR-Alarm Model"]["max_dd"]
    verdicts_part1 = {}
    for m in FAMILY_A_RULES:
        r = results[m]
        beats_later = r["mean_later"] > joint_mean_later
        dd_ok = r["max_dd"] >= (joint_dd - 0.05)
        seed_wins = r.get("seeds", {}).get("wins_vs_joint_run_by_run")
        p_j_holm = r["holm_family_A"]["p_vs_joint"]
        passed_beat_joint = bool(
            beats_later and dd_ok and ((seed_wins is not None and seed_wins >= 7) or p_j_holm < 0.05)
        )
        verdicts_part1[m] = {
            "beats_joint_mean_later": beats_later,
            "dd_within_5pp_of_joint": dd_ok,
            "seed_wins_vs_joint": seed_wins,
            "p_vs_joint_holm": p_j_holm,
            "passes_beat_joint_rule": passed_beat_joint,
        }

    verdicts_part2 = {}
    for m in FAMILY_B_NEURAL:
        r = results[m]
        beats_btc_later = r["mean_later"] > hold_btc_final
        sig_self = r["holm_family_B"]["p_itself"] < 0.05
        sig_chimp = r["holm_family_B"]["p_chimp"] < 0.05
        verdicts_part2[m] = {
            "beats_btc_mean_later": beats_btc_later,
            "holm_p_itself": r["holm_family_B"]["p_itself"],
            "holm_p_chimp": r["holm_family_B"]["p_chimp"],
            "passes_btc_standalone": bool(beats_btc_later and sig_self and sig_chimp),
        }

    order = (
        [("Bench", k) for k in (
            "Always Bitcoin",
            "Constant Rebalanced 50/50",
            "200-Day Moving Average",
            "Stop-Loss 1.5x Swing",
            "Adaptive Volatility Targeting",
            "Learned Rhythm",
            "Market Stress & Credit",
            "Leading Rhythm+Bubble",
            "Joint OR-Alarm Model",
        )]
        + [("Rule", k) for k in FAMILY_A_RULES]
        + [("RuleRF", k) for k in ("FRACTIONAL_KELLY_RF", "DRAWDOWN_COOLING_RF")]
        + [("Neural", k) for k in FAMILY_B_NEURAL]
        + [("NeuSig", k) for k in ("DIFF_WEALTH_POLICY_SIGNALS", "STATEFUL_HYSTERESIS_SIGNALS")]
    )
    table_txt = format_report_table(results, order)
    print("\n" + table_txt, flush=True)

    # Save JSON and TXT outputs
    payload = {
        "window": [str(b["cal"][i0].date()), str(b["cal"][i1].date())],
        "sessions": int(i1 - i0),
        "start_capital_usd": 100_000.0,
        "costs": {"BTC": float(COST[0]), "MSCI": float(COST[1]), "TBILL": float(COST[2])},
        "locked_params": locked,
        "strategies": results,
        "verdicts": {"part1_vs_joint": verdicts_part1, "part2_btc_standalone": verdicts_part2},
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    (HERE / "test17.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (HERE / "test17.txt").write_text(table_txt + "\n", encoding="utf-8")

    # Save bulky weights + final artifacts to cache dir (outside repo) for info17.py & controls17.py
    cache_dir = Path(args.cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    with (cache_dir / "test17_cache.pkl").open("wb") as fh:
        pickle.dump(
            {
                "all_W_lags": all_W_lags,
                "saved_artifacts": saved_artifacts,
                "i0": i0,
                "i1": i1,
                "dates": [str(d.date()) for d in b["cal"][i0 : i1 + 1]],
            },
            fh,
        )
    print(f"[test17] Wrote test17.json, test17.txt, and cache to {cache_dir} in {payload['elapsed_seconds']}s.", flush=True)


if __name__ == "__main__":
    main()
