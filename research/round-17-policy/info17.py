#!/usr/bin/env python3
"""Round 17 infographic & policy-introspection data exporter.

Writes:
  - curves17.json        Weekly-sampled equity curves, drawdown series, (BTC, MSCI, TBILL)
                         allocation timelines, and 0..5 day delay profiles for all strategies.
  - info17-policies.json 2D policy decision surfaces (trend x macro_stress), learned neural
                         hysteresis loops (prev=BTC vs prev=TBILL), TDNN 63-day temporal
                         saliency profile, and evolved NEAT compact policy graphs & formulas.
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import sys
import time
from pathlib import Path
from typing import Any

for _v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
import torch

from data17 import (
    BTC_FEATURE_NAMES,
    COST,
    SEQ_CHANNEL_NAMES,
    load_btc_bundle,
    resolve_data_root,
    wealth_weights,
)
from policies17 import (
    apply_causal_scaler,
    fit_neat_policy,
    predict_diff_wealth,
    predict_q_table,
    q_risk_score,
)
from rules17 import regime_filtered_trend_1d

HERE = Path(__file__).resolve().parent


def build_curves_json(bundle: dict[str, Any], cache: dict[str, Any], test_data: dict[str, Any]) -> dict[str, Any]:
    i0, i1 = cache["i0"], cache["i1"]
    R = bundle["R_all"][i0:i1]
    dates_all = cache["dates"]  # length m + 1
    m = i1 - i0
    # Sample every 5 trading sessions + exact final point (matches curves10.json cadence)
    idx_w = list(range(0, m, 5))
    if idx_w[-1] != m:
        idx_w.append(m)
    idx_alloc = [min(k, m - 1) for k in idx_w]

    equity_usd: dict[str, list[float]] = {}
    drawdown: dict[str, list[float]] = {}
    allocations: dict[str, dict[str, list[float]]] = {}
    delay_curves: dict[str, list[float]] = {}
    summary: dict[str, dict[str, Any]] = {}

    for name, W_lags in cache["all_W_lags"].items():
        W0 = W_lags[0]
        wc, turn, tr = wealth_weights(W0, R, cost=COST)
        dd = wc / np.maximum.accumulate(wc) - 1.0
        equity_usd[name] = [round(float(wc[k]), 1) for k in idx_w]
        drawdown[name] = [round(float(dd[k]), 4) for k in idx_w]
        allocations[name] = {
            "BTC": [round(float(W0[k, 0]), 4) for k in idx_alloc],
            "MSCI": [round(float(W0[k, 1]), 4) for k in idx_alloc],
            "TBILL": [round(float(W0[k, 2]), 4) for k in idx_alloc],
        }
        st = test_data["strategies"].get(name, {})
        delay_curves[name] = [round(float(x), 1) for x in st.get("later", [wc[-1]])]
        summary[name] = {
            "final": round(float(wc[-1]), 1),
            "mean_later": round(float(st.get("mean_later", wc[-1])), 1),
            "max_dd": round(float(dd.min()), 4),
            "trades": int(tr),
            "ann_turnover": round(float(turn), 2),
        }

    return {
        "unit": "USD from $100,000 start",
        "window": [dates_all[0], dates_all[-1]],
        "sample_step_sessions": 5,
        "dates": [dates_all[k] for k in idx_w],
        "equity_usd": equity_usd,
        "drawdown": drawdown,
        "allocations": allocations,
        "delay_lags_days": [0, 1, 2, 3, 4, 5],
        "delay_curves": delay_curves,
        "summary": summary,
    }


def make_2d_probe_features(trend_grid: np.ndarray, stress_grid: np.ndarray, base_vec: np.ndarray) -> np.ndarray:
    """Build [G*G, 24] probe matrix varying BTC trend features and macro-stress features coherently."""
    G1, G2 = len(trend_grid), len(stress_grid)
    out = np.tile(base_vec[None, :], (G1 * G2, 1))
    # Trend indices in X_btc: ret_1w(0), ret_1m(1), ret_3m(2), dist_ma200(12)
    # Macro stress indices in X_btc: risk_stress(18), risk_stress21(19), risk_credit(20), risk_term(21)
    k = 0
    for tr in trend_grid:
        for st in stress_grid:
            out[k, 0] = 0.6 * tr
            out[k, 1] = tr
            out[k, 2] = tr
            out[k, 12] = tr
            out[k, 6] = min(0.0, 0.5 * tr - 0.5)  # distance from 1y high coherent with trend
            out[k, 18] = st
            out[k, 19] = st
            out[k, 20] = 0.8 * st
            out[k, 21] = 0.6 * st
            k += 1
    return out


def compute_tdnn_saliency(
    net: Any,
    scaler: tuple[np.ndarray, np.ndarray, np.ndarray],
    X_seq: np.ndarray,
    i0: int,
    i1: int,
    tau: float = 1.0,
) -> dict[str, Any]:
    """Compute average input-gradient saliency |d w_BTC / d X_seq[c, lag]| across 63 daily lags."""
    mu, sd, use = scaler
    win = net.win
    # Sample 60 evenly spaced test dates across 2020..2026
    sample_t = np.linspace(i0, i1 - 1, 60, dtype=int)
    sal_acc = np.zeros((X_seq.shape[1], win), dtype=np.float64)
    net.eval()
    for t in sample_t:
        seg = apply_causal_scaler(X_seq[t - (win - 1) : t + 1], mu, sd, use)  # [63, C]
        xt = torch.tensor(seg.T[None, :, :], dtype=torch.float32, requires_grad=True)  # [1, C, 63]
        w = net.forward_sequence(xt, tau=tau)[0, 0, 0]  # BTC weight at day t
        net.zero_grad()
        w.backward()
        sal_acc += xt.grad[0].abs().detach().numpy()
    sal_acc /= float(len(sample_t))
    # Reverse time axis so lag 0 = today (most recent), lag 62 = 62 sessions ago
    sal_by_lag = sal_acc[:, ::-1]
    total_by_lag = sal_by_lag.sum(axis=0)
    total_by_chan = sal_by_lag.sum(axis=1)
    return {
        "lags_sessions_ago": list(range(win)),
        "channels": SEQ_CHANNEL_NAMES,
        "total_saliency_by_lag": [round(float(x), 5) for x in total_by_lag],
        "channel_total_saliency": {c: round(float(v), 5) for c, v in zip(SEQ_CHANNEL_NAMES, total_by_chan)},
        "saliency_matrix": {
            c: [round(float(x), 5) for x in sal_by_lag[idx]] for idx, c in enumerate(SEQ_CHANNEL_NAMES)
        },
    }


def build_policies_json(
    bundle: dict[str, Any],
    cache: dict[str, Any],
    locked: dict[str, Any],
) -> dict[str, Any]:
    i0, i1 = cache["i0"], cache["i1"]
    arts = cache["saved_artifacts"]
    trend_grid = np.linspace(-2.5, 2.5, 21)
    stress_grid = np.linspace(-2.0, 3.0, 21)
    G1, G2 = len(trend_grid), len(stress_grid)

    # Neutral median feature vector from pre-2020 history as probe background
    base_vec = np.nan_to_num(np.nanmedian(bundle["X_btc"][260:i0], axis=0), nan=0.0)
    X_probe = make_2d_probe_features(trend_grid, stress_grid, base_vec)

    surfaces: dict[str, Any] = {}

    # 1. DIFF_WEALTH_POLICY 2D surface
    if "DIFF_WEALTH_POLICY" in arts:
        a = arts["DIFF_WEALTH_POLICY"]
        W_p = predict_diff_wealth(a["net"], a["scaler"], X_probe, tau=a["tau"]).reshape(G1, G2, 3)
        surfaces["DIFF_WEALTH_POLICY"] = {
            "refit_year": int(a["year"]),
            "w_BTC": np.round(W_p[:, :, 0], 4).tolist(),
            "w_MSCI": np.round(W_p[:, :, 1], 4).tolist(),
            "w_TBILL": np.round(W_p[:, :, 2], 4).tolist(),
        }

    # 2. STATEFUL_HYSTERESIS_NET 2D surfaces conditioned on prev=BTC vs prev=TBILL (learned hysteresis loop!)
    if "STATEFUL_HYSTERESIS_NET" in arts:
        a = arts["STATEFUL_HYSTERESIS_NET"]
        mu, sd, use = a["scaler"]
        Xs = torch.from_numpy(apply_causal_scaler(X_probe, mu, sd, use))
        n_pts = len(Xs)
        w_btc_prev = torch.tensor([[1.0, 0.0, 0.0]], dtype=torch.float32).expand(n_pts, 3)
        w_tb_prev = torch.tensor([[0.0, 0.0, 1.0]], dtype=torch.float32).expand(n_pts, 3)
        with torch.no_grad():
            w_from_btc, g_from_btc = a["net"].step(Xs, w_btc_prev, tau=a["tau"])
            w_from_tb, g_from_tb = a["net"].step(Xs, w_tb_prev, tau=a["tau"])
        wb_b = w_from_btc[:, 0].numpy().reshape(G1, G2)
        wb_t = w_from_tb[:, 0].numpy().reshape(G1, G2)
        hyst_gap = wb_b - wb_t
        surfaces["STATEFUL_HYSTERESIS_NET"] = {
            "refit_year": int(a["year"]),
            "mean_hysteresis_gap_btc_weight": round(float(np.mean(hyst_gap)), 4),
            "max_hysteresis_gap_btc_weight": round(float(np.max(hyst_gap)), 4),
            "w_BTC_when_holding_BTC": np.round(wb_b, 4).tolist(),
            "w_BTC_when_holding_TBILL": np.round(wb_t, 4).tolist(),
            "hysteresis_gap": np.round(hyst_gap, 4).tolist(),
            "stay_gate_when_holding_BTC": np.round(g_from_btc[:, 0].numpy().reshape(G1, G2), 4).tolist(),
            "stay_gate_when_holding_TBILL": np.round(g_from_tb[:, 0].numpy().reshape(G1, G2), 4).tolist(),
        }

    # 3. COST_AWARE_Q_POLICY 2D surface (action & Q-margin conditioned on prev=BTC vs prev=TBILL)
    if "COST_AWARE_Q_POLICY" in arts:
        a = arts["COST_AWARE_Q_POLICY"]
        qt = predict_q_table(a["net"], a["scaler"], X_probe)  # [G*G, 3_prev, 3_act, 5]
        sc = q_risk_score(qt, kappa=a["kappa"]).reshape(G1, G2, 3, 3)
        act_from_btc = np.argmax(sc[:, :, 0, :], axis=-1)
        act_from_tb = np.argmax(sc[:, :, 2, :], axis=-1)
        margin_from_btc = sc[:, :, 0, 0] - np.maximum(sc[:, :, 0, 1], sc[:, :, 0, 2])
        margin_from_tb = sc[:, :, 2, 0] - np.maximum(sc[:, :, 2, 1], sc[:, :, 2, 2])
        surfaces["COST_AWARE_Q_POLICY"] = {
            "refit_year": int(a["year"]),
            "action_when_holding_BTC": act_from_btc.astype(int).tolist(),
            "action_when_holding_TBILL": act_from_tb.astype(int).tolist(),
            "q_margin_btc_when_holding_BTC": np.round(margin_from_btc, 5).tolist(),
            "q_margin_btc_when_holding_TBILL": np.round(margin_from_tb, 5).tolist(),
            "hysteresis_switch_margin": round(float(np.mean(margin_from_btc - margin_from_tb)), 5),
        }

    # 4. REGIME_FILTERED_TREND_STRESS analytical reference surface on same grid
    p_reg = locked["REGIME_FILTERED_TREND_STRESS"]
    reg_surf = np.zeros((G1, G2), dtype=np.float64)
    for i, tr in enumerate(trend_grid):
        for j, st in enumerate(stress_grid):
            # Evaluate single-point steady state from neutral volatility
            xp_1 = np.zeros((2, 14), dtype=np.float64)
            xp_1[:, 1] = tr
            xp_1[:, 2] = tr
            xp_1[:, 12] = tr
            reg_surf[i, j] = regime_filtered_trend_1d(
                xp_1, np.zeros(2), stress_z=np.array([st, st]), **p_reg
            )[-1]
    surfaces["REGIME_FILTERED_TREND_STRESS"] = {
        "locked_params": p_reg,
        "w_BTC": np.round(reg_surf, 4).tolist(),
    }

    # 5. TDNN 63-day temporal saliency profile
    tdnn_profile = None
    if "TDNN_DIRECT_POLICY" in arts:
        a = arts["TDNN_DIRECT_POLICY"]
        tdnn_profile = compute_tdnn_saliency(a["net"], a["scaler"], bundle["X_seq"], i0, i1, tau=a["tau"])
        tdnn_profile["refit_year"] = int(a["year"])

    # 6. NEAT_TINY_POLICY evolved compact graphs (seed 0 final 2026 refit + all 9 seeds pre-2020 summary)
    neat_graphs: dict[str, Any] = {}
    if "NEAT_TINY_POLICY" in arts:
        a = arts["NEAT_TINY_POLICY"]
        neat_graphs["seed0_final_refit"] = a["genome"].to_dict(BTC_FEATURE_NAMES) | {"refit_year": int(a["year"])}

    # Also summarize evolved topologies across all 9 seeds at the 2020-01-01 pre-holdout refit (strictly pre-2020!)
    jan20 = bundle["i20"]
    tr_end = jan20 - 2
    p_neat = locked["NEAT_TINY_POLICY"]
    edge_counts = []
    feat_freq: dict[str, int] = {}
    state_used = 0
    seed0_2020 = None
    for s in range(9):
        g_s, _ = fit_neat_policy(
            bundle["X_btc"][260:tr_end],
            bundle["R_all"][261 : tr_end + 1],
            COST,
            seed=20261226 + 10_000 * s + 2020,
            n_out=3,
            max_edges=20,
            **p_neat,
        )
        d_s = g_s.to_dict(BTC_FEATURE_NAMES)
        edge_counts.append(d_s["n_edges"])
        if d_s["uses_state_hysteresis"]:
            state_used += 1
        for e in d_s["edges"]:
            if not e["src"].startswith("H"):
                feat_freq[e["src"]] = feat_freq.get(e["src"], 0) + 1
        if s == 0:
            seed0_2020 = d_s | {"refit_year": 2020}
    neat_graphs["seed0_pre2020_refit"] = seed0_2020
    neat_graphs["ensemble_9seeds_pre2020_summary"] = {
        "edge_counts": edge_counts,
        "mean_edges": round(float(np.mean(edge_counts)), 2),
        "max_edges_observed": int(max(edge_counts)),
        "seeds_evolving_state_hysteresis": int(state_used),
        "top_selected_inputs": sorted(feat_freq.items(), key=lambda kv: -kv[1])[:10],
    }

    return {
        "grid_axes": {
            "trend_z": np.round(trend_grid, 3).tolist(),
            "macro_stress_z": np.round(stress_grid, 3).tolist(),
            "description": "Rows index trend_z (coherent BTC 1w/1m/3m/MA200 z-score); columns index macro_stress_z (coherent RISK stress/credit/term z-score).",
        },
        "decision_surfaces": surfaces,
        "tdnn_temporal_profile": tdnn_profile,
        "neat_evolved_graphs": neat_graphs,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 17 infographic curves and policy surfaces exporter.")
    parser.add_argument("--data-root", default=None, help="Path to cached raw data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--cache-dir", default="/tmp/r17-cache", help="Temporary cache directory from test17.py.")
    parser.add_argument("--check", action="store_true", help="Zero-data startup check.")
    args = parser.parse_args()
    if args.check:
        print(json.dumps({"status": "ok", "mode": "zero-data-check", "script": "info17.py"}))
        return

    t0 = time.time()
    val_path = HERE / "val17.json"
    test_path = HERE / "test17.json"
    cache_file = Path(args.cache_dir) / "test17_cache.pkl"
    for req in (val_path, test_path, cache_file):
        if not req.exists():
            raise FileNotFoundError(f"Required upstream artifact missing: {req}")

    locked = json.loads(val_path.read_text(encoding="utf-8"))["locked_params"]
    test_data = json.loads(test_path.read_text(encoding="utf-8"))
    cache = pickle.loads(cache_file.read_bytes())

    root = resolve_data_root(args.data_root)
    b = load_btc_bundle(root, cut=False)

    print("[info17] Building curves17.json...", flush=True)
    curves = build_curves_json(b, cache, test_data)
    (HERE / "curves17.json").write_text(json.dumps(curves, indent=1) + "\n", encoding="utf-8")

    print("[info17] Extracting 2D decision surfaces, hysteresis loops, TDNN saliency, and NEAT graphs...", flush=True)
    pol_info = build_policies_json(b, cache, locked)
    (HERE / "info17-policies.json").write_text(json.dumps(pol_info, indent=2) + "\n", encoding="utf-8")
    print(f"[info17] Wrote curves17.json and info17-policies.json in {time.time() - t0:.1f}s.", flush=True)


if __name__ == "__main__":
    main()
