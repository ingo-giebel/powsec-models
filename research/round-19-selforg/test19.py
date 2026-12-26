#!/usr/bin/env python3
"""Round 19: Out-of-sample 2020-2026 holdout, cross-market generalization, Holm verdicts, and topology telemetry.

Evaluates locked pre-2020 architectures from val19.json across:
  1. Primary 3-asset (BTC, MSCI, TBILL) holdout 2020-01-02 .. 2026-12-23 (1,753 intervals,
     9 deterministic seeds 0..8, 0..5d execution lags, 1,712 circular shifts, 10,000 chimpanzees,
     Holm-Bonferroni adjustment across the 7 pre-registered primary self-organizing architectures)
  2. Cross-market generalization across:
     - 6 Major Coins (BTC, ETH, LTC, XRP, BCH, XLM; 2020-2026; 20 bp coin / 2 bp T-bill)
     - 483 Survivorship-Free Binance Coins (312 surviving + 171 delisted; 2019-2026; 20 bp / 2 bp)
     - 54 Global & Industry Equity Series (+ 5 global regions subgroup; 2020-2026; 5 bp / 2 bp)
  3. Structural plasticity & topological telemetry exported to topology19.json.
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
    BASE_SEED,
    COST,
    HERE,
    HOLDOUT_SEEDS,
    MAJOR_COINS,
    STATE_FEATURE_NAMES,
    START_CAPITAL,
    apply_execution_lags,
    core_metrics,
    evaluate_2asset_panel,
    full_evaluation,
    holm_bonferroni,
    idx_of,
    load_cross_market_panels,
    load_multi_asset_bundle,
    normalize_simplex,
    resolve_data_root,
    summarize_panel_subset,
    verify_plan_seal,
)
from selforg19 import (
    ALL_NEURAL_ARCHS,
    BENCHMARK_NAMES,
    COMPANION_ARCHS,
    MORPH_BASIS_NAMES,
    PRIMARY_ARCHS,
    build_reference_benchmarks,
    fit_universal_2asset,
    predict_universal_2asset,
    run_walkforward_seed,
)

HOLDOUT_YEARS = (2020, 2021, 2022, 2023, 2024, 2025, 2026)
UNIV_SEEDS = (0, 1, 2)
COST_COIN = 0.0020
COST_EQUITY = 0.0005
COST_BILL = 0.0002

_SHARED_BUNDLE: dict[str, Any] | None = None


def _init_holdout_worker(bundle: dict[str, Any]) -> None:
    global _SHARED_BUNDLE
    _SHARED_BUNDLE = bundle


def _run_holdout_seed_task(
    task: tuple[str, dict[str, Any], int]
) -> tuple[str, int, np.ndarray, dict[int, dict[str, Any]], dict[str, Any]]:
    arch, params, seed = task
    assert _SHARED_BUNDLE is not None
    rec_fast = arch == "FASTWEIGHT_OJA_HOMEOSTATIC"
    w_pred, tele, extra = run_walkforward_seed(
        arch=arch,
        bundle=_SHARED_BUNDLE,
        params=params,
        seed=seed,
        eval_years=HOLDOUT_YEARS,
        state_key="X_state",
        horizon=21,
        mechanism_enabled=True,
        homeostasis=True,
        target_mode="multi_asset_utility",
        kappa_online=0.0,
        record_fast_norms=rec_fast,
    )
    return arch, seed, w_pred, tele, extra


def _train_univ_task(
    task: tuple[str, str, int, int, np.ndarray, np.ndarray, np.ndarray, dict[str, Any], float]
) -> tuple[str, str, int, int, dict[str, Any], tuple[np.ndarray, np.ndarray, np.ndarray]]:
    domain, arch, year, seed, X_tr, R2_tr, W2_tr, params, cost_asset = task
    run_seed = BASE_SEED + (300_000 if domain == "crypto" else 600_000) + 1000 * seed + 41 * year
    model, scaler = fit_universal_2asset(
        arch, X_tr, R2_tr, W2_tr, params, seed=run_seed, cost_asset=cost_asset, cost_bill=COST_BILL
    )
    return domain, arch, year, seed, model, scaler


def _wait_fresh(q: np.ndarray, fresh: np.ndarray) -> np.ndarray:
    out = q.copy()
    for t in np.flatnonzero(~fresh):
        if t > 0:
            out[t] = out[t - 1]
    return out


def _build_2asset_teacher(R2: np.ndarray, cost_asset: float, horizon: int = 21) -> np.ndarray:
    """Causal 2-asset (Risky vs TBILL) horizon-H soft teacher target on pre-cutoff slice."""
    n = len(R2)
    lg = np.log1p(np.maximum(R2, -0.95))
    cs = np.vstack([np.zeros((1, 2)), np.cumsum(lg, axis=0)])
    h_eff = min(horizon, max(1, n // 4))
    w2 = np.full((n, 2), 0.5, dtype=np.float64)
    for t in range(0, n - h_eff + 1):
        seg = cs[t + 1 : t + h_eff + 1] - cs[t]
        peaks = np.maximum.accumulate(np.vstack([np.zeros((1, 2)), seg]), axis=0)[1:]
        dd_r = float(np.max(peaks[:, 0] - seg[:, 0]))
        rel_r = float(seg[-1, 0] - seg[-1, 1]) - 1.5 * (cost_asset + COST_BILL) - 0.35 * dd_r
        p_r = 1.0 / (1.0 + np.exp(-np.clip(rel_r / 0.06, -10.0, 10.0)))
        w2[t] = [p_r, 1.0 - p_r]
    return w2


def _aggregate_topology_telemetry(
    tele_by_arch: dict[str, dict[int, dict[int, dict[str, Any]]]],
    fast_timelines: list[list[float]],
    holdout_dates: pd.DatetimeIndex,
) -> dict[str, Any]:
    """Summarize annual and regime-sliced structural telemetry across all 9 seeds."""
    out_archs: dict[str, Any] = {}
    for arch in ALL_NEURAL_ARCHS:
        by_seed = tele_by_arch[arch]
        per_year: dict[str, Any] = {}
        for y in HOLDOUT_YEARS:
            s_list = [by_seed[s][y] for s in HOLDOUT_SEEDS if y in by_seed[s]]
            if not s_list:
                continue
            yr_summary: dict[str, Any] = {
                "train_rows": int(s_list[0]["train_rows"]),
                "last_train_maturity_date": s_list[0]["last_train_maturity_date"],
            }
            numeric_keys = [
                k for k, v in s_list[0].items()
                if isinstance(v, (int, float)) and k != "train_rows"
            ]
            for nk in numeric_keys:
                vals = [float(item[nk]) for item in s_list]
                yr_summary[f"{nk}_mean"] = round(float(np.mean(vals)), 6)
                yr_summary[f"{nk}_min"] = round(float(np.min(vals)), 6)
                yr_summary[f"{nk}_max"] = round(float(np.max(vals)), 6)

            if arch == "MORPHACT_BASIS_POLICY":
                yr_summary["basis_mean_shares"] = {
                    b: round(float(np.mean([item["basis_mean_shares"][b] for item in s_list])), 6)
                    for b in MORPH_BASIS_NAMES
                }
                yr_summary["dominant_basis_totals_across_9_seeds"] = {
                    b: int(sum(item["dominant_basis_counts"][b] for item in s_list))
                    for b in MORPH_BASIS_NAMES
                }
                yr_summary["top_input_hub_features_seed0"] = [
                    STATE_FEATURE_NAMES[idx] for idx in s_list[0]["top_input_hubs"]
                ]
            elif arch == "KOHONEN_KSOM_REGIME":
                yr_summary["grid_shape"] = s_list[0]["grid_shape"]
            per_year[str(y)] = yr_summary

        arch_entry: dict[str, Any] = {"annual_refits": per_year}
        if arch == "FASTWEIGHT_OJA_HOMEOSTATIC" and fast_timelines:
            arr_sp = np.mean(np.asarray(fast_timelines, dtype=np.float64), axis=0)
            if len(arr_sp) == len(holdout_dates):
                d_str = np.array([str(d.date()) for d in holdout_dates])
                regimes = {
                    "covid_2020": (d_str >= "2020-01-02") & (d_str <= "2020-12-31"),
                    "tightening_2021_2022": (d_str >= "2021-01-01") & (d_str <= "2022-12-31"),
                    "recovery_2023": (d_str >= "2023-01-01") & (d_str <= "2023-12-31"),
                    "etf_regime_2024_2026": d_str >= "2024-01-01",
                }
                arch_entry["holdout_regime_spectral_norms"] = {
                    rk: {
                        "mean": round(float(np.mean(arr_sp[rm])), 6),
                        "max": round(float(np.max(arr_sp[rm])), 6),
                        "p95": round(float(np.quantile(arr_sp[rm], 0.95)), 6),
                    }
                    for rk, rm in regimes.items()
                    if np.any(rm)
                }
        out_archs[arch] = arch_entry

    return {
        "round": 19,
        "holdout_years": list(HOLDOUT_YEARS),
        "seeds_aggregated": list(HOLDOUT_SEEDS),
        "architectures": out_archs,
    }


def _format_text_table(
    strategies: dict[str, Any],
    selected_primary: str,
    verdicts: dict[str, Any],
) -> str:
    lines = [
        "Round 19 (M5 Part iii): Self-Organizing & Self-Modifying Neural Networks (2020-01-02 .. 2026-12-23, $100k start)",
        f"Pre-2020 validation-selected primary candidate: {selected_primary}",
        "=" * 134,
        f"{'Strategy':30s} {'Lag0 Final':>12s} {'0-5d Mean':>12s} {'AnnLogG':>8s} {'Sharpe':>7s} {'MaxDD':>8s} {'Trades':>7s} {'p_shift':>8s} {'Holm_p':>8s} {'p_chimp':>8s} {'Gate':>6s}",
        "-" * 134,
    ]
    order = list(BENCHMARK_NAMES) + list(PRIMARY_ARCHS) + list(COMPANION_ARCHS)
    for name in order:
        r = strategies[name]
        holm_p = r.get("holm_primary_family", {}).get("p_itself_holm")
        holm_str = f"{holm_p:8.4f}" if holm_p is not None else "     n/a"
        if name in verdicts["primary_family"]:
            gate_str = "PASS" if verdicts["primary_family"][name]["passes_primary_gate"] else "FAIL"
        else:
            gate_str = "   -"
        lines.append(
            f"{name:30s} ${r['final']:11,.0f} ${r['mean_later']:11,.0f} "
            f"{r['ann_log_growth']:+8.4f} {r['sharpe']:7.2f} {r['max_dd']*100:7.1f}% "
            f"{r['trades']:7d} {r['p_itself']:8.4f} {holm_str} {r['p_chimp']:8.4f} {gate_str:>6s}"
        )
    lines.append("=" * 134)
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 19 holdout evaluation, cross-market transfer, and topology telemetry.")
    parser.add_argument("--data-root", default=None, help="Path to cached research data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=12, help="Parallel worker processes.")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup check and exit.")
    args = parser.parse_args()

    if args.check:
        print(json.dumps({
            "status": "ok",
            "mode": "zero-data-check",
            "script": "test19.py",
            "holdout_years": list(HOLDOUT_YEARS),
            "holdout_seeds": list(HOLDOUT_SEEDS),
            "primary_family_size": len(PRIMARY_ARCHS),
        }))
        return

    t0 = time.time()
    plan_sha = verify_plan_seal()
    val_path = HERE / "val19.json"
    if not val_path.exists():
        raise FileNotFoundError("val19.json not found. Run val19.py before test19.py.")
    val_data = json.loads(val_path.read_text(encoding="utf-8"))
    locked_params: dict[str, dict[str, Any]] = val_data["locked_params"]
    selected_primary: str = val_data["selected_primary_candidate"]

    root = resolve_data_root(args.data_root)
    bundle = load_multi_asset_bundle(root, cut_date=None)
    cal = bundle["cal"]
    n_steps = len(bundle["R_all"])
    yrs = cal[:n_steps].year.values
    h_start = int(np.flatnonzero(yrs == HOLDOUT_YEARS[0])[0])
    h_end = int(np.flatnonzero(yrs == HOLDOUT_YEARS[-1])[-1]) + 1
    R_hold = bundle["R_all"][h_start:h_end]
    holdout_dates = cal[h_start:h_end]

    # 1. Evaluate reference benchmarks on 2020-01-02 .. 2026-12-23
    bench_w = build_reference_benchmarks(bundle, HOLDOUT_YEARS)
    btc_hold_final = core_metrics(bench_w["Always Bitcoin"], R_hold, cost=COST)["final"]
    eq3_lags = apply_execution_lags(bench_w["Equal 1/3 Rebalanced"], max_lag=5)
    eq3_mean_later = float(np.mean([core_metrics(wl, R_hold, cost=COST)["final"] for wl in eq3_lags]))

    strategies_out: dict[str, Any] = {}
    for idx_b, b_name in enumerate(BENCHMARK_NAMES):
        b_lags = apply_execution_lags(bench_w[b_name], max_lag=5)
        strategies_out[b_name] = full_evaluation(
            b_lags,
            R_hold,
            hold_btc_final=btc_hold_final,
            equal_third_mean_later=eq3_mean_later,
            chimp_seed=100 + idx_b,
            B_chimps=10_000,
            cost=COST,
        )

    # 2. Run 9-seed causal walk-forward across all 7 primary architectures + companion
    sched_archs = ("NEAT_RECURRENT_POLICY",) + tuple(a for a in ALL_NEURAL_ARCHS if a != "NEAT_RECURRENT_POLICY")
    hold_tasks = [
        (arch, locked_params[arch], seed)
        for arch in sched_archs
        for seed in HOLDOUT_SEEDS
    ]
    print(f"[test19] Running {len(hold_tasks)} holdout walk-forward seed trajectories across {args.workers} workers...", flush=True)

    preds_by_arch: dict[str, dict[int, np.ndarray]] = {a: {} for a in ALL_NEURAL_ARCHS}
    tele_by_arch: dict[str, dict[int, dict[int, dict[str, Any]]]] = {a: {} for a in ALL_NEURAL_ARCHS}
    fast_timelines: list[list[float]] = []

    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_holdout_worker, initargs=(bundle,)) as ex:
        for arch, seed, w_pred, tele, extra in ex.map(_run_holdout_seed_task, hold_tasks):
            preds_by_arch[arch][seed] = w_pred
            tele_by_arch[arch][seed] = tele
            if arch == "FASTWEIGHT_OJA_HOMEOSTATIC" and extra.get("fast_spectral_timeline"):
                fast_timelines.append(extra["fast_spectral_timeline"])

    for idx_a, arch in enumerate(ALL_NEURAL_ARCHS):
        seed_finals = []
        seed_mean_laters = []
        for s in HOLDOUT_SEEDS:
            ws = preds_by_arch[arch][s]
            s_lags = apply_execution_lags(ws, max_lag=5)
            s_lat = [core_metrics(wl, R_hold, cost=COST)["final"] for wl in s_lags]
            seed_finals.append(float(s_lat[0]))
            seed_mean_laters.append(float(np.mean(s_lat)))

        w_ens = normalize_simplex(np.mean([preds_by_arch[arch][s] for s in HOLDOUT_SEEDS], axis=0))
        ens_lags = apply_execution_lags(w_ens, max_lag=5)
        ev = full_evaluation(
            ens_lags,
            R_hold,
            hold_btc_final=btc_hold_final,
            equal_third_mean_later=eq3_mean_later,
            chimp_seed=300 + idx_a,
            B_chimps=10_000,
            cost=COST,
        )
        ev["seeds"] = {
            "count": len(HOLDOUT_SEEDS),
            "runs_final": seed_finals,
            "runs_mean_later": seed_mean_laters,
            "median_final": float(np.median(seed_finals)),
            "iqr_final": float(np.quantile(seed_finals, 0.75) - np.quantile(seed_finals, 0.25)),
            "seeds_beating_btc_mean_later": int(sum(x > btc_hold_final for x in seed_mean_laters)),
            "seeds_beating_equal_third_mean_later": int(sum(x > eq3_mean_later for x in seed_mean_laters)),
        }
        strategies_out[arch] = ev
        print(
            f"  [holdout] {arch:28s} lag0=${ev['final']:10,.0f} 0-5d=${ev['mean_later']:10,.0f} "
            f"DD={ev['max_dd']*100:5.1f}% p_shift={ev['p_itself']:.4f} p_chimp={ev['p_chimp']:.4f}",
            flush=True,
        )

    # 3. Cross-market generalization (6 major coins, 483 survivorship-free Binance coins, 54 equities)
    print("[test19] Loading cross-market panels and training strictly causal pre-year universal models...", flush=True)
    panels = load_cross_market_panels(root, cal, bundle["p"]["TBILL"])
    bill_diff = panels["bill_log_diff"]

    # Build causal pre-year crypto pooled datasets (from 6 majors strictly before Jan 1 of year y, y in 2019..2026)
    univ_tasks: list[tuple[str, str, int, int, np.ndarray, np.ndarray, np.ndarray, dict[str, Any], float]] = []
    majors_6 = panels["majors_6"]
    for y in range(2019, 2027):
        cutoff = pd.Timestamp(f"{y}-01-01")
        xs_c, r2s_c, w2s_c = [], [], []
        for sym in MAJOR_COINS:
            md = majors_6[sym]
            days_m = md["days"]
            # Mature 21d window strictly before Jan 1 of year y
            k_cut = int(np.searchsorted(days_m.values, np.datetime64(cutoff))) - 22
            if k_cut <= 260:
                continue
            r_coin = np.expm1(np.diff(md["lp"]))
            r_tb = np.expm1(bill_diff[md["ix"][1:]])
            r2_full = np.column_stack([r_coin, r_tb])
            r2_sub = r2_full[252:k_cut]
            x_sub = md["X_univ"][252:k_cut]
            ok = np.all(np.isfinite(x_sub), axis=1) & np.all(np.isfinite(r2_sub), axis=1)
            if int(ok.sum()) >= 60:
                xs_c.append(x_sub[ok])
                r2s_c.append(r2_sub[ok])
                w2s_c.append(_build_2asset_teacher(r2_sub[ok], COST_COIN, horizon=21))
        X_pool_c = np.vstack(xs_c)
        R2_pool_c = np.vstack(r2s_c)
        W2_pool_c = np.vstack(w2s_c)
        if len(X_pool_c) > 1600:
            X_pool_c = X_pool_c[-1600:]
            R2_pool_c = R2_pool_c[-1600:]
            W2_pool_c = W2_pool_c[-1600:]
        for arch in ALL_NEURAL_ARCHS:
            for s in UNIV_SEEDS:
                univ_tasks.append(("crypto", arch, y, s, X_pool_c, R2_pool_c, W2_pool_c, locked_params[arch], COST_COIN))

    # Build causal pre-year US equity pooled datasets (from [:50] US series strictly before Jan 1 of year y, y in 2020..2026)
    eq_data = panels["equities_55"]
    eq_X = eq_data["X"]
    eq_R_log = eq_data["R_log"]
    eq_rf_log = eq_data["rf_log"]
    eq_days = eq_data["days"]
    for y in HOLDOUT_YEARS:
        cut_eq = int(np.searchsorted(eq_days.values, np.datetime64(f"{y}-01-01"))) - 22
        # Sample every 5th US session over trailing 12 years across 50 US series for balanced causal coverage
        lo_eq = max(600, cut_eq - 252 * 12)
        grid_t = np.arange(lo_eq, cut_eq, 10)
        xs_e, r2s_e, w2s_e = [], [], []
        for s_idx in range(0, 50, 2):
            x_s = eq_X[s_idx, grid_t, :]
            r_eq = np.expm1(eq_R_log[s_idx, grid_t + 1])
            r_rf = np.expm1(eq_rf_log[grid_t + 1])
            r2_s = np.column_stack([r_eq, r_rf])
            ok = np.all(np.isfinite(x_s), axis=1) & np.all(np.isfinite(r2_s), axis=1)
            if int(ok.sum()) >= 40:
                xs_e.append(x_s[ok])
                r2s_e.append(r2_s[ok])
                w2s_e.append(_build_2asset_teacher(r2_s[ok], COST_EQUITY, horizon=6))
        X_pool_e = np.vstack(xs_e)[-1600:]
        R2_pool_e = np.vstack(r2s_e)[-1600:]
        W2_pool_e = np.vstack(w2s_e)[-1600:]
        for arch in ALL_NEURAL_ARCHS:
            for s in UNIV_SEEDS:
                univ_tasks.append(("equity", arch, y, s, X_pool_e, R2_pool_e, W2_pool_e, locked_params[arch], COST_EQUITY))

    # Sort univ_tasks with NEAT_RECURRENT_POLICY first (LPT order) so all workers finish together
    univ_tasks.sort(key=lambda item: 0 if item[1] == "NEAT_RECURRENT_POLICY" else 1)
    univ_models: dict[str, dict[str, dict[int, list[Any]]]] = {
        "crypto": {a: {} for a in ALL_NEURAL_ARCHS},
        "equity": {a: {} for a in ALL_NEURAL_ARCHS},
    }
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for domain, arch, y, s, model, scaler in ex.map(_train_univ_task, univ_tasks):
            univ_models[domain][arch].setdefault(y, []).append((model, scaler))

    # Score Panel 1: 6 Major Coins (2020-01-02 .. 2026-12-22)
    t_maj = np.arange(panels["i20"], panels["n_cal"] - 1)
    lp_maj = np.full((panels["n_cal"], len(MAJOR_COINS)), np.nan, dtype=np.float64)
    act_maj = np.zeros((len(t_maj), len(MAJOR_COINS)), dtype=bool)
    q_maj = {a: np.ones((panels["n_cal"], len(MAJOR_COINS)), dtype=np.float64) for a in ALL_NEURAL_ARCHS}

    for j, sym in enumerate(MAJOR_COINS):
        md = majors_6[sym]
        ix = md["ix"]
        lp_maj[ix, j] = md["lp"]
        yrs_m = md["days"].year.values
        for arch in ALL_NEURAL_ARCHS:
            w_series = np.ones(len(ix), dtype=np.float64)
            for y in HOLDOUT_YEARS:
                ym = np.flatnonzero(yrs_m == y)
                if len(ym) == 0:
                    continue
                a_i, b_i = int(ym[0]), int(ym[-1]) + 1
                preds = [predict_universal_2asset(m, sc, md["X_univ"][a_i:b_i]) for m, sc in univ_models["crypto"][arch][y]]
                w_series[a_i:b_i] = np.mean(preds, axis=0)
            q_maj[arch][ix, j] = _wait_fresh(w_series, md["fresh"])

    act_maj = np.isfinite(lp_maj[t_maj]) & np.isfinite(lp_maj[t_maj + 1])
    r_maj_log = np.where(act_maj, np.nan_to_num(lp_maj[t_maj + 1] - lp_maj[t_maj]), 0.0)
    bill_maj = bill_diff[t_maj + 1]
    res_majors_6: dict[str, Any] = {}
    for arch in ALL_NEURAL_ARCHS:
        res_majors_6[arch], _ = evaluate_2asset_panel(q_maj[arch][t_maj], r_maj_log, bill_maj, act_maj, COST_COIN)

    # Score Panel 2: 483 Survivorship-Free Binance Coins (312 surviving + 171 delisted)
    c483 = panels["coins_483"]
    keep_483 = c483["keep"]
    t_483 = c483["t_idx"]
    act_483 = c483["act"]
    lp_483 = c483["lp_panel"]
    delist_mask = c483["delisted_mask"]
    surv_mask = ~delist_mask

    q_483 = {a: np.ones((panels["n_cal"], len(keep_483)), dtype=np.float64) for a in ALL_NEURAL_ARCHS}
    for j, ck in enumerate(keep_483):
        ct = c483["tabs"][ck]
        ix = ct["ix"]
        yrs_c = ct["days"].year.values
        for arch in ALL_NEURAL_ARCHS:
            w_series = np.ones(len(ix), dtype=np.float64)
            for y in range(2019, 2027):
                ym = np.flatnonzero(yrs_c == y)
                if len(ym) == 0:
                    continue
                a_i, b_i = int(ym[0]), int(ym[-1]) + 1
                preds = [predict_universal_2asset(m, sc, ct["X_univ"][a_i:b_i]) for m, sc in univ_models["crypto"][arch][y]]
                w_series[a_i:b_i] = np.mean(preds, axis=0)
            q_483[arch][ix, j] = _wait_fresh(w_series, ct["fresh"])

    r_483_log = np.where(act_483, np.nan_to_num(lp_483[t_483 + 1] - lp_483[t_483]), 0.0)
    bill_483 = bill_diff[t_483 + 1]
    res_483_all: dict[str, Any] = {}
    res_483_surv: dict[str, Any] = {}
    res_483_delist: dict[str, Any] = {}
    for arch in ALL_NEURAL_ARCHS:
        # Use decision at t_483 - 1 matching Round 11/17 causal 1-session lag convention
        w_panel = q_483[arch][t_483 - 1]
        sum_all, arr_all = evaluate_2asset_panel(w_panel, r_483_log, bill_483, act_483, COST_COIN)
        res_483_all[arch] = sum_all
        res_483_surv[arch] = summarize_panel_subset(arr_all, surv_mask)
        res_483_delist[arch] = summarize_panel_subset(arr_all, delist_mask)
        # Verify exact integer additivity across surviving + delisted subgroups
        assert (
            res_483_surv[arch]["beats_held_count"] + res_483_delist[arch]["beats_held_count"]
            == res_483_all[arch]["beats_held_count"]
        )

    # Score Panel 3: 54 Global & Industry Equity Series ([1:55], plus 5 Global Developed Regions [50:55])
    eq_i20 = int(np.searchsorted(eq_days.values, np.datetime64("2020-01-02")))
    eq_t = np.arange(eq_i20, len(eq_days) - 1)  # decision at t earns eq_R_log[:, t + 1]
    eq_yrs_sub = eq_days[eq_t].year.values
    r_eq_54 = eq_R_log[1:55, eq_t + 1].T  # [T_eq_hold, 54]
    act_eq_54 = np.isfinite(r_eq_54) & np.all(np.isfinite(eq_X[1:55][:, eq_t, :]), axis=2).T
    r_eq_54_clean = np.where(act_eq_54, np.nan_to_num(r_eq_54), 0.0)
    rf_eq_sub = np.nan_to_num(eq_rf_log[eq_t + 1])
    regions_mask_54 = np.arange(54) >= 49  # indices 50..54 in 55-series array -> 49..53 in 54-series slice

    res_eq_54: dict[str, Any] = {}
    res_eq_5_regions: dict[str, Any] = {}
    for arch in ALL_NEURAL_ARCHS:
        w_eq_mat = np.ones((len(eq_t), 54), dtype=np.float64)
        for j_eq in range(54):
            x_series = eq_X[j_eq + 1, eq_t, :]
            for y in HOLDOUT_YEARS:
                ym = np.flatnonzero(eq_yrs_sub == y)
                if len(ym) == 0:
                    continue
                a_i, b_i = int(ym[0]), int(ym[-1]) + 1
                preds = [predict_universal_2asset(m, sc, x_series[a_i:b_i]) for m, sc in univ_models["equity"][arch][y]]
                w_eq_mat[a_i:b_i, j_eq] = np.mean(preds, axis=0)
        s54, arr54 = evaluate_2asset_panel(w_eq_mat, r_eq_54_clean, rf_eq_sub, act_eq_54, COST_EQUITY)
        res_eq_54[arch] = s54
        res_eq_5_regions[arch] = summarize_panel_subset(arr54, regions_mask_54)

    # 4. Pre-Registered Holm-Bonferroni Primary Family Verdicts (m = 7 primary architectures)
    raw_p_itself = [strategies_out[a]["p_itself"] for a in PRIMARY_ARCHS]
    raw_p_chimp = [strategies_out[a]["p_chimp"] for a in PRIMARY_ARCHS]
    holm_p_itself = holm_bonferroni(raw_p_itself)
    holm_p_chimp = holm_bonferroni(raw_p_chimp)

    primary_verdicts: dict[str, Any] = {}
    for idx_p, arch in enumerate(PRIMARY_ARCHS):
        st = strategies_out[arch]
        st["holm_primary_family"] = {
            "family_size": len(PRIMARY_ARCHS),
            "p_itself_holm": holm_p_itself[idx_p],
            "p_chimp_holm": holm_p_chimp[idx_p],
        }
        panel_passes = int(
            bool(res_majors_6[arch]["passes_panel_check"])
            + bool(res_483_all[arch]["passes_panel_check"])
            + bool(res_eq_54[arch]["passes_panel_check"])
        )
        beats_wealth = bool(st["mean_later"] > btc_hold_final and st["mean_later"] > eq3_mean_later)
        passes_gate = bool(
            beats_wealth
            and holm_p_itself[idx_p] < 0.05
            and holm_p_chimp[idx_p] < 0.05
            and panel_passes >= 2
        )
        primary_verdicts[arch] = {
            "beats_btc_and_equal_third_mean_later": beats_wealth,
            "p_itself_raw": st["p_itself"],
            "p_itself_holm": holm_p_itself[idx_p],
            "p_chimp_raw": st["p_chimp"],
            "p_chimp_holm": holm_p_chimp[idx_p],
            "external_panels_passing": panel_passes,
            "passes_primary_gate": passes_gate,
        }

    sel_st = strategies_out[selected_primary]
    sel_verdict = {
        "candidate": selected_primary,
        "locked_val_score": val_data["selected_primary_val_score"],
        "beats_btc_and_equal_third_mean_later": primary_verdicts[selected_primary]["beats_btc_and_equal_third_mean_later"],
        "p_itself_raw": sel_st["p_itself"],
        "p_chimp_raw": sel_st["p_chimp"],
        "external_panels_passing": primary_verdicts[selected_primary]["external_panels_passing"],
        "passes_selected_candidate_unadjusted": bool(
            primary_verdicts[selected_primary]["beats_btc_and_equal_third_mean_later"]
            and sel_st["p_itself"] < 0.05
            and sel_st["p_chimp"] < 0.05
            and primary_verdicts[selected_primary]["external_panels_passing"] >= 2
        ),
        "passes_primary_holm_gate": primary_verdicts[selected_primary]["passes_primary_gate"],
    }

    verdicts = {
        "primary_family_passes": int(sum(v["passes_primary_gate"] for v in primary_verdicts.values())),
        "primary_family_size": len(PRIMARY_ARCHS),
        "selected_candidate": sel_verdict,
        "primary_family": primary_verdicts,
    }

    # 5. Export topology19.json, test19.json, and test19.txt
    topology_payload = _aggregate_topology_telemetry(tele_by_arch, fast_timelines, holdout_dates)
    (HERE / "topology19.json").write_text(
        json.dumps(topology_payload, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )

    test_payload = {
        "round": 19,
        "plan_sha256": plan_sha,
        "window": [str(cal[h_start].date()), str(cal[h_end].date())],
        "sessions": int(len(R_hold)),
        "start_capital_usd": START_CAPITAL,
        "costs": {"BTC": float(COST[0]), "MSCI": float(COST[1]), "TBILL": float(COST[2])},
        "selected_primary_candidate": selected_primary,
        "locked_params": locked_params,
        "verdicts": verdicts,
        "strategies": strategies_out,
        "cross_market_generalization": {
            "majors_6_coins_2020_2026": {
                "coins": list(MAJOR_COINS),
                "cost_per_side": COST_COIN,
                "strategies": res_majors_6,
            },
            "binance_483_survivorship_free_2019_2026": {
                "count": 483,
                "surviving_count": int(surv_mask.sum()),
                "delisted_count": int(delist_mask.sum()),
                "cost_per_side": COST_COIN,
                "all_483": res_483_all,
                "surviving_312": res_483_surv,
                "delisted_171": res_483_delist,
            },
            "equities_54_global_and_industries_2020_2026": {
                "count": 54,
                "global_regions_count": 5,
                "global_region_names": eq_data["names"][50:55],
                "cost_per_side": COST_EQUITY,
                "all_54": res_eq_54,
                "global_regions_5": res_eq_5_regions,
            },
        },
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    (HERE / "test19.json").write_text(
        json.dumps(test_payload, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    txt_table = _format_text_table(strategies_out, selected_primary, verdicts)
    (HERE / "test19.txt").write_text(txt_table, encoding="utf-8")
    print(txt_table, flush=True)
    print(f"[test19] Completed holdout, 3 cross-market panels, and topology19.json in {time.time() - t0:.1f}s.", flush=True)


if __name__ == "__main__":
    main()
