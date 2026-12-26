#!/usr/bin/env python3
"""Round 18 out-of-sample holdout evaluation (2020-01-02 to 2026-12-23).

Reads strictly pre-2020 locked configurations from val18.json and evaluates:
  1. All 9 neural network architectures (9 deterministic seeds 0..8 each),
     linear RIDGE_RELATIVE, and 6 static/prior-round comparators across 0..5d
     execution delays and 0x/1x/2.5x/5x fee stress via the unified step-local ledger.
  2. Complete 7 x 6 = 42 (W x H) holdout grid for locked primary neural architecture
     and linear RIDGE_RELATIVE on both Endpoint (A) and Path Excursion (B) targets.
  3. Bounded 6-test primary Holm-Bonferroni hypothesis family accounting for H-day
     overlap via paired block bootstrap, overlap-guarded circular shifts, and
     10,000 trade-matched random chimpanzees.

Writes test18.json and test18.txt. Supports --check zero-data startup verification.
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
    FEE_MULTIPLIERS,
    HORIZONS,
    SEEDS,
    WINDOWS,
    build_horizon_targets,
    build_tier_channels,
    build_window_representations,
    chimp_benchmark,
    circular_shift_distribution,
    forecast_skill_metrics,
    get_asset_price_matrix,
    holm_bonferroni,
    load_round18_bundle,
    paired_block_bootstrap_auc,
    portfolio_metrics,
    preprocess_channels,
    pval_ge,
    resolve_data_root,
)
from models18 import (
    DIRECT_POLICY_ARCHS,
    NEURAL_ARCHS,
    build_benchmark_allocation,
    translate_signals_to_weights,
    walkforward_predict,
)

HERE = Path(__file__).resolve().parent
HOLDOUT_PRED_YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
GRID_SEEDS = (0, 1, 2)

_TEST_CTX: dict[str, Any] = {}


def _init_test_worker(data_root_str: str) -> None:
    global _TEST_CTX
    b = load_round18_bundle(Path(data_root_str), cut=False)
    px_close, _ = get_asset_price_matrix(b, price_rep="close", crypto_leg="btc")
    S_t2, _ = build_tier_channels(b, tier="tier2", price_rep="close", crypto_leg="btc")
    S_t2_norm = preprocess_channels(S_t2, mode="vol_norm")
    win_reps = {W: build_window_representations(S_t2_norm, W) for W in WINDOWS}
    targets = {H: build_horizon_targets(px_close, H) for H in HORIZONS}
    _TEST_CTX = {
        "bundle": b,
        "px_close": px_close,
        "win_reps": win_reps,
        "targets": targets,
    }


def _get_rep_and_target(ctx: dict[str, Any], W: int, H: int, cfg: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    tier = str(cfg.get("tier", "tier2"))
    prep = str(cfg.get("price_rep", "close"))
    pnorm = str(cfg.get("preprocess", "vol_norm"))
    if tier == "tier2" and prep == "close" and pnorm == "vol_norm":
        return ctx["win_reps"][W], ctx["targets"][H]
    b = ctx["bundle"]
    px_m, _ = get_asset_price_matrix(b, price_rep=prep, crypto_leg="btc")
    S_raw, _ = build_tier_channels(b, tier=tier, price_rep=prep, crypto_leg="btc")
    S_p = preprocess_channels(S_raw, mode=pnorm)
    return build_window_representations(S_p, W), build_horizon_targets(px_m, H)


def _train_single_seed_job(task: dict[str, Any]) -> tuple[str, int, np.ndarray]:
    ctx = _TEST_CTX
    win_rep, tgt = _get_rep_and_target(ctx, int(task["W"]), int(task["H"]), task["config"])
    wf = walkforward_predict(
        task["arch"],
        ctx["bundle"]["cal"],
        win_rep,
        tgt,
        eval_years=HOLDOUT_PRED_YEARS,
        seed=int(task["seed"]),
        config=task["config"],
    )
    return task["key"], int(task["seed"]), wf["P_pred"]


def _evaluate_strategy_full(
    name: str,
    W_lags: list[np.ndarray],
    rm_lags: list[np.ndarray],
    R_hold: np.ndarray,
    hold_btc_final: float,
    H_guard: int,
    chimp_seed: int,
    run_permutations: bool = True,
) -> dict[str, Any]:
    m_lags = [
        portfolio_metrics(Wl, R_hold, cost=COST, rebal_mask=rml, hold_btc_final=hold_btc_final)
        for Wl, rml in zip(W_lags, rm_lags)
    ]
    m0 = m_lags[0]
    delay_finals = [float(m["final"]) for m in m_lags]
    delay_ann_g = [float(m["ann_log_growth"]) for m in m_lags]

    fee_stress = {}
    for mult in FEE_MULTIPLIERS:
        fm = portfolio_metrics(W_lags[0], R_hold, cost=COST * mult, rebal_mask=rm_lags[0])
        fee_stress[f"{mult:.1f}x"] = {
            "final": float(fm["final"]),
            "cagr": float(fm["cagr"]),
            "sharpe": float(fm["sharpe"]),
            "max_dd": float(fm["max_dd"]),
        }

    out: dict[str, Any] = {
        **m0,
        "delay_finals": delay_finals,
        "mean_0_5d_final": float(np.mean(delay_finals)),
        "geom_mean_0_5d_final": float(np.exp(np.mean(np.log(np.maximum(delay_finals, 1e-9))))),
        "mean_0_5d_ann_log_growth": float(np.mean(delay_ann_g)),
        "lag5_vs_lag0_ratio": float(delay_finals[-1] / max(delay_finals[0], 1e-9)),
        "fee_stress": fee_stress,
    }

    if run_permutations:
        guard = max(21, int(H_guard))
        sh_finals, sh_dds = circular_shift_distribution(
            W_lags[0], R_hold, cost=COST, rebal_mask=rm_lags[0], guard=guard
        )
        log2_obs = float(np.log2(max(m0["final"], 1e-9)))
        log2_sh = np.log2(np.maximum(sh_finals, 1e-9))
        p_shift = pval_ge(log2_sh, log2_obs)
        p_dd_shift = pval_ge(sh_dds, m0["max_dd"])

        is_frac = not bool(np.all((W_lags[0] < 1e-6) | (W_lags[0] > 1.0 - 1e-6)))
        ch_finals = chimp_benchmark(
            m0["trades"], R_hold, seed=chimp_seed, B=10_000, cost=COST, fractional=is_frac
        )
        log2_ch = np.log2(np.maximum(ch_finals, 1e-9))
        p_chimp = pval_ge(log2_ch, log2_obs)

        out.update({
            "shift_guard_days": guard,
            "p_shift": p_shift,
            "p_dd_shift": p_dd_shift,
            "shift_median_final": float(np.median(sh_finals)),
            "doublings_vs_shift": float(log2_obs - np.mean(log2_sh)),
            "p_chimp": p_chimp,
            "beats_chimps_frac": float(np.mean(log2_ch < log2_obs)),
            "chimp_median_final": float(np.median(ch_finals)),
            "doublings_vs_chimp": float(log2_obs - np.median(log2_ch)),
        })

    _ = name
    return out


def _paired_delay_shift_test(
    W_lags_a: list[np.ndarray],
    rm_lags_a: list[np.ndarray],
    W_lags_b: list[np.ndarray],
    rm_lags_b: list[np.ndarray],
    R_hold: np.ndarray,
    guard: int,
) -> dict[str, float]:
    """Paired overlap-guarded circular-shift test on 0..5d mean net log2 wealth."""
    T = len(R_hold)
    g = min(max(int(guard), 21), max(21, T // 3))
    offs = np.arange(g, max(g + 1, T - g + 1))
    idx_mat = (np.arange(T)[None, :] - offs[:, None]) % T

    obs_a, obs_b = [], []
    null_a = np.zeros(len(offs), dtype=np.float64)
    null_b = np.zeros(len(offs), dtype=np.float64)

    from data18 import wealth_ledger_batch_terminal

    for Wa, rma, Wb, rmb in zip(W_lags_a, rm_lags_a, W_lags_b, rm_lags_b):
        ma = portfolio_metrics(Wa, R_hold, cost=COST, rebal_mask=rma)
        mb = portfolio_metrics(Wb, R_hold, cost=COST, rebal_mask=rmb)
        obs_a.append(np.log2(max(ma["final"], 1e-9)))
        obs_b.append(np.log2(max(mb["final"], 1e-9)))

        fa, _ = wealth_ledger_batch_terminal(
            Wa[idx_mat], R_hold, cost=COST, rebal_mask_batch=(rma[idx_mat] if rma is not None else None)
        )
        fb, _ = wealth_ledger_batch_terminal(
            Wb[idx_mat], R_hold, cost=COST, rebal_mask_batch=(rmb[idx_mat] if rmb is not None else None)
        )
        null_a += np.log2(np.maximum(fa, 1e-9)) / len(W_lags_a)
        null_b += np.log2(np.maximum(fb, 1e-9)) / len(W_lags_b)

    mean_a = float(np.mean(obs_a))
    mean_b = float(np.mean(obs_b))
    obs_diff = mean_a - mean_b
    null_diff = null_a - null_b
    # Center shifted null at 0 under exchangeability of timing alignment
    null_centered = null_diff - float(np.mean(null_diff))
    p_val = pval_ge(null_centered, obs_diff)
    return {
        "mean_log2_a": mean_a,
        "mean_log2_b": mean_b,
        "doublings_diff_0_5d": obs_diff,
        "p_paired_shift": p_val,
    }


def _format_summary_text(payload: dict[str, Any]) -> str:
    lp = payload["locked_primary"]
    lines = [
        "ROUND 18 OUT-OF-SAMPLE HOLDOUT SUMMARY (2020-01-02 TO 2026-12-23)",
        "=" * 108,
        (
            f"Locked Pre-2020 Primary NN: {lp['arch']} (W*={lp['W']}d, H*={lp['H']}d, "
            f"pre-2020 ValScore={lp['pre2020_val_score']:.4f}, pre-2020 AUC={lp['pre2020_mean_pairwise_auc']:.4f})"
        ),
        "Ledger: Unified Step-Local Prefix-Invariant Self-Financing Simplex Engine ($100,000 start, COST=[20, 5, 2] bps)",
        "",
        "1. ARCHITECTURES AND BENCHMARKS ON 2020-2026 HOLDOUT (9-SEED ENSEMBLES FOR NEURAL MODELS)",
        "-" * 108,
        f"{'Model / Comparator':<28} {'(W,H)':<10} {'AUC_3p':>7} {'AUC_Ex':>7} {'Lag0($)':>12} {'0-5dMean($)':>12} {'Sharpe':>7} {'MaxDD':>8} {'Turn':>6} {'5xFee($)':>11}",
        "-" * 108,
    ]

    order = [
        *NEURAL_ARCHS,
        "RIDGE_RELATIVE_LOCKED",
        "RIDGE_RELATIVE_MATCHED_WH",
        "BUY_HOLD_BTC",
        "BUY_HOLD_MSCI",
        "BUY_HOLD_TBILL",
        "SIXTY_FORTY",
        "EQUAL_WEIGHT",
        "JOINT_OR_ALARM",
    ]
    models_tbl = payload["models_holdout"]
    for name in order:
        if name not in models_tbl:
            continue
        row = models_tbl[name]
        wh = f"{row['W']},{row['H']}" if row.get("W") else "static"
        fsk = row.get("forecast", {})
        auc3 = f"{fsk['mean_pairwise_auc']:.3f}" if "mean_pairwise_auc" in fsk else "  n/a "
        auce = f"{fsk['mean_excursion_auc']:.3f}" if "mean_excursion_auc" in fsk else "  n/a "
        p = row["portfolio"]
        f5x = p["fee_stress"]["5.0x"]["final"]
        lines.append(
            f"{name:<28} {wh:<10} {auc3:>7} {auce:>7} {p['final']:>12,.0f} {p['mean_0_5d_final']:>12,.0f} "
            f"{p['sharpe']:>7.2f} {100.0 * p['max_dd']:>7.1f}% {p['ann_turnover']:>5.2f}x {f5x:>11,.0f}"
        )

    lines.extend([
        "",
        "2. BOUNDED PRIMARY HOLM-BONFERRONI HYPOTHESIS FAMILY (6 PRE-REGISTERED TESTS, ALPHA = 0.05)",
        "-" * 108,
        f"{'ID':<4} {'Hypothesis Description':<62} {'Stat / Diff':>14} {'p_raw':>9} {'p_Holm':>9} {'Pass':>6}",
        "-" * 108,
    ])
    for t in payload["primary_hypothesis_family"]["tests"]:
        lines.append(
            f"{t['id']:<4} {t['description'][:62]:<62} {t['effect_summary']:>14} "
            f"{t['p_raw']:>9.4f} {t['p_holm']:>9.4f} {str(t['passed']):>6}"
        )
    lines.append(
        f"Primary Tests Passed: {payload['primary_hypothesis_family']['passed_count']} / "
        f"{payload['primary_hypothesis_family']['total_tests']}"
    )

    lines.extend([
        "",
        "3. INPUT WINDOW W x FORECAST HORIZON H HOLDOUT MATRIX (LOCKED PRIMARY NN: MEAN 3-PAIR AUC / 0-5D WEALTH $k)",
        "-" * 108,
        f"{'W \\ H':<8}" + "".join(f"{('H=' + str(H) + 'd'):>16}" for H in HORIZONS),
        "-" * 108,
    ])
    grid_nn = payload["grid_wx_h_holdout_neural"]
    for W in WINDOWS:
        cells = []
        for H in HORIZONS:
            c = grid_nn[f"W{W}_H{H}"]
            auc_v = c["forecast"]["mean_pairwise_auc"]
            wf_v = c["portfolio"]["mean_0_5d_final"] / 1000.0
            cells.append(f"{auc_v:.3f}/${wf_v:6.0f}k")
        lines.append(f"{('W=' + str(W) + 'd'):<8}" + "".join(f"{s:>16}" for s in cells))

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 18 2020-2026 holdout evaluation.")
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
                    "holdout_span": "2020-01-02..2026-12-23",
                    "seeds": list(SEEDS),
                    "primary_holm_tests": 6,
                }
            )
        )
        return

    t0 = time.perf_counter()
    val_path = HERE / "val18.json"
    if not val_path.exists():
        raise FileNotFoundError("val18.json not found. Run val18.py first to lock pre-2020 selections.")
    val_data = json.loads(val_path.read_text(encoding="utf-8"))
    locked_primary = val_data["locked_primary"]
    best_per_arch = val_data["best_per_arch"]

    root = resolve_data_root(args.data_root)
    b = load_round18_bundle(root, cut=False)
    i0, i1 = b["i20"], b["i_end"]
    R_hold = b["R_close"][i0:i1]
    px_close, _ = get_asset_price_matrix(b, price_rep="close", crypto_leg="btc")
    targets_all = {H: build_horizon_targets(px_close, H) for H in HORIZONS}

    eval_mask_hold = np.zeros(b["n"], dtype=bool)
    eval_mask_hold[i0:i1] = True

    # 1. Static & prior-round benchmark comparators
    bench_names = (
        "BUY_HOLD_BTC",
        "BUY_HOLD_MSCI",
        "BUY_HOLD_TBILL",
        "SIXTY_FORTY",
        "EQUAL_WEIGHT",
        "JOINT_OR_ALARM",
    )
    bench_W_lags: dict[str, tuple[list[np.ndarray], list[np.ndarray]]] = {}
    for bname in bench_names:
        wls, rmls = [], []
        for d in range(6):
            wl, rml = build_benchmark_allocation(bname, b, i0, i1, lag=1 + d)
            wls.append(wl)
            rmls.append(rml)
        bench_W_lags[bname] = (wls, rmls)

    hold_btc_final = portfolio_metrics(
        bench_W_lags["BUY_HOLD_BTC"][0][0],
        R_hold,
        cost=COST,
        rebal_mask=bench_W_lags["BUY_HOLD_BTC"][1][0],
    )["final"]

    # 2. Schedule parallel walk-forward jobs:
    #    - 9 NN architectures x 9 seeds at each architecture's pre-2020 locked (W, H)
    #    - Locked primary architecture across all 42 (W, H) cells (3 seeds; 9 seeds at W*, H*)
    #    - Linear RIDGE_RELATIVE across all 42 (W, H) cells (endpoint + excursion)
    jobs: list[dict[str, Any]] = []
    for arch in NEURAL_ARCHS:
        entry = best_per_arch[arch]
        for s in SEEDS:
            jobs.append({
                "key": f"ARCH9__{arch}",
                "arch": arch,
                "W": int(entry["W"]),
                "H": int(entry["H"]),
                "seed": int(s),
                "config": entry["config"],
            })

    p_arch = locked_primary["arch"]
    p_cfg = locked_primary["config"]
    for W in WINDOWS:
        for H in HORIZONS:
            for s in GRID_SEEDS:
                jobs.append({
                    "key": f"GRID_NN__W{W}_H{H}",
                    "arch": p_arch,
                    "W": W,
                    "H": H,
                    "seed": int(s),
                    "config": p_cfg,
                })
            jobs.append({
                "key": f"GRID_RIDGE_EP__W{W}_H{H}",
                "arch": "RIDGE_RELATIVE",
                "W": W,
                "H": H,
                "seed": 0,
                "config": {**p_cfg, "target_mode": "endpoint"},
            })
            jobs.append({
                "key": f"GRID_RIDGE_EX__W{W}_H{H}",
                "arch": "RIDGE_RELATIVE",
                "W": W,
                "H": H,
                "seed": 0,
                "config": {**p_cfg, "target_mode": "excursion"},
            })

    preds_by_key: dict[str, dict[int, np.ndarray]] = {}
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_test_worker, initargs=(str(root),)) as ex:
        for key, seed, p_arr in ex.map(_train_single_seed_job, jobs):
            preds_by_key.setdefault(key, {})[seed] = p_arr

    # 3. Evaluate all 9 Neural Architectures (9 seeds each) + Ridge + Static/Prior Benchmarks
    models_holdout: dict[str, Any] = {}
    model_lags_store: dict[str, tuple[list[np.ndarray], list[np.ndarray]]] = {}

    for idx_a, arch in enumerate(NEURAL_ARCHS):
        entry = best_per_arch[arch]
        W_a, H_a = int(entry["W"]), int(entry["H"])
        rule_a = str(entry["config"].get("rebalance_rule", "conviction_hysteresis"))
        direct_a = arch in DIRECT_POLICY_ARCHS

        seed_map = preds_by_key[f"ARCH9__{arch}"]
        P_ens = np.nanmean(np.stack([seed_map[s] for s in SEEDS], axis=0), axis=0)
        f_ens = forecast_skill_metrics(P_ens, targets_all[H_a], eval_mask_hold)

        W_lags_ens, rm_lags_ens = [], []
        for d in range(6):
            wl, rml = translate_signals_to_weights(
                P_ens, i0, i1, H=H_a, lag=1 + d, rule=rule_a, direct_policy=direct_a
            )
            W_lags_ens.append(wl)
            rm_lags_ens.append(rml)
        model_lags_store[arch] = (W_lags_ens, rm_lags_ens)

        port_ens = _evaluate_strategy_full(
            arch, W_lags_ens, rm_lags_ens, R_hold, hold_btc_final, H_guard=H_a, chimp_seed=idx_a, run_permutations=True
        )

        # Per-seed wealth distribution across 9 seeds
        seed_lag0_finals = []
        seed_0_5d_means = []
        for s in SEEDS:
            ps = seed_map[s]
            s_d_finals = []
            for d in range(6):
                w_s, rm_s = translate_signals_to_weights(
                    ps, i0, i1, H=H_a, lag=1 + d, rule=rule_a, direct_policy=direct_a
                )
                s_d_finals.append(
                    portfolio_metrics(w_s, R_hold, cost=COST, rebal_mask=rm_s)["final"]
                )
            seed_lag0_finals.append(float(s_d_finals[0]))
            seed_0_5d_means.append(float(np.mean(s_d_finals)))

        models_holdout[arch] = {
            "arch": arch,
            "W": W_a,
            "H": H_a,
            "config": entry["config"],
            "forecast": f_ens,
            "portfolio": port_ens,
            "seeds": {
                "count": len(SEEDS),
                "lag0_finals": seed_lag0_finals,
                "mean_0_5d_finals": seed_0_5d_means,
                "lag0_median": float(np.median(seed_lag0_finals)),
                "lag0_min": float(np.min(seed_lag0_finals)),
                "lag0_max": float(np.max(seed_lag0_finals)),
                "seeds_beating_btc_lag0": int(sum(x > hold_btc_final for x in seed_lag0_finals)),
                "seeds_beating_btc_0_5d": int(sum(x > hold_btc_final for x in seed_0_5d_means)),
            },
        }

    # Evaluate RIDGE_RELATIVE at its own locked (W, H) AND at primary NN's (W*, H*)
    for r_label, r_W, r_H, r_cfg in (
        (
            "RIDGE_RELATIVE_LOCKED",
            int(best_per_arch["RIDGE_RELATIVE"]["W"]),
            int(best_per_arch["RIDGE_RELATIVE"]["H"]),
            best_per_arch["RIDGE_RELATIVE"]["config"],
        ),
        (
            "RIDGE_RELATIVE_MATCHED_WH",
            int(locked_primary["W"]),
            int(locked_primary["H"]),
            locked_primary["config"],
        ),
    ):
        P_r = preds_by_key[f"GRID_RIDGE_EP__W{r_W}_H{r_H}"][0]
        f_r = forecast_skill_metrics(P_r, targets_all[r_H], eval_mask_hold)
        rule_r = str(r_cfg.get("rebalance_rule", "conviction_hysteresis"))
        wls_r, rmls_r = [], []
        for d in range(6):
            wl, rml = translate_signals_to_weights(P_r, i0, i1, H=r_H, lag=1 + d, rule=rule_r, direct_policy=False)
            wls_r.append(wl)
            rmls_r.append(rml)
        model_lags_store[r_label] = (wls_r, rmls_r)
        port_r = _evaluate_strategy_full(
            r_label, wls_r, rmls_r, R_hold, hold_btc_final, H_guard=r_H, chimp_seed=50 + r_H, run_permutations=True
        )
        models_holdout[r_label] = {
            "arch": "RIDGE_RELATIVE",
            "W": r_W,
            "H": r_H,
            "config": r_cfg,
            "forecast": f_r,
            "portfolio": port_r,
        }

    for idx_b, bname in enumerate(bench_names):
        wls_b, rmls_b = bench_W_lags[bname]
        model_lags_store[bname] = (wls_b, rmls_b)
        run_perm = bname == "JOINT_OR_ALARM"
        port_b = _evaluate_strategy_full(
            bname, wls_b, rmls_b, R_hold, hold_btc_final, H_guard=21, chimp_seed=80 + idx_b, run_permutations=run_perm
        )
        models_holdout[bname] = {
            "arch": bname,
            "W": None,
            "H": None,
            "portfolio": port_b,
        }

    # 4. Complete 7 x 6 = 42 (W x H) Holdout Grids
    grid_nn_holdout: dict[str, Any] = {}
    grid_ridge_ep_holdout: dict[str, Any] = {}
    grid_ridge_ex_holdout: dict[str, Any] = {}
    rule_p = str(p_cfg.get("rebalance_rule", "conviction_hysteresis"))
    direct_p = p_arch in DIRECT_POLICY_ARCHS

    for W in WINDOWS:
        for H in HORIZONS:
            cell = f"W{W}_H{H}"
            if W == int(locked_primary["W"]) and H == int(locked_primary["H"]):
                P_cell = np.nanmean(
                    np.stack([preds_by_key[f"ARCH9__{p_arch}"][s] for s in SEEDS], axis=0), axis=0
                )
            else:
                s_map = preds_by_key[f"GRID_NN__{cell}"]
                P_cell = np.nanmean(np.stack([s_map[s] for s in GRID_SEEDS], axis=0), axis=0)

            f_c = forecast_skill_metrics(P_cell, targets_all[H], eval_mask_hold)
            wls_c, rmls_c = [], []
            for d in range(6):
                wl, rml = translate_signals_to_weights(P_cell, i0, i1, H=H, lag=1 + d, rule=rule_p, direct_policy=direct_p)
                wls_c.append(wl)
                rmls_c.append(rml)
            port_c = _evaluate_strategy_full(
                f"GRID_{cell}", wls_c, rmls_c, R_hold, hold_btc_final, H_guard=H, chimp_seed=0, run_permutations=False
            )
            grid_nn_holdout[cell] = {"W": W, "H": H, "arch": p_arch, "forecast": f_c, "portfolio": port_c}

            for r_mode, g_key, dest in (
                ("endpoint", f"GRID_RIDGE_EP__{cell}", grid_ridge_ep_holdout),
                ("excursion", f"GRID_RIDGE_EX__{cell}", grid_ridge_ex_holdout),
            ):
                P_rc = preds_by_key[g_key][0]
                f_rc = forecast_skill_metrics(P_rc, targets_all[H], eval_mask_hold)
                wls_rc, rmls_rc = [], []
                for d in range(6):
                    wl, rml = translate_signals_to_weights(P_rc, i0, i1, H=H, lag=1 + d, rule=rule_p, direct_policy=False)
                    wls_rc.append(wl)
                    rmls_rc.append(rml)
                port_rc = _evaluate_strategy_full(
                    g_key, wls_rc, rmls_rc, R_hold, hold_btc_final, H_guard=H, chimp_seed=0, run_permutations=False
                )
                dest[cell] = {"W": W, "H": H, "target_mode": r_mode, "forecast": f_rc, "portfolio": port_rc}

    # 5. Pre-Registered 6-Test Primary Holm-Bonferroni Family (Section 5 of PLAN.txt)
    W_star = int(locked_primary["W"])
    H_star = int(locked_primary["H"])
    guard_star = max(21, H_star)
    P_nn_star = np.nanmean(np.stack([preds_by_key[f"ARCH9__{p_arch}"][s] for s in SEEDS], axis=0), axis=0)
    P_ridge_ep_star = preds_by_key[f"GRID_RIDGE_EP__W{W_star}_H{H_star}"][0]
    P_ridge_ex_star = preds_by_key[f"GRID_RIDGE_EX__W{W_star}_H{H_star}"][0]

    # T1: Endpoint 3-pair mean ROC-AUC vs RIDGE_RELATIVE(W*, H*)
    boot_t1 = paired_block_bootstrap_auc(
        P_nn_star, P_ridge_ep_star, targets_all[H_star], eval_mask_hold, mode="endpoint", block_len=guard_star, B=2_000, seed=1
    )
    # T2: Within-horizon path-excursion mean ROC-AUC vs RIDGE_RELATIVE(W*, H*)
    boot_t2 = paired_block_bootstrap_auc(
        P_nn_star, P_ridge_ex_star, targets_all[H_star], eval_mask_hold, mode="excursion", block_len=guard_star, B=2_000, seed=2
    )
    # T3: 0..5d delay-mean net log2-wealth vs RIDGE_RELATIVE(W*, H*)
    pair_t3 = _paired_delay_shift_test(
        *model_lags_store[p_arch], *model_lags_store["RIDGE_RELATIVE_MATCHED_WH"], R_hold, guard=guard_star
    )
    # T4: Standalone self-shift & 10,000 trade-matched chimpanzees
    nn_port_star = models_holdout[p_arch]["portfolio"]
    p_t4 = float(max(nn_port_star["p_shift"], nn_port_star["p_chimp"]))
    cond_t4 = (nn_port_star["doublings_vs_shift"] > 0.0) and (nn_port_star["doublings_vs_chimp"] > 0.0)

    # T5: 0..5d delay-mean wealth vs best static benchmark + max_dd >= EQUAL_WEIGHT max_dd
    static_cands = ("BUY_HOLD_BTC", "SIXTY_FORTY", "EQUAL_WEIGHT")
    best_static = max(static_cands, key=lambda k: models_holdout[k]["portfolio"]["mean_0_5d_final"])
    best_static_mean = float(models_holdout[best_static]["portfolio"]["mean_0_5d_final"])
    eq_dd = float(models_holdout["EQUAL_WEIGHT"]["portfolio"]["max_dd"])
    pair_t5 = _paired_delay_shift_test(
        *model_lags_store[p_arch], *model_lags_store["EQUAL_WEIGHT"], R_hold, guard=guard_star
    )
    # Also check standalone shift p if beating static buy-and-hold (constant weight shift is invariant)
    p_t5 = float(max(nn_port_star["p_shift"], pair_t5["p_paired_shift"]))
    cond_t5 = (nn_port_star["mean_0_5d_final"] > best_static_mean) and (nn_port_star["max_dd"] >= eq_dd - 1e-9)

    # T6: 0..5d delay-mean net log2-wealth vs JOINT_OR_ALARM
    pair_t6 = _paired_delay_shift_test(
        *model_lags_store[p_arch], *model_lags_store["JOINT_OR_ALARM"], R_hold, guard=guard_star
    )

    raw_tests = [
        {
            "id": "T1",
            "description": f"Endpoint 3-pair AUC: {p_arch}(W={W_star},H={H_star}) > RIDGE_RELATIVE",
            "directional_ok": bool(boot_t1["diff"] > 0.0),
            "effect_summary": f"{boot_t1['diff']:+.4f} AUC",
            "details": boot_t1,
            "p_raw": float(boot_t1["p_boot"]),
        },
        {
            "id": "T2",
            "description": f"Path-Excursion AUC: {p_arch}(W={W_star},H={H_star}) > RIDGE_RELATIVE",
            "directional_ok": bool(boot_t2["diff"] > 0.0),
            "effect_summary": f"{boot_t2['diff']:+.4f} AUC",
            "details": boot_t2,
            "p_raw": float(boot_t2["p_boot"]),
        },
        {
            "id": "T3",
            "description": f"0..5d Net Wealth Growth: {p_arch} > RIDGE_RELATIVE(W={W_star},H={H_star})",
            "directional_ok": bool(pair_t3["doublings_diff_0_5d"] > 0.0),
            "effect_summary": f"{pair_t3['doublings_diff_0_5d']:+.3f} dbl",
            "details": pair_t3,
            "p_raw": float(pair_t3["p_paired_shift"]),
        },
        {
            "id": "T4",
            "description": f"Standalone Timing: {p_arch} > Circular Shifts & 10,000 Chimpanzees",
            "directional_ok": bool(cond_t4),
            "effect_summary": f"{nn_port_star['doublings_vs_shift']:+.3f} dbl",
            "details": {
                "p_shift": nn_port_star["p_shift"],
                "p_chimp": nn_port_star["p_chimp"],
                "doublings_vs_shift": nn_port_star["doublings_vs_shift"],
                "doublings_vs_chimp": nn_port_star["doublings_vs_chimp"],
            },
            "p_raw": p_t4,
        },
        {
            "id": "T5",
            "description": f"0..5d Wealth > Best Static ({best_static}) & DD >= EQUAL_WEIGHT",
            "directional_ok": bool(cond_t5),
            "effect_summary": f"${(nn_port_star['mean_0_5d_final'] - best_static_mean)/1000.0:+.1f}k",
            "details": {
                "best_static_name": best_static,
                "best_static_mean_0_5d": best_static_mean,
                "nn_mean_0_5d": nn_port_star["mean_0_5d_final"],
                "nn_max_dd": nn_port_star["max_dd"],
                "equal_weight_max_dd": eq_dd,
                "paired_vs_equal_weight": pair_t5,
            },
            "p_raw": p_t5,
        },
        {
            "id": "T6",
            "description": f"0..5d Net Wealth Growth: Rhythm-Free {p_arch} > JOINT_OR_ALARM",
            "directional_ok": bool(pair_t6["doublings_diff_0_5d"] > 0.0),
            "effect_summary": f"{pair_t6['doublings_diff_0_5d']:+.3f} dbl",
            "details": pair_t6,
            "p_raw": float(pair_t6["p_paired_shift"]),
        },
    ]

    adj_p = holm_bonferroni([t["p_raw"] for t in raw_tests])
    for t, ph in zip(raw_tests, adj_p):
        t["p_holm"] = float(ph)
        t["passed"] = bool(t["directional_ok"] and (ph < 0.05))

    payload = {
        "metadata": {
            "round": 18,
            "stage": "holdout_2020_2026",
            "holdout_start": str(b["cal"][i0].date()),
            "holdout_end": str(b["cal"][i1].date()),
            "holdout_sessions": int(i1 - i0),
            "historical_test_caveat": "2020-2026 historical period was known from prior rounds; pre-2020 selection locked in val18.json.",
            "seeds": list(SEEDS),
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        },
        "locked_primary": locked_primary,
        "primary_hypothesis_family": {
            "family_size": 6,
            "alpha": 0.05,
            "passed_count": int(sum(1 for t in raw_tests if t["passed"])),
            "total_tests": 6,
            "tests": raw_tests,
        },
        "models_holdout": models_holdout,
        "grid_wx_h_holdout_neural": grid_nn_holdout,
        "grid_wx_h_holdout_ridge_endpoint": grid_ridge_ep_holdout,
        "grid_wx_h_holdout_ridge_excursion": grid_ridge_ex_holdout,
    }

    (HERE / "test18.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    txt = _format_summary_text(payload)
    (HERE / "test18.txt").write_text(txt, encoding="utf-8")

    print(
        json.dumps(
            {
                "status": "ok",
                "locked_primary": f"{p_arch} (W={W_star}, H={H_star})",
                "primary_passed": f"{payload['primary_hypothesis_family']['passed_count']}/6",
                "primary_lag0_final": round(nn_port_star["final"], 2),
                "primary_0_5d_mean": round(nn_port_star["mean_0_5d_final"], 2),
                "elapsed_seconds": payload["metadata"]["elapsed_seconds"],
            }
        )
    )


if __name__ == "__main__":
    main()
