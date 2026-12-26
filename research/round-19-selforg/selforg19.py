#!/usr/bin/env python3
"""Round 19: Seven self-organizing & self-modifying neural architectures (+ temporal rewiring companion).

Primary Pre-Registered Self-Organizing & Self-Modifying Architectures:
  1. KOHONEN_KSOM_REGIME       - 2D Kohonen Self-Organizing Map + conscience homeostasis + policy head
  2. GROWING_NEURAL_GAS_POLICY - Fritzke Growing Neural Gas + dynamic edge aging/pruning + graph readout
  3. FASTWEIGHT_OJA_HOMEOSTATIC- Slow weights + causal Oja fast associative matrix + divisive homeostasis
  4. SELFSURGERY_GROW_PRUNE    - Hidden-unit mitosis + synaptic pruning + isolated-neuron removal
  5. MORPHACT_BASIS_POLICY     - Learnable 5-basis mixture (relu, tanh, sin_damped, softsign, gated_linear) + L0/SET rewiring
  6. MODULAR_SPLIT_ROUTER      - Competitive specialist modules + usage-balanced mitosis & top-2 routing
  7. NEAT_RECURRENT_POLICY     - Neuroevolution of augmenting cyclic topologies (4-tick damped relaxation)

Secondary Pre-Registered Temporal-Rewiring Companion:
  8. PLASTIC_REWIRING_TDNN     - Causal 63-day dilated Conv1d (1, 3, 9) with cyclic SET birth/death rewiring

Every architecture supports:
  - Exact 1-to-1 matched mechanism-removal static control (`mechanism_enabled=False`)
  - Homeostatic activation normalization ablation (`homeostasis=True` vs `False`)
  - Multi-asset cost-aware relative utility vs single-asset binary crash-hazard target
  - Test-time causal post-maturity online plasticity (`kappa_online in {0.0, 0.05, 0.15}`)
  - Shuffled-training null control (`shuffle_train_seed`)
  - Universal 2-asset cross-market transfer (`fit_universal_2asset`, `predict_universal_2asset`)
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from typing import Any
import warnings

for _env_var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

from data19 import BASE_SEED, COST, normalize_simplex

torch.set_num_threads(1)
torch.use_deterministic_algorithms(True)

PRIMARY_ARCHS = (
    "KOHONEN_KSOM_REGIME",
    "GROWING_NEURAL_GAS_POLICY",
    "FASTWEIGHT_OJA_HOMEOSTATIC",
    "SELFSURGERY_GROW_PRUNE",
    "MORPHACT_BASIS_POLICY",
    "MODULAR_SPLIT_ROUTER",
    "NEAT_RECURRENT_POLICY",
)

COMPANION_ARCHS = ("PLASTIC_REWIRING_TDNN",)
ALL_NEURAL_ARCHS = PRIMARY_ARCHS + COMPANION_ARCHS

BENCHMARK_NAMES = (
    "Always Bitcoin",
    "Always MSCI World",
    "Always US T-Bills",
    "Equal 1/3 Rebalanced",
    "200-Day Moving Average",
    "Adaptive Volatility Targeting",
    "Static Ridge Policy Baseline",
)

MORPH_BASIS_NAMES = ("relu", "tanh", "sin_damped", "softsign", "gated_linear")

# Exact pre-registered grids matching PLAN.txt Section 3 verbatim
VALIDATION_GRIDS: dict[str, list[dict[str, Any]]] = {
    "KOHONEN_KSOM_REGIME": [
        {"grid_size": 6, "hold_band": 0.08},
        {"grid_size": 6, "hold_band": 0.16},
        {"grid_size": 8, "hold_band": 0.08},
        {"grid_size": 8, "hold_band": 0.16},
    ],
    "GROWING_NEURAL_GAS_POLICY": [
        {"max_nodes": 24, "lambda_insert": 60, "max_age": 40, "hold_band": 0.08},
        {"max_nodes": 24, "lambda_insert": 60, "max_age": 40, "hold_band": 0.16},
        {"max_nodes": 36, "lambda_insert": 45, "max_age": 50, "hold_band": 0.08},
        {"max_nodes": 36, "lambda_insert": 45, "max_age": 50, "hold_band": 0.16},
    ],
    "FASTWEIGHT_OJA_HOMEOSTATIC": [
        {"eta_fast": 0.06, "decay_fast": 0.85, "lam_dd": 1.5},
        {"eta_fast": 0.06, "decay_fast": 0.92, "lam_dd": 2.5},
        {"eta_fast": 0.12, "decay_fast": 0.85, "lam_dd": 1.5},
        {"eta_fast": 0.12, "decay_fast": 0.92, "lam_dd": 2.5},
    ],
    "SELFSURGERY_GROW_PRUNE": [
        {"split_var_ratio": 1.35, "prune_quantile": 0.10, "lam_dd": 1.5},
        {"split_var_ratio": 1.35, "prune_quantile": 0.15, "lam_dd": 2.5},
        {"split_var_ratio": 1.60, "prune_quantile": 0.10, "lam_dd": 1.5},
        {"split_var_ratio": 1.60, "prune_quantile": 0.15, "lam_dd": 2.5},
    ],
    "MORPHACT_BASIS_POLICY": [
        {"l0_pen": 0.008, "rewire_frac": 0.10, "lam_dd": 1.5},
        {"l0_pen": 0.008, "rewire_frac": 0.15, "lam_dd": 2.5},
        {"l0_pen": 0.020, "rewire_frac": 0.10, "lam_dd": 1.5},
        {"l0_pen": 0.020, "rewire_frac": 0.15, "lam_dd": 2.5},
    ],
    "MODULAR_SPLIT_ROUTER": [
        {"entropy_reg": 0.01, "min_traffic": 0.08, "lam_dd": 1.5},
        {"entropy_reg": 0.01, "min_traffic": 0.12, "lam_dd": 2.5},
        {"entropy_reg": 0.03, "min_traffic": 0.08, "lam_dd": 1.5},
        {"entropy_reg": 0.03, "min_traffic": 0.12, "lam_dd": 2.5},
    ],
    "NEAT_RECURRENT_POLICY": [
        {"p_add_conn": 0.25, "p_add_node": 0.10, "lam_dd": 1.5},
        {"p_add_conn": 0.25, "p_add_node": 0.10, "lam_dd": 2.5},
        {"p_add_conn": 0.35, "p_add_node": 0.15, "lam_dd": 1.5},
        {"p_add_conn": 0.35, "p_add_node": 0.15, "lam_dd": 2.5},
    ],
    "PLASTIC_REWIRING_TDNN": [
        {"rewire_frac": 0.10, "sparsity": 0.35, "lam_dd": 1.5},
        {"rewire_frac": 0.10, "sparsity": 0.50, "lam_dd": 2.5},
        {"rewire_frac": 0.18, "sparsity": 0.35, "lam_dd": 1.5},
        {"rewire_frac": 0.18, "sparsity": 0.50, "lam_dd": 2.5},
    ],
}


# ---------------------------------------------------------------------------
# Shared Causal Scaler, Homeostatic Normalization & Differentiable Objectives
# ---------------------------------------------------------------------------

def fit_causal_scaler(X: np.ndarray, min_valid: int = 40) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    valid = np.isfinite(X).sum(axis=0)
    use = valid >= min_valid
    safe = np.where(np.isfinite(X), X, np.nan)
    mu = np.where(use, np.nanmean(safe, axis=0), 0.0)
    sd = np.where(use, np.nanstd(safe, axis=0) + 1e-6, 1.0)
    mu = np.nan_to_num(mu, nan=0.0)
    sd = np.where(np.isfinite(sd) & (sd > 1e-6), sd, 1.0)
    return mu.astype(np.float64), sd.astype(np.float64), use


def apply_causal_scaler(X: np.ndarray, scaler: tuple[np.ndarray, np.ndarray, np.ndarray]) -> np.ndarray:
    mu, sd, use = scaler
    z = (X - mu) / sd
    return np.where(use, np.nan_to_num(np.clip(z, -4.5, 4.5), nan=0.0), 0.0).astype(np.float64)


def divisive_homeostasis_torch(h: torch.Tensor, enabled: bool) -> torch.Tensor:
    """Constant-mean-L1 divisive homeostatic hidden normalization."""
    if not enabled:
        return h
    scale = h.abs().mean(dim=-1, keepdim=True).clamp(min=0.15)
    return h / scale


def apply_hold_deadband(W_raw: np.ndarray, hold_band: float, init_w: np.ndarray | None = None) -> np.ndarray:
    """Cost-gated L1 deadband: emit exact previous target (HOLD, 0 fee) when move <= hold_band."""
    W_sim = normalize_simplex(W_raw)
    if hold_band <= 1e-9 or len(W_sim) == 0:
        return W_sim
    out = np.empty_like(W_sim)
    cur = normalize_simplex(init_w[None, :])[0] if init_w is not None else W_sim[0].copy()
    if init_w is None:
        out[0] = cur
        start_t = 1
    else:
        start_t = 0
    for t in range(start_t, len(W_sim)):
        if float(np.sum(np.abs(W_sim[t] - cur))) > hold_band:
            cur = W_sim[t].copy()
        out[t] = cur
    return out


def crash_prob_to_weights(
    p_crash: np.ndarray,
    usual_rate: float,
    move_band: float = 0.20,
    n_assets: int = 3,
    init_btc_w: float | None = None,
) -> np.ndarray:
    """Exact Round 15 inverse-risk exposure rule: min(1, train_rate / p_hat), remainder in TBILL."""
    p_safe = np.clip(np.asarray(p_crash, dtype=np.float64), 1e-4, 1.0 - 1e-4)
    target_risky = np.clip(float(usual_rate) / p_safe, 0.0, 1.0)
    out_r = np.empty_like(target_risky)
    cur = float(target_risky[0]) if init_btc_w is None else float(init_btc_w)
    for t in range(len(target_risky)):
        if t == 0 and init_btc_w is None:
            out_r[t] = cur
            continue
        if abs(float(target_risky[t]) - cur) >= move_band:
            cur = float(target_risky[t])
        out_r[t] = cur
    if n_assets == 2:
        return np.column_stack([out_r, 1.0 - out_r])
    return np.column_stack([out_r, np.zeros_like(out_r), 1.0 - out_r])


def diff_portfolio_loss(
    W: torch.Tensor,
    R: torch.Tensor,
    W_teacher: torch.Tensor,
    cost_vec: torch.Tensor,
    lam_dd: float = 1.5,
    alpha_teacher: float = 0.30,
) -> torch.Tensor:
    """Hybrid differentiable self-financing log-wealth + drawdown + cost-aware teacher KL loss."""
    B, L, A = W.shape
    prev_gross = W[:, :-1, :] * (1.0 + R[:, :-1, :])
    w_prev_drift = prev_gross / prev_gross.sum(dim=-1, keepdim=True).clamp(min=1e-6)
    diff_w = W[:, 1:, :] - w_prev_drift
    step_cost = (torch.sqrt(diff_w * diff_w + 1e-10) * cost_vec.view(1, 1, A)).sum(dim=-1)
    init_cost = (W[:, 0, :] * cost_vec.view(1, A)).sum(dim=-1, keepdim=True)
    tot_cost = torch.cat([init_cost, step_cost], dim=1)

    rp = (W * R).sum(dim=-1)
    g = torch.log((1.0 + rp - tot_cost).clamp(min=0.05))
    cum = torch.cumsum(g, dim=1)
    zero_pad = torch.zeros((B, 1), dtype=cum.dtype, device=cum.device)
    peaks = torch.cummax(torch.cat([zero_pad, cum], dim=1), dim=1).values[:, 1:]
    dd = peaks - cum

    ann_g = (252.0 / float(L)) * g.sum(dim=1).mean()
    dd_pen = (dd * dd).mean()
    down_pen = torch.clamp(-g, min=0.0).pow(2).mean() * 126.0
    ce_teacher = -(W_teacher * torch.log(W.clamp(min=1e-6))).sum(dim=-1).mean()
    return -ann_g + lam_dd * dd_pen + down_pen + alpha_teacher * ce_teacher


def compute_cluster_purity(bmu_idx: np.ndarray, w_teacher: np.ndarray, n_units: int) -> float:
    """Weighted dominant-asset regime purity across self-organized prototype clusters."""
    best_asset = np.argmax(w_teacher, axis=1)
    total = len(best_asset)
    if total == 0:
        return 0.0
    correct = 0
    for k in range(n_units):
        m = bmu_idx == k
        cnt = int(m.sum())
        if cnt > 0:
            counts = np.bincount(best_asset[m], minlength=w_teacher.shape[1])
            correct += int(counts.max())
    return float(correct / total)


# ---------------------------------------------------------------------------
# 1. KOHONEN_KSOM_REGIME (2D Kohonen Self-Organizing Map + Conscience + Policy Head)
# ---------------------------------------------------------------------------

def fit_kohonen_ksom(
    X_tr: np.ndarray,
    W_teach: np.ndarray,
    y_crash: np.ndarray,
    params: dict[str, Any],
    seed: int,
    mechanism_enabled: bool = True,
    homeostasis: bool = True,
    target_mode: str = "multi_asset_utility",
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    g_size = int(params.get("grid_size", 6))
    k_units = g_size * g_size
    n_samples, d_in = X_tr.shape

    coords = np.array([(r, c) for r in range(g_size) for c in range(g_size)], dtype=np.float64)
    grid_dist2 = np.sum((coords[:, None, :] - coords[None, :, :]) ** 2, axis=-1)
    grid_manhattan = np.sum(np.abs(coords[:, None, :] - coords[None, :, :]), axis=-1)

    # Deterministic prototype initialization from empirical distribution + small Gaussian jitter
    replace = n_samples < k_units
    init_ix = rng.choice(n_samples, size=k_units, replace=replace)
    protos = X_tr[init_ix].copy() + 0.10 * rng.standard_normal((k_units, d_in))
    win_freq = np.full(k_units, 1.0 / k_units, dtype=np.float64)

    if mechanism_enabled:
        epochs = 18
        total_steps = epochs * n_samples
        eta0, eta1 = 0.35, 0.02
        sig0, sig1 = max(g_size / 2.0, 1.5), 0.60
        gamma_c = 1.5 if homeostasis else 0.0
        beta_c = 0.005
        step = 0
        for _ in range(epochs):
            perm = rng.permutation(n_samples)
            for idx in perm:
                x = X_tr[idx]
                frac = step / max(total_steps - 1, 1)
                eta = eta0 * ((eta1 / eta0) ** frac)
                sig = sig0 * ((sig1 / sig0) ** frac)
                d2 = np.sum((protos - x[None, :]) ** 2, axis=1)
                if homeostasis:
                    biased = d2 - gamma_c * (1.0 / k_units - win_freq)
                    bmu = int(np.argmin(biased))
                else:
                    bmu = int(np.argmin(d2))
                win_freq = (1.0 - beta_c) * win_freq + beta_c * (np.arange(k_units) == bmu)
                nb = np.exp(-grid_dist2[bmu] / (2.0 * sig * sig))[:, None]
                protos += eta * nb * (x[None, :] - protos)
                step += 1

    # Compute topological error, quantization error, and RBF readout design matrix
    d2_all = np.sum((X_tr[:, None, :] - protos[None, :, :]) ** 2, axis=2)
    order2 = np.argpartition(d2_all, kth=1, axis=1)[:, :2]
    # Ensure exact 1st and 2nd BMU ordering
    first_is_0 = d2_all[np.arange(n_samples), order2[:, 0]] <= d2_all[np.arange(n_samples), order2[:, 1]]
    bmu1 = np.where(first_is_0, order2[:, 0], order2[:, 1])
    bmu2 = np.where(first_is_0, order2[:, 1], order2[:, 0])

    q_err = float(np.mean(np.sqrt(np.maximum(d2_all[np.arange(n_samples), bmu1], 0.0))))
    topo_err = float(np.mean(grid_manhattan[bmu1, bmu2] > 1.0))
    counts = np.bincount(bmu1, minlength=k_units).astype(np.float64)
    probs = counts / max(counts.sum(), 1.0)
    dead_units = int(np.sum(probs < 0.001))
    nz = probs[probs > 1e-12]
    entropy_norm = float(-np.sum(nz * np.log(nz)) / max(np.log(k_units), 1e-9))

    rho2 = max(float(np.median(d2_all[np.arange(n_samples), bmu1])) * 1.6, 0.5)
    act = np.exp(-d2_all / (2.0 * rho2))
    if homeostasis:
        act = act / (np.sum(act, axis=1, keepdims=True) + 1e-8)

    design = np.column_stack([act, np.ones(n_samples, dtype=np.float64)])
    reg_eye = 1.0 * np.eye(k_units + 1, dtype=np.float64)
    reg_eye[-1, -1] = 0.05

    n_out = W_teach.shape[1]
    if target_mode == "crash_hazard_binary":
        y_log_odds = np.log(np.clip(y_crash * 0.90 + 0.05, 1e-3, 1.0 - 1e-3) / (1.0 - np.clip(y_crash * 0.90 + 0.05, 1e-3, 1.0 - 1e-3)))
        w_readout = np.linalg.solve(design.T @ design + reg_eye, design.T @ y_log_odds)[:, None]
        usual_rate = float(np.mean(y_crash))
    else:
        log_target = np.log(np.clip(W_teach, 1e-3, 1.0))
        log_target -= log_target.mean(axis=1, keepdims=True)
        w_readout = np.linalg.solve(design.T @ design + reg_eye, design.T @ log_target)
        usual_rate = 0.0

    purity = compute_cluster_purity(bmu1, W_teach, k_units)
    telemetry = {
        "grid_shape": [g_size, g_size],
        "nodes": int(k_units),
        "edges": int(2 * g_size * (g_size - 1)),
        "quantization_error": q_err,
        "topographic_error": topo_err,
        "dead_units": dead_units,
        "win_entropy_norm": entropy_norm,
        "regime_cluster_purity": purity,
        "active_parameters": int(k_units * d_in + (k_units + 1) * (1 if target_mode == "crash_hazard_binary" else n_out)),
    }
    return {
        "kind": "KOHONEN_KSOM_REGIME",
        "protos": protos,
        "rho2": rho2,
        "w_readout": w_readout,
        "homeostasis": homeostasis,
        "target_mode": target_mode,
        "usual_rate": usual_rate,
        "hold_band": float(params.get("hold_band", 0.08)),
        "n_out": n_out,
        "telemetry": telemetry,
    }


def predict_kohonen_ksom(
    model: dict[str, Any],
    X_te: np.ndarray,
    W_teach_full: np.ndarray | None = None,
    te_start_idx: int = 0,
    horizon: int = 21,
    kappa_online: float = 0.0,
    init_w: np.ndarray | None = None,
) -> np.ndarray:
    protos = model["protos"].copy()
    w_read = model["w_readout"].copy()
    rho2 = float(model["rho2"])
    homeo = bool(model["homeostasis"])
    t_mode = model["target_mode"]
    n_te = len(X_te)
    n_out = int(model["n_out"])

    if t_mode == "crash_hazard_binary":
        p_hat = np.empty(n_te, dtype=np.float64)
        for t in range(n_te):
            x = X_te[t]
            d2 = np.sum((protos - x[None, :]) ** 2, axis=1)
            act = np.exp(-d2 / (2.0 * rho2))
            if homeo:
                act = act / (act.sum() + 1e-8)
            feat = np.append(act, 1.0)
            p_hat[t] = 1.0 / (1.0 + np.exp(-float(np.clip((feat @ w_read)[0], -12.0, 12.0))))
            if kappa_online > 0.0:
                bmu = int(np.argmin(d2))
                protos[bmu] += 0.08 * kappa_online * (x - protos[bmu])
        init_b = float(init_w[0]) if init_w is not None else None
        return crash_prob_to_weights(p_hat, model["usual_rate"], move_band=0.20, n_assets=n_out, init_btc_w=init_b)

    W_raw = np.empty((n_te, n_out), dtype=np.float64)
    for t in range(n_te):
        # Strictly causal post-maturity online update from label matured AT current step t (m = global_t - horizon)
        if kappa_online > 0.0 and W_teach_full is not None:
            m_idx = te_start_idx + t - horizon
            if 0 <= m_idx < len(W_teach_full) and np.all(np.isfinite(W_teach_full[m_idx])):
                m_local = t - horizon
                if m_local >= 0:
                    xm = X_te[m_local]
                    d2m = np.sum((protos - xm[None, :]) ** 2, axis=1)
                    am = np.exp(-d2m / (2.0 * rho2))
                    if homeo:
                        am = am / (am.sum() + 1e-8)
                    fm = np.append(am, 1.0)
                    logits_m = np.clip(fm @ w_read, -12.0, 12.0)
                    logits_m -= logits_m.max()
                    pm = np.exp(logits_m) / np.sum(np.exp(logits_m))
                    grad = np.outer(fm, W_teach_full[m_idx] - pm)
                    w_read += 0.15 * kappa_online * grad

        x = X_te[t]
        d2 = np.sum((protos - x[None, :]) ** 2, axis=1)
        act = np.exp(-d2 / (2.0 * rho2))
        if homeo:
            act = act / (act.sum() + 1e-8)
        feat = np.append(act, 1.0)
        logits = np.clip(feat @ w_read, -12.0, 12.0)
        logits -= logits.max()
        ex = np.exp(logits)
        W_raw[t] = ex / ex.sum()

        if kappa_online > 0.0:
            bmu = int(np.argmin(d2))
            protos[bmu] += 0.08 * kappa_online * (x - protos[bmu])

    return apply_hold_deadband(W_raw, model["hold_band"], init_w=init_w)


# ---------------------------------------------------------------------------
# 2. GROWING_NEURAL_GAS_POLICY (Fritzke Growing Neural Gas + Dynamic Graph Readout)
# ---------------------------------------------------------------------------

def _graph_components_and_cycles(adj: np.ndarray) -> tuple[int, int]:
    n_v = len(adj)
    if n_v == 0:
        return 0, 0
    seen = np.zeros(n_v, dtype=bool)
    comps = 0
    for start in range(n_v):
        if not seen[start]:
            comps += 1
            stack = [start]
            seen[start] = True
            while stack:
                u = stack.pop()
                for v in np.flatnonzero(adj[u] > 0):
                    if not seen[v]:
                        seen[v] = True
                        stack.append(int(v))
    n_edges = int(np.sum(adj > 0) // 2)
    betti1 = max(0, n_edges - n_v + comps)
    return comps, betti1


def fit_growing_neural_gas(
    X_tr: np.ndarray,
    W_teach: np.ndarray,
    y_crash: np.ndarray,
    params: dict[str, Any],
    seed: int,
    mechanism_enabled: bool = True,
    homeostasis: bool = True,
    target_mode: str = "multi_asset_utility",
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    max_nodes = int(params.get("max_nodes", 24))
    lam_ins = int(params.get("lambda_insert", 60))
    max_age = int(params.get("max_age", 40))
    n_samples, d_in = X_tr.shape

    nodes_inserted = 0
    edges_pruned = 0
    isolated_removed = 0

    if not mechanism_enabled:
        # Matched static counterpart: fixed max_nodes random prototypes in a static ring graph
        init_ix = rng.choice(n_samples, size=max_nodes, replace=n_samples < max_nodes)
        protos = X_tr[init_ix].copy() + 0.10 * rng.standard_normal((max_nodes, d_in))
        adj = np.zeros((max_nodes, max_nodes), dtype=np.float64)
        for idx_k in range(max_nodes):
            nxt = (idx_k + 1) % max_nodes
            adj[idx_k, nxt] = 1.0
            adj[nxt, idx_k] = 1.0
    else:
        # True Fritzke GNG starting from 4 prototype nodes
        init_ix = rng.choice(n_samples, size=4, replace=n_samples < 4)
        protos_list = [X_tr[i].copy() + 0.08 * rng.standard_normal(d_in) for i in init_ix]
        adj_mat = np.zeros((4, 4), dtype=bool)
        age_mat = np.zeros((4, 4), dtype=np.int64)
        for idx_k in range(4):
            nxt = (idx_k + 1) % 4
            adj_mat[idx_k, nxt] = adj_mat[nxt, idx_k] = True
        err_vec = np.zeros(4, dtype=np.float64)
        win_vec = np.full(4, 0.25, dtype=np.float64)

        eps_b, eps_n = 0.12, 0.015
        alpha_sp, d_err = 0.50, 0.995
        total_pres = max(14 * n_samples, 3000)

        for step in range(1, total_pres + 1):
            idx = int(rng.integers(n_samples))
            x = X_tr[idx]
            cur_k = len(protos_list)
            p_arr = np.asarray(protos_list, dtype=np.float64)
            d2 = np.sum((p_arr - x[None, :]) ** 2, axis=1)
            score_sel = d2 - (1.0 * (1.0 / cur_k - win_vec) if homeostasis else 0.0)
            ord2 = np.argsort(score_sel)
            s1, s2 = int(ord2[0]), int(ord2[1])

            win_vec = 0.995 * win_vec + 0.005 * (np.arange(cur_k) == s1)

            # Increment age of all edges incident to s1
            nbrs = np.flatnonzero(adj_mat[s1])
            age_mat[s1, nbrs] += 1
            age_mat[nbrs, s1] += 1

            # Accumulate quantization + teacher-dispersion error
            err_vec[s1] += float(d2[s1])

            # Adapt s1 and its topological neighbors
            protos_list[s1] = protos_list[s1] + eps_b * (x - protos_list[s1])
            for nb in nbrs:
                protos_list[int(nb)] = protos_list[int(nb)] + eps_n * (x - protos_list[int(nb)])

            # Connect/refresh edge (s1, s2)
            adj_mat[s1, s2] = adj_mat[s2, s1] = True
            age_mat[s1, s2] = age_mat[s2, s1] = 0

            # Prune edges exceeding max_age
            aged = adj_mat & (age_mat > max_age)
            n_aged = int(np.sum(aged) // 2)
            if n_aged > 0:
                edges_pruned += n_aged
                adj_mat[aged] = False
                age_mat[aged] = 0

            # Remove isolated neurons (keep at least 4 nodes)
            degrees = adj_mat.sum(axis=1)
            if cur_k > 4 and np.any(degrees == 0):
                keep = degrees > 0
                if int(keep.sum()) < 4:
                    keep[:4] = True
                removed_now = int((~keep).sum())
                if removed_now > 0:
                    isolated_removed += removed_now
                    keep_ix = np.flatnonzero(keep)
                    protos_list = [protos_list[i] for i in keep_ix]
                    adj_mat = adj_mat[np.ix_(keep_ix, keep_ix)]
                    age_mat = age_mat[np.ix_(keep_ix, keep_ix)]
                    err_vec = err_vec[keep_ix]
                    win_vec = win_vec[keep_ix]
                    win_vec /= max(win_vec.sum(), 1e-9)

            # Insert new neuron every lam_ins presentations near highest accumulated error
            cur_k = len(protos_list)
            if step % lam_ins == 0 and cur_k < max_nodes:
                q = int(np.argmax(err_vec))
                q_nbrs = np.flatnonzero(adj_mat[q])
                if len(q_nbrs) > 0:
                    f = int(q_nbrs[int(np.argmax(err_vec[q_nbrs]))])
                    new_proto = 0.5 * (protos_list[q] + protos_list[f])
                    protos_list.append(new_proto)
                    new_k = cur_k + 1
                    new_adj = np.zeros((new_k, new_k), dtype=bool)
                    new_age = np.zeros((new_k, new_k), dtype=np.int64)
                    new_adj[:cur_k, :cur_k] = adj_mat
                    new_age[:cur_k, :cur_k] = age_mat
                    new_adj[q, f] = new_adj[f, q] = False
                    new_age[q, f] = new_age[f, q] = 0
                    r_idx = cur_k
                    new_adj[q, r_idx] = new_adj[r_idx, q] = True
                    new_adj[f, r_idx] = new_adj[r_idx, f] = True
                    err_vec[q] *= alpha_sp
                    err_vec[f] *= alpha_sp
                    err_vec = np.append(err_vec, err_vec[q])
                    win_vec = np.append(win_vec, 1.0 / new_k)
                    win_vec /= win_vec.sum()
                    adj_mat, age_mat = new_adj, new_age
                    nodes_inserted += 1

            err_vec *= d_err

        protos = np.asarray(protos_list, dtype=np.float64)
        adj = adj_mat.astype(np.float64)

    k_final = len(protos)
    deg = adj.sum(axis=1, keepdims=True)
    norm_adj = np.where(deg > 0, adj / np.maximum(deg, 1.0), 0.0)

    d2_all = np.sum((X_tr[:, None, :] - protos[None, :, :]) ** 2, axis=2)
    bmu = np.argmin(d2_all, axis=1)
    q_err = float(np.mean(np.sqrt(np.maximum(d2_all[np.arange(n_samples), bmu], 0.0))))
    rho2 = max(float(np.median(d2_all[np.arange(n_samples), bmu])) * 1.6, 0.5)

    act = np.exp(-d2_all / (2.0 * rho2))
    # 1-step graph diffusion readout over learned GNG topology
    phi = 0.75 * act + 0.25 * (act @ norm_adj.T)
    if homeostasis:
        phi = phi / (np.sum(phi, axis=1, keepdims=True) + 1e-8)

    design = np.column_stack([phi, np.ones(n_samples, dtype=np.float64)])
    reg_eye = 1.0 * np.eye(k_final + 1, dtype=np.float64)
    reg_eye[-1, -1] = 0.05

    n_out = W_teach.shape[1]
    if target_mode == "crash_hazard_binary":
        p_clip = np.clip(y_crash * 0.90 + 0.05, 1e-3, 1.0 - 1e-3)
        y_lo = np.log(p_clip / (1.0 - p_clip))
        w_readout = np.linalg.solve(design.T @ design + reg_eye, design.T @ y_lo)[:, None]
        usual_rate = float(np.mean(y_crash))
    else:
        log_target = np.log(np.clip(W_teach, 1e-3, 1.0))
        log_target -= log_target.mean(axis=1, keepdims=True)
        w_readout = np.linalg.solve(design.T @ design + reg_eye, design.T @ log_target)
        usual_rate = 0.0

    comps, betti1 = _graph_components_and_cycles(adj)
    purity = compute_cluster_purity(bmu, W_teach, k_final)
    telemetry = {
        "init_nodes": 4 if mechanism_enabled else k_final,
        "final_nodes": int(k_final),
        "final_edges": int(np.sum(adj > 0) // 2),
        "nodes_inserted": int(nodes_inserted),
        "edges_pruned_by_age": int(edges_pruned),
        "isolated_nodes_removed": int(isolated_removed),
        "connected_components": int(comps),
        "betti1_cycles": int(betti1),
        "quantization_error": q_err,
        "regime_cluster_purity": purity,
        "active_parameters": int(k_final * d_in + (k_final + 1) * (1 if target_mode == "crash_hazard_binary" else n_out)),
    }
    return {
        "kind": "GROWING_NEURAL_GAS_POLICY",
        "protos": protos,
        "norm_adj": norm_adj,
        "rho2": rho2,
        "w_readout": w_readout,
        "homeostasis": homeostasis,
        "target_mode": target_mode,
        "usual_rate": usual_rate,
        "hold_band": float(params.get("hold_band", 0.08)),
        "n_out": n_out,
        "telemetry": telemetry,
    }


def predict_growing_neural_gas(
    model: dict[str, Any],
    X_te: np.ndarray,
    W_teach_full: np.ndarray | None = None,
    te_start_idx: int = 0,
    horizon: int = 21,
    kappa_online: float = 0.0,
    init_w: np.ndarray | None = None,
) -> np.ndarray:
    protos = model["protos"].copy()
    norm_adj = model["norm_adj"]
    w_read = model["w_readout"].copy()
    rho2 = float(model["rho2"])
    homeo = bool(model["homeostasis"])
    t_mode = model["target_mode"]
    n_te = len(X_te)
    n_out = int(model["n_out"])

    def _phi_single(x_row: np.ndarray, p_cur: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        d2 = np.sum((p_cur - x_row[None, :]) ** 2, axis=1)
        act = np.exp(-d2 / (2.0 * rho2))
        phi = 0.75 * act + 0.25 * (norm_adj @ act)
        if homeo:
            phi = phi / (phi.sum() + 1e-8)
        return np.append(phi, 1.0), d2

    if t_mode == "crash_hazard_binary":
        p_hat = np.empty(n_te, dtype=np.float64)
        for t in range(n_te):
            feat, d2 = _phi_single(X_te[t], protos)
            p_hat[t] = 1.0 / (1.0 + np.exp(-float(np.clip((feat @ w_read)[0], -12.0, 12.0))))
            if kappa_online > 0.0:
                bmu = int(np.argmin(d2))
                protos[bmu] += 0.08 * kappa_online * (X_te[t] - protos[bmu])
        init_b = float(init_w[0]) if init_w is not None else None
        return crash_prob_to_weights(p_hat, model["usual_rate"], move_band=0.20, n_assets=n_out, init_btc_w=init_b)

    W_raw = np.empty((n_te, n_out), dtype=np.float64)
    for t in range(n_te):
        if kappa_online > 0.0 and W_teach_full is not None:
            m_idx = te_start_idx + t - horizon
            m_local = t - horizon
            if 0 <= m_idx < len(W_teach_full) and m_local >= 0 and np.all(np.isfinite(W_teach_full[m_idx])):
                fm, _ = _phi_single(X_te[m_local], protos)
                lm = np.clip(fm @ w_read, -12.0, 12.0)
                lm -= lm.max()
                pm = np.exp(lm) / np.sum(np.exp(lm))
                w_read += 0.15 * kappa_online * np.outer(fm, W_teach_full[m_idx] - pm)

        feat, d2 = _phi_single(X_te[t], protos)
        logits = np.clip(feat @ w_read, -12.0, 12.0)
        logits -= logits.max()
        ex = np.exp(logits)
        W_raw[t] = ex / ex.sum()

        if kappa_online > 0.0:
            bmu = int(np.argmin(d2))
            protos[bmu] += 0.08 * kappa_online * (X_te[t] - protos[bmu])

    return apply_hold_deadband(W_raw, model["hold_band"], init_w=init_w)


# ---------------------------------------------------------------------------
# 3. FASTWEIGHT_OJA_HOMEOSTATIC (Slow Weights + Oja Fast Memory + Homeostasis)
# ---------------------------------------------------------------------------

class FastWeightOjaNet(nn.Module):
    def __init__(
        self,
        d_in: int,
        n_out: int,
        hidden: int = 16,
        eta_fast: float = 0.08,
        decay_fast: float = 0.88,
        homeostasis: bool = True,
    ):
        super().__init__()
        self.d_in = d_in
        self.n_out = n_out
        self.hidden = hidden
        self.eta_fast = float(eta_fast)
        self.decay_fast = float(decay_fast)
        self.homeostasis = bool(homeostasis)

        self.slow = nn.Linear(d_in, hidden)
        self.alpha = nn.Parameter(torch.full((hidden, d_in), 0.12))
        self.head = nn.Linear(hidden, n_out)
        self.stay_gate = nn.Linear(hidden, 1)
        nn.init.constant_(self.stay_gate.bias, 1.0)

    def forward_sequence(
        self,
        x_seq: torch.Tensor,
        a_init: torch.Tensor | None = None,
        w_init: torch.Tensor | None = None,
        record_norms: bool = False,
    ) -> tuple[torch.Tensor, torch.Tensor, dict[str, Any]]:
        # x_seq: [B, L, D]
        bsz, seq_len, _ = x_seq.shape
        A_mat = (
            torch.zeros((bsz, self.hidden, self.d_in), dtype=x_seq.dtype, device=x_seq.device)
            if a_init is None
            else a_init
        )
        prev_w = (
            torch.full((bsz, self.n_out), 1.0 / max(self.n_out, 1), dtype=x_seq.dtype, device=x_seq.device)
            if w_init is None
            else w_init
        )

        outs = []
        frob_list = []
        spec_list = []
        stay_list = []

        for t in range(seq_len):
            xt = x_seq[:, t, :]
            fast_drive = torch.einsum("bhd,hd,bd->bh", A_mat, self.alpha, xt)
            raw_h = torch.tanh(self.slow(xt) + fast_drive)
            ht = divisive_homeostasis_torch(raw_h, self.homeostasis)

            logits = self.head(ht)
            if self.n_out == 1:
                wt = logits
            else:
                prop_w = F.softmax(logits, dim=-1)
                stay = torch.sigmoid(self.stay_gate(ht))
                stay_list.append(float(stay.detach().mean()))
                wt = stay * prev_w + (1.0 - stay) * prop_w
                prev_w = wt
            outs.append(wt)

            if self.eta_fast > 0.0:
                # Causal Oja associative update: dA = eta * h * (x^T - h * A)
                oja_delta = ht.unsqueeze(-1) * (xt.unsqueeze(1) - ht.unsqueeze(-1) * A_mat)
                A_next = self.decay_fast * A_mat + self.eta_fast * oja_delta
                if self.homeostasis:
                    f_norm = torch.sqrt((A_next * A_next).sum(dim=(-2, -1)).clamp(min=1e-12))
                    cap = (f_norm / 2.5).clamp(min=1.0).view(bsz, 1, 1)
                    A_mat = A_next / cap
                else:
                    A_mat = A_next

            if record_norms:
                with torch.no_grad():
                    frob_list.append(float(torch.linalg.matrix_norm(A_mat, ord="fro").mean()))
                    spec_list.append(float(torch.linalg.matrix_norm(A_mat, ord=2).mean()))

        stats = {
            "frob_norms": frob_list,
            "spectral_norms": spec_list,
            "stay_gate_mean": float(np.mean(stay_list)) if stay_list else 0.0,
        }
        return torch.stack(outs, dim=1), A_mat, stats


# ---------------------------------------------------------------------------
# 4. SELFSURGERY_GROW_PRUNE (Neuron Mitosis + Synaptic Pruning + Isolated Removal)
# ---------------------------------------------------------------------------

class SelfSurgeryNet(nn.Module):
    def __init__(
        self,
        d_in: int,
        n_out: int,
        max_hidden: int = 32,
        init_hidden: int = 12,
        homeostasis: bool = True,
    ):
        super().__init__()
        self.d_in = d_in
        self.n_out = n_out
        self.max_hidden = max_hidden
        self.homeostasis = bool(homeostasis)

        self.fc_in = nn.Linear(d_in, max_hidden)
        self.fc_out = nn.Linear(max_hidden, n_out)
        self.register_buffer("live", torch.arange(max_hidden) < init_hidden)
        self.register_buffer("in_mask", torch.ones((max_hidden, d_in), dtype=torch.bool))
        self.register_buffer("out_mask", torch.ones((n_out, max_hidden), dtype=torch.bool))

        self.grad_acc: list[torch.Tensor] = []
        self.util_acc: list[torch.Tensor] = []
        self.mitosis_splits = 0
        self.utility_prunes = 0
        self.synaptic_cuts = 0
        self.isolated_removed = 0

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        live_f = self.live.to(x.dtype)
        w_in = self.fc_in.weight * self.in_mask.to(x.dtype) * live_f[:, None]
        b_in = self.fc_in.bias * live_f
        raw_h = torch.tanh(F.linear(x, w_in, b_in)) * live_f
        h = divisive_homeostasis_torch(raw_h, self.homeostasis) * live_f
        self._last_act = h.detach().abs().mean(dim=tuple(range(h.ndim - 1)))
        w_out = self.fc_out.weight * self.out_mask.to(x.dtype) * live_f[None, :]
        logits = F.linear(h, w_out, self.fc_out.bias)
        return logits if self.n_out == 1 else F.softmax(logits, dim=-1)

    @torch.no_grad()
    def record_step(self) -> None:
        if self.fc_in.weight.grad is not None:
            self.grad_acc.append(self.fc_in.weight.grad.detach().clone())
            out_mag = (self.fc_out.weight.detach().abs() * self.out_mask.float()).sum(dim=0)
            self.util_acc.append(self._last_act * out_mag)

    @torch.no_grad()
    def surgery_cycle(self, split_var_ratio: float, prune_quantile: float, gen: torch.Generator) -> None:
        if len(self.grad_acc) < 2:
            self.grad_acc.clear()
            self.util_acc.clear()
            return
        g_stack = torch.stack(self.grad_acc, dim=0)
        u_mean = torch.stack(self.util_acc, dim=0).mean(dim=0)
        self.grad_acc.clear()
        self.util_acc.clear()

        # 1. Synaptic magnitude-gradient pruning on active units
        imp = (self.fc_in.weight.abs() * g_stack.abs().mean(dim=0))
        active_syn = self.in_mask & self.live[:, None]
        if int(active_syn.sum()) > 24:
            q_thr = float(torch.quantile(imp[active_syn], prune_quantile))
            to_cut = active_syn & (imp < q_thr)
            cut_cnt = int(to_cut.sum())
            if cut_cnt > 0:
                self.in_mask[to_cut] = False
                self.synaptic_cuts += cut_cnt

        # 2. Low-utility unit pruning (keep >= 6 active neurons)
        live_ix = torch.where(self.live)[0]
        if len(live_ix) > 6:
            med_u = float(u_mean[self.live].median())
            low_u = self.live & (u_mean < 0.20 * med_u)
            top_keep = u_mean.argsort(descending=True)[:6]
            low_u[top_keep] = False
            n_pruned = int(low_u.sum())
            if n_pruned > 0:
                self.live[low_u] = False
                self.utility_prunes += n_pruned

        # 3. Explicit isolated-neuron removal (in-degree == 0 or out-degree == 0)
        in_deg = self.in_mask.sum(dim=1)
        out_deg = self.out_mask.sum(dim=0)
        isolated = self.live & ((in_deg == 0) | (out_deg == 0))
        if int((self.live & ~isolated).sum()) >= 4 and int(isolated.sum()) > 0:
            self.isolated_removed += int(isolated.sum())
            self.live[isolated] = False

        # 4. Function-preserving mitosis of high-gradient-variance overloaded neurons
        if self.live.any():
            g_var = g_stack.var(dim=0, unbiased=False).sum(dim=1)
            med_v = float(g_var[self.live].median())
            overload = self.live & (g_var > split_var_ratio * max(med_v, 1e-12))
            free_slots = torch.where(~self.live)[0]
            cand_parents = g_var.masked_fill(~overload, -1.0).argsort(descending=True)
            n_split = min(2, int(overload.sum()), len(free_slots))
            for idx_s in range(n_split):
                src = int(cand_parents[idx_s])
                dst = int(free_slots[idx_s])
                self.live[dst] = True
                self.in_mask[dst] = self.in_mask[src].clone()
                self.out_mask[:, dst] = self.out_mask[:, src].clone()
                jitter = 0.03 * torch.randn(self.d_in, generator=gen, dtype=self.fc_in.weight.dtype)
                self.fc_in.weight[dst] = self.fc_in.weight[src] + jitter
                self.fc_in.bias[dst] = self.fc_in.bias[src]
                self.fc_out.weight[:, src] *= 0.5
                self.fc_out.weight[:, dst] = self.fc_out.weight[:, src].clone()
                self.mitosis_splits += 1


# ---------------------------------------------------------------------------
# 5. MORPHACT_BASIS_POLICY (Learnable 5-Basis Mixture + L0/SET Edge Rewiring)
# ---------------------------------------------------------------------------

class MorphActBasisNet(nn.Module):
    def __init__(
        self,
        d_in: int,
        n_out: int,
        hidden: int = 20,
        mechanism_enabled: bool = True,
        homeostasis: bool = True,
    ):
        super().__init__()
        self.d_in = d_in
        self.n_out = n_out
        self.hidden = hidden
        self.mechanism_enabled = bool(mechanism_enabled)
        self.homeostasis = bool(homeostasis)

        self.fc_in = nn.Linear(d_in, hidden)
        self.fc_out = nn.Linear(hidden, n_out)
        self.edge_logits = nn.Parameter(torch.full((hidden, d_in), 0.25))
        self.basis_logits = nn.Parameter(torch.zeros((hidden, 5)))
        self.register_buffer("static_mask", torch.ones((hidden, d_in), dtype=torch.float32))
        self.rewired_total = 0
        self.l0_term = torch.tensor(0.0)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.mechanism_enabled:
            soft_g = torch.sigmoid(5.0 * self.edge_logits)
            hard_g = (soft_g > 0.5).to(x.dtype)
            gate = hard_g + (soft_g - soft_g.detach())
            self.l0_term = soft_g.mean()
            w_eff = self.fc_in.weight * gate
            z = F.linear(x, w_eff, self.fc_in.bias)
            bases = torch.stack(
                [
                    F.relu(z),
                    torch.tanh(z),
                    torch.sin(z) * torch.exp(-0.25 * z * z),
                    z / (1.0 + z.abs()),
                    z * torch.sigmoid(z),
                ],
                dim=-1,
            )
            mix_w = F.softmax(4.0 * self.basis_logits, dim=-1)
            raw_h = (bases * mix_w).sum(dim=-1)
        else:
            self.l0_term = torch.tensor(0.0, dtype=x.dtype, device=x.device)
            w_eff = self.fc_in.weight * self.static_mask.to(x.dtype)
            raw_h = F.relu(F.linear(x, w_eff, self.fc_in.bias))

        h = divisive_homeostasis_torch(raw_h, self.homeostasis)
        logits = self.fc_out(h)
        return logits if self.n_out == 1 else F.softmax(logits, dim=-1)

    @torch.no_grad()
    def rewire_cycle(self, rewire_frac: float, gen: torch.Generator) -> None:
        if not self.mechanism_enabled or rewire_frac <= 0.0:
            return
        active = self.edge_logits > 0.0
        dormant = ~active
        n_act = int(active.sum())
        n_dorm = int(dormant.sum())
        k_swap = min(max(1, int(rewire_frac * n_act)), max(0, n_act - 20), n_dorm)
        if k_swap <= 0:
            return
        scores = self.fc_in.weight.abs()
        act_ix = torch.where(active.view(-1))[0]
        weak_order = scores.view(-1)[act_ix].argsort()[:k_swap]
        drop_flat = act_ix[weak_order]

        dorm_ix = torch.where(dormant.view(-1))[0]
        perm = torch.randperm(len(dorm_ix), generator=gen)[:k_swap]
        grow_flat = dorm_ix[perm]

        self.edge_logits.view(-1)[drop_flat] = -0.35
        self.edge_logits.view(-1)[grow_flat] = 0.35
        self.fc_in.weight.view(-1)[grow_flat] = 0.04 * torch.randn(
            k_swap, generator=gen, dtype=self.fc_in.weight.dtype
        )
        self.rewired_total += int(k_swap)


# ---------------------------------------------------------------------------
# 6. MODULAR_SPLIT_ROUTER (Competitive Specialist Modules + Mitosis + Top-2 Router)
# ---------------------------------------------------------------------------

class ModularSplitRouterNet(nn.Module):
    def __init__(
        self,
        d_in: int,
        n_out: int,
        max_modules: int = 6,
        init_modules: int = 2,
        mod_hidden: int = 8,
        mechanism_enabled: bool = True,
        homeostasis: bool = True,
    ):
        super().__init__()
        self.d_in = d_in
        self.n_out = n_out
        self.max_modules = max_modules
        self.mod_hidden = mod_hidden
        self.mechanism_enabled = bool(mechanism_enabled)
        self.homeostasis = bool(homeostasis)

        start_m = init_modules if mechanism_enabled else 3
        self.register_buffer("live", torch.arange(max_modules) < start_m)
        self.register_buffer("conscience_bias", torch.zeros(max_modules))

        self.mod_in_w = nn.Parameter(torch.randn(max_modules, mod_hidden, d_in) * (1.0 / (d_in ** 0.5)))
        self.mod_in_b = nn.Parameter(torch.zeros(max_modules, mod_hidden))
        self.mod_out_w = nn.Parameter(torch.randn(max_modules, n_out, mod_hidden) * 0.08)
        self.mod_out_b = nn.Parameter(torch.zeros(max_modules, n_out))
        self.router = nn.Linear(d_in, max_modules)

        self.traffic_acc: list[torch.Tensor] = []
        self.loss_acc: list[torch.Tensor] = []
        self.module_splits = 0
        self.module_prunes = 0
        self.entropy_bonus = torch.tensor(0.0)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        orig_shape = x.shape[:-1]
        x_flat = x.reshape(-1, self.d_in)
        n_rows = x_flat.shape[0]

        # Specialist hidden activations [N, M, H]
        pre = torch.einsum("nd,mhd->nmh", x_flat, self.mod_in_w) + self.mod_in_b.unsqueeze(0)
        h = torch.tanh(pre)
        h = divisive_homeostasis_torch(h, self.homeostasis)
        mod_logits = torch.einsum("nmh,moh->nmo", h, self.mod_out_w) + self.mod_out_b.unsqueeze(0)

        live_mask = self.live
        n_live = int(live_mask.sum())

        if not self.mechanism_enabled:
            route = live_mask.to(x.dtype).unsqueeze(0).expand(n_rows, -1) / max(n_live, 1)
            self.entropy_bonus = torch.tensor(0.0, dtype=x.dtype, device=x.device)
        else:
            r_logits = self.router(x_flat) + (self.conscience_bias if self.homeostasis else 0.0)
            r_logits = r_logits.masked_fill(~live_mask.unsqueeze(0), -1e9)
            if n_live > 2:
                top_vals, top_ix = torch.topk(r_logits, k=2, dim=-1)
                masked = torch.full_like(r_logits, -1e9)
                masked.scatter_(1, top_ix, top_vals)
                route = F.softmax(masked, dim=-1)
            else:
                route = F.softmax(r_logits, dim=-1)
            mean_r = route.mean(dim=0).clamp(min=1e-8)
            self.entropy_bonus = -(mean_r[live_mask] * torch.log(mean_r[live_mask])).sum()

        self._last_route = route.detach()
        self._last_mod_logits = mod_logits.detach()

        if self.n_out == 1:
            out = (route.unsqueeze(-1) * mod_logits).sum(dim=1)
        else:
            mod_probs = F.softmax(mod_logits, dim=-1)
            out = (route.unsqueeze(-1) * mod_probs).sum(dim=1)
        return out.reshape(*orig_shape, self.n_out)

    @torch.no_grad()
    def record_step(self, target_flat: torch.Tensor) -> None:
        if not self.mechanism_enabled:
            return
        route = self._last_route
        traffic = route.sum(dim=0)
        self.traffic_acc.append(traffic)
        if self.homeostasis:
            share = traffic / max(float(traffic.sum()), 1.0)
            target_share = 1.0 / max(int(self.live.sum()), 1)
            self.conscience_bias[self.live] += 0.04 * (target_share - share[self.live])

        if self.n_out == 1:
            y = target_flat.reshape(-1, 1, 1).expand_as(self._last_mod_logits)
            err = F.binary_cross_entropy_with_logits(self._last_mod_logits, y, reduction="none").squeeze(-1)
        else:
            probs = F.softmax(self._last_mod_logits, dim=-1).clamp(min=1e-6)
            err = -(target_flat.unsqueeze(1) * torch.log(probs)).sum(dim=-1)
        self.loss_acc.append((route * err).sum(dim=0))

    @torch.no_grad()
    def split_prune_cycle(self, min_traffic: float, gen: torch.Generator) -> None:
        if not self.mechanism_enabled or not self.traffic_acc:
            self.traffic_acc.clear()
            self.loss_acc.clear()
            return
        mass = torch.stack(self.traffic_acc, dim=0).sum(dim=0)
        avg_loss = torch.stack(self.loss_acc, dim=0).sum(dim=0) / mass.clamp(min=1.0)
        self.traffic_acc.clear()
        self.loss_acc.clear()

        share = mass / mass.sum().clamp(min=1e-8)
        if int(self.live.sum()) > 2:
            drop = self.live & (share < min_traffic)
            keep_top2 = share.argsort(descending=True)[:2]
            drop[keep_top2] = False
            n_drop = int(drop.sum())
            if n_drop > 0:
                self.live[drop] = False
                self.module_prunes += n_drop

        if (~self.live).any():
            src = int(avg_loss.masked_fill(~self.live, -1e9).argmax())
            if float(avg_loss[src]) > float(avg_loss[self.live].mean()):
                dst = int(torch.where(~self.live)[0][0])
                self.live[dst] = True
                self.mod_in_w[dst] = self.mod_in_w[src] + 0.03 * torch.randn(
                    self.mod_in_w[src].shape, generator=gen, dtype=self.mod_in_w.dtype
                )
                self.mod_in_b[dst] = self.mod_in_b[src].clone()
                self.mod_out_w[dst] = self.mod_out_w[src] + 0.02 * torch.randn(
                    self.mod_out_w[src].shape, generator=gen, dtype=self.mod_out_w.dtype
                )
                self.mod_out_b[dst] = self.mod_out_b[src].clone()
                self.router.weight[dst] = self.router.weight[src] + 0.03 * torch.randn(
                    self.d_in, generator=gen, dtype=self.router.weight.dtype
                )
                self.router.bias[src] -= float(np.log(2.0))
                self.router.bias[dst] = self.router.bias[src].clone()
                self.conscience_bias[dst] = self.conscience_bias[src].clone()
                self.module_splits += 1


# ---------------------------------------------------------------------------
# 8. Companion: PLASTIC_REWIRING_TDNN (Causal 63d Dilated Conv1d + SET Rewiring)
# ---------------------------------------------------------------------------

class PlasticRewiringTDNN(nn.Module):
    def __init__(
        self,
        d_channels: int,
        n_out: int,
        channels: int = 16,
        sparsity: float = 0.40,
        mechanism_enabled: bool = True,
        homeostasis: bool = True,
        seed: int = 0,
    ):
        super().__init__()
        self.d_channels = d_channels
        self.n_out = n_out
        self.channels = channels
        self.sparsity = float(sparsity)
        self.mechanism_enabled = bool(mechanism_enabled)
        self.homeostasis = bool(homeostasis)
        self.dilations = (1, 3, 9)

        self.conv1 = nn.Conv1d(d_channels, channels, kernel_size=3)
        self.conv2 = nn.Conv1d(channels, channels, kernel_size=3)
        self.conv3 = nn.Conv1d(channels, channels, kernel_size=3)
        self.head = nn.Linear(channels * 2, n_out)

        gen = torch.Generator()
        gen.manual_seed(seed + 777)
        self.register_buffer("m1", (torch.rand(self.conv1.weight.shape, generator=gen) >= sparsity).float())
        self.register_buffer("m2", (torch.rand(self.conv2.weight.shape, generator=gen) >= sparsity).float())
        self.register_buffer("m3", (torch.rand(self.conv3.weight.shape, generator=gen) >= sparsity).float())
        for m in (self.m1, self.m2, self.m3):
            if float(m.sum()) < 4:
                m.fill_(1.0)
        self.synapses_reborn = 0

    def _causal_conv(self, x: torch.Tensor, conv: nn.Conv1d, mask: torch.Tensor, dilation: int) -> torch.Tensor:
        pad = (3 - 1) * dilation
        x_pad = F.pad(x, (pad, 0))
        return F.conv1d(x_pad, conv.weight * mask.to(x.dtype), conv.bias, dilation=dilation)

    def forward_full_sequence(self, x_seq: torch.Tensor) -> torch.Tensor:
        # x_seq: [B, T, C_in] -> causal output at every step t in 0..T-1
        z = x_seq.transpose(1, 2)  # [B, C_in, T]
        h1 = torch.tanh(self._causal_conv(z, self.conv1, self.m1, self.dilations[0]))
        h2 = torch.tanh(self._causal_conv(h1, self.conv2, self.m2, self.dilations[1])) + h1
        h3 = torch.tanh(self._causal_conv(h2, self.conv3, self.m3, self.dilations[2])) + h2

        # Causal 63-step average pooling + instantaneous state
        csum = torch.cat([torch.zeros_like(h3[:, :, :1]), torch.cumsum(h3, dim=2)], dim=2)
        t_len = h3.shape[2]
        idx = torch.arange(t_len, device=h3.device)
        lo = torch.clamp(idx + 1 - 63, min=0)
        counts = (idx + 1 - lo).view(1, 1, t_len).to(h3.dtype)
        win_mean = (csum[:, :, idx + 1] - csum[:, :, lo]) / counts

        feat = torch.cat([h3.transpose(1, 2), win_mean.transpose(1, 2)], dim=-1)
        feat = divisive_homeostasis_torch(feat, self.homeostasis)
        logits = self.head(feat)
        return logits if self.n_out == 1 else F.softmax(logits, dim=-1)

    @torch.no_grad()
    def rewire_cycle(self, rewire_frac: float, gen: torch.Generator) -> None:
        if not self.mechanism_enabled or rewire_frac <= 0.0:
            return
        for conv, mask in ((self.conv1, self.m1), (self.conv2, self.m2), (self.conv3, self.m3)):
            act_ix = torch.where(mask.view(-1) > 0.5)[0]
            dorm_ix = torch.where(mask.view(-1) <= 0.5)[0]
            k_swap = min(max(1, int(rewire_frac * len(act_ix))), max(0, len(act_ix) - 6), len(dorm_ix))
            if k_swap <= 0:
                continue
            weak = conv.weight.detach().abs().view(-1)[act_ix].argsort()[:k_swap]
            drop_f = act_ix[weak]
            grow_f = dorm_ix[torch.randperm(len(dorm_ix), generator=gen)[:k_swap]]
            mask.view(-1)[drop_f] = 0.0
            mask.view(-1)[grow_f] = 1.0
            conv.weight.view(-1)[grow_f] = 0.04 * torch.randn(k_swap, generator=gen, dtype=conv.weight.dtype)
            self.synapses_reborn += int(k_swap)


# ---------------------------------------------------------------------------
# PyTorch End-to-End Differentiable Trainer & Predictor (Architectures 3, 4, 5, 6, 8)
# ---------------------------------------------------------------------------

def fit_torch_architecture(
    arch: str,
    X_tr: np.ndarray,
    X_seq_tr: np.ndarray | None,
    R_tr: np.ndarray,
    W_teach: np.ndarray,
    y_crash: np.ndarray,
    params: dict[str, Any],
    seed: int,
    cost_vec: np.ndarray = COST,
    mechanism_enabled: bool = True,
    homeostasis: bool = True,
    target_mode: str = "multi_asset_utility",
) -> dict[str, Any]:
    torch.manual_seed(seed)
    gen = torch.Generator()
    gen.manual_seed(seed + 101)
    rng = np.random.default_rng(seed + 202)

    n_samples, d_in = X_tr.shape
    n_out = 1 if target_mode == "crash_hazard_binary" else W_teach.shape[1]
    lam_dd = float(params.get("lam_dd", 1.5))

    if arch == "FASTWEIGHT_OJA_HOMEOSTATIC":
        eta_use = float(params.get("eta_fast", 0.08)) if mechanism_enabled else 0.0
        net: nn.Module = FastWeightOjaNet(
            d_in=d_in,
            n_out=n_out,
            hidden=16,
            eta_fast=eta_use,
            decay_fast=float(params.get("decay_fast", 0.88)),
            homeostasis=homeostasis,
        )
        steps, chunk_len = 90, min(64, max(16, n_samples // 3))
    elif arch == "SELFSURGERY_GROW_PRUNE":
        init_h = 12 if mechanism_enabled else 16
        net = SelfSurgeryNet(d_in=d_in, n_out=n_out, max_hidden=32, init_hidden=init_h, homeostasis=homeostasis)
        if not mechanism_enabled:
            with torch.no_grad():
                keep_m = torch.rand((32, d_in), generator=gen) >= 0.25
                net.in_mask.copy_(keep_m)
        steps, chunk_len = 100, min(64, max(16, n_samples // 3))
    elif arch == "MORPHACT_BASIS_POLICY":
        net = MorphActBasisNet(
            d_in=d_in,
            n_out=n_out,
            hidden=20,
            mechanism_enabled=mechanism_enabled,
            homeostasis=homeostasis,
        )
        if not mechanism_enabled:
            with torch.no_grad():
                net.static_mask.copy_((torch.rand((20, d_in), generator=gen) >= 0.45).float())
        steps, chunk_len = 100, min(64, max(16, n_samples // 3))
    elif arch == "MODULAR_SPLIT_ROUTER":
        net = ModularSplitRouterNet(
            d_in=d_in,
            n_out=n_out,
            max_modules=6,
            init_modules=2,
            mod_hidden=8,
            mechanism_enabled=mechanism_enabled,
            homeostasis=homeostasis,
        )
        steps, chunk_len = 100, min(64, max(16, n_samples // 3))
    elif arch == "PLASTIC_REWIRING_TDNN":
        assert X_seq_tr is not None
        net = PlasticRewiringTDNN(
            d_channels=X_seq_tr.shape[1],
            n_out=n_out,
            channels=16,
            sparsity=float(params.get("sparsity", 0.35)),
            mechanism_enabled=mechanism_enabled,
            homeostasis=homeostasis,
            seed=seed,
        )
        steps, chunk_len = 90, min(128, max(32, n_samples // 2))
    else:
        raise ValueError(f"Unsupported torch architecture: {arch}")

    x_t = torch.from_numpy(X_tr.astype(np.float32))
    r_t = torch.from_numpy(R_tr.astype(np.float32))
    wt_t = torch.from_numpy(W_teach.astype(np.float32))
    yc_t = torch.from_numpy(y_crash.astype(np.float32))
    c_t = torch.from_numpy(cost_vec.astype(np.float32))
    xseq_t = torch.from_numpy(X_seq_tr.astype(np.float32)) if X_seq_tr is not None else None

    opt = torch.optim.Adam(net.parameters(), lr=0.004, weight_decay=1e-4)
    batch_chunks = 8

    for step in range(steps):
        max_start = max(1, n_samples - chunk_len)
        starts = rng.integers(0, max_start, size=batch_chunks)

        if arch == "PLASTIC_REWIRING_TDNN":
            assert xseq_t is not None
            full_out = net.forward_full_sequence(xseq_t.unsqueeze(0)).squeeze(0)
            b_out = torch.stack([full_out[s : s + chunk_len] for s in starts], dim=0)
        elif arch == "FASTWEIGHT_OJA_HOMEOSTATIC":
            b_x = torch.stack([x_t[s : s + chunk_len] for s in starts], dim=0)
            b_out, _, _ = net.forward_sequence(b_x)
        else:
            b_x = torch.stack([x_t[s : s + chunk_len] for s in starts], dim=0)
            b_out = net(b_x)

        if target_mode == "crash_hazard_binary":
            b_y = torch.stack([yc_t[s : s + chunk_len] for s in starts], dim=0)
            loss = F.binary_cross_entropy_with_logits(b_out.squeeze(-1), b_y)
        else:
            b_r = torch.stack([r_t[s : s + chunk_len] for s in starts], dim=0)
            b_wt = torch.stack([wt_t[s : s + chunk_len] for s in starts], dim=0)
            loss = diff_portfolio_loss(b_out, b_r, b_wt, c_t, lam_dd=lam_dd)

        if arch == "MORPHACT_BASIS_POLICY" and mechanism_enabled:
            loss = loss + float(params.get("l0_pen", 0.01)) * net.l0_term
        elif arch == "MODULAR_SPLIT_ROUTER" and mechanism_enabled:
            loss = loss - float(params.get("entropy_reg", 0.01)) * net.entropy_bonus

        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 2.0)

        if arch == "SELFSURGERY_GROW_PRUNE" and mechanism_enabled:
            net.record_step()
        elif arch == "MODULAR_SPLIT_ROUTER" and mechanism_enabled:
            if target_mode == "crash_hazard_binary":
                tgt_f = torch.stack([yc_t[s : s + chunk_len] for s in starts], dim=0).reshape(-1)
            else:
                tgt_f = torch.stack([wt_t[s : s + chunk_len] for s in starts], dim=0).reshape(-1, n_out)
            net.record_step(tgt_f)

        opt.step()

        if mechanism_enabled:
            if arch == "SELFSURGERY_GROW_PRUNE" and step % 25 == 24 and step < steps - 5:
                net.surgery_cycle(
                    float(params.get("split_var_ratio", 1.4)),
                    float(params.get("prune_quantile", 0.10)),
                    gen,
                )
            elif arch == "MORPHACT_BASIS_POLICY" and step % 25 == 24 and step < steps - 5:
                net.rewire_cycle(float(params.get("rewire_frac", 0.10)), gen)
            elif arch == "MODULAR_SPLIT_ROUTER" and step % 25 == 24 and step < steps - 5:
                net.split_prune_cycle(float(params.get("min_traffic", 0.08)), gen)
            elif arch == "PLASTIC_REWIRING_TDNN" and step % 30 == 29 and step < steps - 5:
                net.rewire_cycle(float(params.get("rewire_frac", 0.10)), gen)

    net.eval()
    if hasattr(net, "l0_term"):
        net.l0_term = torch.tensor(0.0)
    if hasattr(net, "entropy_bonus"):
        net.entropy_bonus = torch.tensor(0.0)
    telemetry = _extract_torch_telemetry(arch, net, x_t, xseq_t, mechanism_enabled)
    return {
        "kind": arch,
        "net": net,
        "target_mode": target_mode,
        "usual_rate": float(np.mean(y_crash)) if target_mode == "crash_hazard_binary" else 0.0,
        "n_out": W_teach.shape[1],
        "telemetry": telemetry,
    }


@torch.no_grad()
def _extract_torch_telemetry(
    arch: str,
    net: nn.Module,
    x_t: torch.Tensor,
    xseq_t: torch.Tensor | None,
    mechanism_enabled: bool,
) -> dict[str, Any]:
    sample_x = x_t[-min(len(x_t), 512) :]
    if arch == "FASTWEIGHT_OJA_HOMEOSTATIC":
        _, _, st = net.forward_sequence(sample_x.unsqueeze(0), record_norms=True)
        sp = st["spectral_norms"]
        fr = st["frob_norms"]
        return {
            "hidden_units": int(net.hidden),
            "trace_spectral_norm_mean": float(np.mean(sp)) if sp else 0.0,
            "trace_spectral_norm_max": float(np.max(sp)) if sp else 0.0,
            "trace_frobenius_mean": float(np.mean(fr)) if fr else 0.0,
            "alpha_gain_norm": float(torch.linalg.matrix_norm(net.alpha, ord="fro")),
            "stay_gate_mean": st["stay_gate_mean"],
            "active_parameters": int(sum(p.numel() for p in net.parameters())),
        }
    if arch == "SELFSURGERY_GROW_PRUNE":
        live = net.live
        in_e = int((net.in_mask & live[:, None]).sum())
        out_e = int((net.out_mask & live[None, :]).sum())
        n_act_u = int(live.sum())
        return {
            "init_units": 12 if mechanism_enabled else 16,
            "final_active_units": n_act_u,
            "active_input_edges": in_e,
            "active_output_edges": out_e,
            "mitosis_splits": int(net.mitosis_splits),
            "utility_prunes": int(net.utility_prunes),
            "synaptic_cuts": int(net.synaptic_cuts),
            "isolated_units_removed": int(net.isolated_removed),
            "active_parameters": int(in_e + out_e + n_act_u + net.fc_out.bias.numel()),
        }
    if arch == "MORPHACT_BASIS_POLICY":
        if mechanism_enabled:
            mix = F.softmax(4.0 * net.basis_logits, dim=-1).cpu().numpy()
            dom = mix.argmax(axis=1)
            dom_counts = {MORPH_BASIS_NAMES[b]: int((dom == b).sum()) for b in range(5)}
            mean_shares = {MORPH_BASIS_NAMES[b]: float(mix[:, b].mean()) for b in range(5)}
            mask_mat = (torch.sigmoid(5.0 * net.edge_logits) > 0.5).float()
        else:
            dom_counts = {MORPH_BASIS_NAMES[b]: (net.hidden if b == 0 else 0) for b in range(5)}
            mean_shares = {MORPH_BASIS_NAMES[b]: (1.0 if b == 0 else 0.0) for b in range(5)}
            mask_mat = net.static_mask
        act_edges = int((mask_mat > 0.5).sum())
        tot_edges = int(mask_mat.numel())
        hub_scores = (net.fc_in.weight.abs() * mask_mat).sum(dim=0).cpu().numpy()
        top_hubs = [int(i) for i in np.argsort(hub_scores)[::-1][:5]]
        return {
            "hidden_units": int(net.hidden),
            "basis_mean_shares": mean_shares,
            "dominant_basis_counts": dom_counts,
            "active_edges": act_edges,
            "total_possible_edges": tot_edges,
            "edge_density": float(act_edges / max(tot_edges, 1)),
            "rewired_edges_total": int(net.rewired_total),
            "top_input_hubs": top_hubs,
            "active_parameters": int(act_edges + net.hidden + net.fc_out.weight.numel() + net.fc_out.bias.numel() + (net.basis_logits.numel() if mechanism_enabled else 0)),
        }
    if arch == "MODULAR_SPLIT_ROUTER":
        _ = net(sample_x)
        route = net._last_route.mean(dim=0).cpu().numpy()
        live_np = net.live.cpu().numpy()
        r_live = np.maximum(route[live_np], 1e-12)
        r_live /= r_live.sum()
        ent = float(-np.sum(r_live * np.log(r_live)))
        mod_pref = F.softmax(net.mod_out_b, dim=-1).cpu().numpy().tolist() if net.n_out > 1 else []
        n_m = int(live_np.sum())
        return {
            "init_modules": 2 if mechanism_enabled else 3,
            "final_active_modules": n_m,
            "module_traffic_shares": [float(x) for x in route.tolist()],
            "routing_entropy": ent,
            "module_splits": int(net.module_splits),
            "module_prunes": int(net.module_prunes),
            "specialist_asset_bias": mod_pref,
            "active_parameters": int(n_m * (net.mod_hidden * net.d_in + net.mod_hidden + net.n_out * net.mod_hidden + net.n_out) + (net.d_in + 1) * n_m),
        }
    if arch == "PLASTIC_REWIRING_TDNN":
        act_syn = int((net.m1 > 0.5).sum() + (net.m2 > 0.5).sum() + (net.m3 > 0.5).sum())
        tot_syn = int(net.m1.numel() + net.m2.numel() + net.m3.numel())
        return {
            "channels": int(net.channels),
            "dilations": list(net.dilations),
            "receptive_field_sessions": 89,
            "active_synapses": act_syn,
            "total_conv_synapses": tot_syn,
            "synapse_density": float(act_syn / max(tot_syn, 1)),
            "synapses_reborn_total": int(net.synapses_reborn),
            "active_parameters": int(act_syn + 3 * net.channels + net.head.weight.numel() + net.head.bias.numel()),
        }
    return {}


def predict_torch_architecture(
    model: dict[str, Any],
    X_te: np.ndarray,
    X_seq_full: np.ndarray | None = None,
    te_start_idx: int = 0,
    te_end_idx: int = 0,
    W_teach_full: np.ndarray | None = None,
    horizon: int = 21,
    kappa_online: float = 0.0,
    fast_state: tuple[torch.Tensor | None, torch.Tensor | None] | None = None,
    init_w: np.ndarray | None = None,
    record_fast_norms: bool = False,
) -> tuple[np.ndarray, tuple[torch.Tensor | None, torch.Tensor | None], dict[str, Any]]:
    arch = model["kind"]
    net = model["net"]
    t_mode = model["target_mode"]
    n_out = int(model["n_out"])
    n_te = len(X_te)

    # Identify readout layer for lightweight causal post-maturity online delta rule (kappa_online > 0)
    if arch in ("FASTWEIGHT_OJA_HOMEOSTATIC", "PLASTIC_REWIRING_TDNN"):
        head_layer: nn.Linear | None = net.head
    elif arch in ("SELFSURGERY_GROW_PRUNE", "MORPHACT_BASIS_POLICY"):
        head_layer = net.fc_out
    else:
        head_layer = None

    orig_head_w = head_layer.weight.detach().clone() if (kappa_online > 0.0 and head_layer is not None) else None
    orig_head_b = head_layer.bias.detach().clone() if (kappa_online > 0.0 and head_layer is not None) else None

    extra_stats: dict[str, Any] = {}
    new_fast_state: tuple[torch.Tensor | None, torch.Tensor | None] = (None, None)

    try:
        x_t = torch.from_numpy(X_te.astype(np.float32))
        if arch == "PLASTIC_REWIRING_TDNN":
            assert X_seq_full is not None
            with torch.no_grad():
                x_seq_slice = torch.from_numpy(X_seq_full[:te_end_idx].astype(np.float32)).unsqueeze(0)
                full_pred = net.forward_full_sequence(x_seq_slice).squeeze(0)
                raw_out = full_pred[te_start_idx:te_end_idx].cpu().numpy().astype(np.float64)
        elif arch == "FASTWEIGHT_OJA_HOMEOSTATIC":
            a_in = fast_state[0] if fast_state is not None else None
            w_in = fast_state[1] if fast_state is not None else None
            if kappa_online <= 0.0 or t_mode == "crash_hazard_binary" or W_teach_full is None:
                with torch.no_grad():
                    out_seq, a_end, st = net.forward_sequence(
                        x_t.unsqueeze(0), a_init=a_in, w_init=w_in, record_norms=record_fast_norms
                    )
                    raw_out = out_seq.squeeze(0).cpu().numpy().astype(np.float64)
                    new_fast_state = (a_end.detach(), out_seq[:, -1, :].detach() if t_mode != "crash_hazard_binary" else None)
                    extra_stats = st
            else:
                # Step-by-step causal rollout with post-maturity readout adaptation
                preds = []
                cur_a, cur_w = a_in, w_in
                for t in range(n_te):
                    m_idx = te_start_idx + t - horizon
                    m_loc = t - horizon
                    if 0 <= m_idx < len(W_teach_full) and m_loc >= 0 and np.all(np.isfinite(W_teach_full[m_idx])):
                        xm = x_t[m_loc : m_loc + 1].unsqueeze(0)
                        out_m, _, _ = net.forward_sequence(xm, a_init=cur_a, w_init=cur_w)
                        tgt_m = torch.from_numpy(W_teach_full[m_idx].astype(np.float32)).view(1, 1, n_out)
                        loss_m = -(tgt_m * torch.log(out_m.clamp(min=1e-6))).sum()
                        if head_layer is not None:
                            g_w, g_b = torch.autograd.grad(loss_m, [head_layer.weight, head_layer.bias])
                            with torch.no_grad():
                                head_layer.weight.sub_(0.05 * kappa_online * g_w.clamp(-1.0, 1.0))
                                head_layer.bias.sub_(0.05 * kappa_online * g_b.clamp(-1.0, 1.0))
                    with torch.no_grad():
                        out_1, cur_a, _ = net.forward_sequence(x_t[t : t + 1].unsqueeze(0), a_init=cur_a, w_init=cur_w)
                        cur_w = out_1[:, -1, :].detach()
                        preds.append(out_1.squeeze(0).squeeze(0).cpu().numpy())
                raw_out = np.asarray(preds, dtype=np.float64)
                new_fast_state = (cur_a, cur_w)
        else:
            if kappa_online <= 0.0 or t_mode == "crash_hazard_binary" or W_teach_full is None:
                with torch.no_grad():
                    raw_out = net(x_t).cpu().numpy().astype(np.float64)
            else:
                preds = []
                for t in range(n_te):
                    m_idx = te_start_idx + t - horizon
                    m_loc = t - horizon
                    if 0 <= m_idx < len(W_teach_full) and m_loc >= 0 and np.all(np.isfinite(W_teach_full[m_idx])):
                        out_m = net(x_t[m_loc : m_loc + 1])
                        tgt_m = torch.from_numpy(W_teach_full[m_idx].astype(np.float32)).unsqueeze(0)
                        loss_m = -(tgt_m * torch.log(out_m.clamp(min=1e-6))).sum()
                        if arch == "MODULAR_SPLIT_ROUTER":
                            g_b = torch.autograd.grad(loss_m, [net.mod_out_b])[0]
                            with torch.no_grad():
                                net.mod_out_b.sub_(0.05 * kappa_online * g_b.clamp(-1.0, 1.0))
                        elif head_layer is not None:
                            g_w, g_b = torch.autograd.grad(loss_m, [head_layer.weight, head_layer.bias])
                            with torch.no_grad():
                                head_layer.weight.sub_(0.05 * kappa_online * g_w.clamp(-1.0, 1.0))
                                head_layer.bias.sub_(0.05 * kappa_online * g_b.clamp(-1.0, 1.0))
                    with torch.no_grad():
                        preds.append(net(x_t[t : t + 1]).squeeze(0).cpu().numpy())
                raw_out = np.asarray(preds, dtype=np.float64)
    finally:
        if orig_head_w is not None and head_layer is not None:
            with torch.no_grad():
                head_layer.weight.copy_(orig_head_w)
                assert orig_head_b is not None
                head_layer.bias.copy_(orig_head_b)

    if t_mode == "crash_hazard_binary":
        logits_1d = raw_out.reshape(-1)
        p_crash = 1.0 / (1.0 + np.exp(-np.clip(logits_1d, -12.0, 12.0)))
        init_b = float(init_w[0]) if init_w is not None else None
        return crash_prob_to_weights(p_crash, model["usual_rate"], move_band=0.20, n_assets=n_out, init_btc_w=init_b), new_fast_state, extra_stats

    # Apply light cost deadband for non-recurrent torch heads
    hold_b = 0.04 if arch != "FASTWEIGHT_OJA_HOMEOSTATIC" else 0.03
    return apply_hold_deadband(raw_out, hold_b, init_w=init_w), new_fast_state, extra_stats


# ---------------------------------------------------------------------------
# 7. NEAT_RECURRENT_POLICY (Neuroevolution of Augmenting Cyclic Topologies)
# ---------------------------------------------------------------------------

NEAT_ACT_NAMES = ("tanh", "relu", "sin_damped", "softsign")


def _apply_neat_act(z: np.ndarray, act_ids: np.ndarray) -> np.ndarray:
    out = np.empty_like(z)
    m0 = act_ids == 0
    m1 = act_ids == 1
    m2 = act_ids == 2
    m3 = act_ids == 3
    if np.any(m0):
        out[..., m0] = np.tanh(z[..., m0])
    if np.any(m1):
        out[..., m1] = np.maximum(0.0, z[..., m1])
    if np.any(m2):
        zm = z[..., m2]
        out[..., m2] = np.sin(zm) * np.exp(-0.25 * zm * zm)
    if np.any(m3):
        zm = z[..., m3]
        out[..., m3] = zm / (1.0 + np.abs(zm))
    return out


def _count_directed_cycles_and_recurrent(n_in: int, n_hid: int, n_out: int, edges: list[tuple[int, int, float, bool]]) -> tuple[int, int]:
    """Count recurrent/feedback edges and non-trivial strongly connected components (Tarjan SCC)."""
    total_nodes = n_in + n_hid + n_out
    adj: dict[int, list[int]] = {i: [] for i in range(total_nodes)}
    rec_edges = 0
    for src, dst, _, en in edges:
        if not en:
            continue
        adj[src].append(dst)
        # Edge is recurrent/feedback if from output->hidden/output or hidden_i -> hidden_j with i >= j
        if src >= n_in and (dst <= src or src >= n_in + n_hid):
            rec_edges += 1

    index = 0
    indices: dict[int, int] = {}
    lowlink: dict[int, int] = {}
    stack: list[int] = []
    on_stack: set[int] = set()
    scc_cycles = 0

    def strongconnect(v: int) -> None:
        nonlocal index, scc_cycles
        indices[v] = index
        lowlink[v] = index
        index += 1
        stack.append(v)
        on_stack.add(v)
        for w in adj[v]:
            if w not in indices:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], indices[w])
        if lowlink[v] == indices[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1 or (len(comp) == 1 and comp[0] in adj[comp[0]]):
                scc_cycles += 1

    for node in range(n_in, total_nodes):
        if node not in indices:
            strongconnect(node)
    return rec_edges, scc_cycles


def _compile_neat_matrices(genome: dict[str, Any], d_in: int, n_out: int) -> dict[str, Any]:
    n_hid = int(genome["n_hid"])
    n_state = n_hid + n_out
    w_in = np.zeros((d_in, n_state), dtype=np.float64)
    w_rec = np.zeros((n_state, n_state), dtype=np.float64)
    for src, dst, wt, en in genome["edges"]:
        if not en:
            continue
        if dst < d_in or dst >= d_in + n_state:
            continue
        dst_s = dst - d_in
        if src < d_in:
            w_in[src, dst_s] += wt
        elif src < d_in + n_state:
            w_rec[src - d_in, dst_s] += wt
    return {
        "n_hid": n_hid,
        "n_out": n_out,
        "w_in": w_in,
        "w_rec": w_rec,
        "bias": genome["bias"].copy(),
        "act_ids": genome["act_ids"].copy(),
        "switch_threshold": float(genome["switch_threshold"]),
        "tau": float(genome["tau"]),
    }


def _rollout_neat_compiled(
    comp: dict[str, Any],
    X_arr: np.ndarray,
    homeostasis: bool,
    ticks: int = 4,
    damp: float = 0.65,
    target_mode: str = "multi_asset_utility",
    usual_rate: float = 0.10,
    n_assets: int = 3,
    init_w: np.ndarray | None = None,
) -> tuple[np.ndarray, float]:
    n_rows = len(X_arr)
    n_hid = int(comp["n_hid"])
    n_out = int(comp["n_out"])
    n_state = n_hid + n_out
    w_in = comp["w_in"]
    w_rec = comp["w_rec"]
    bias = comp["bias"]
    act_ids = comp["act_ids"]
    tau = max(float(comp["tau"]), 0.25)

    # Input drive [T, n_state] precomputed once for ultra-fast multi-tick cyclic propagation
    drive_in = X_arr @ w_in + bias[None, :]
    state_mem = np.zeros(n_state, dtype=np.float64)
    logits_out = np.empty((n_rows, n_out), dtype=np.float64)
    max_res = 0.0

    for t in range(n_rows):
        base_d = drive_in[t] + 0.30 * (state_mem @ w_rec)
        v = state_mem.copy()
        for idx_k in range(ticks):
            pre = base_d + (v @ w_rec)
            if n_hid > 0:
                h_act = _apply_neat_act(pre[:n_hid], act_ids)
                if homeostasis:
                    h_act = h_act / max(float(np.mean(np.abs(h_act))), 0.15)
                o_act = np.tanh(pre[n_hid:])
                cand = np.concatenate([h_act, o_act])
            else:
                cand = np.tanh(pre)
            v_next = (1.0 - damp) * v + damp * cand
            if idx_k == ticks - 1:
                max_res = max(max_res, float(np.max(np.abs(v_next - v))))
            v = v_next
        state_mem = v
        logits_out[t] = v[n_hid:] / tau

    if target_mode == "crash_hazard_binary":
        p_crash = 1.0 / (1.0 + np.exp(-np.clip(logits_out[:, 0], -12.0, 12.0)))
        init_b = float(init_w[0]) if init_w is not None else None
        return crash_prob_to_weights(p_crash, usual_rate, move_band=0.20, n_assets=n_assets, init_btc_w=init_b), max_res

    logits_shift = logits_out - logits_out.max(axis=1, keepdims=True)
    ex = np.exp(np.clip(logits_shift, -15.0, 15.0))
    W_prop = ex / ex.sum(axis=1, keepdims=True)
    return apply_hold_deadband(W_prop, comp["switch_threshold"], init_w=init_w), max_res


def _rollout_neat_population_batch(
    pop: list[dict[str, Any]],
    X_arr: np.ndarray,
    d_in: int,
    max_hid: int,
    n_out: int,
    homeostasis: bool,
    ticks: int = 4,
    damp: float = 0.65,
    target_mode: str = "multi_asset_utility",
    usual_rate: float = 0.10,
    n_assets: int = 3,
) -> tuple[list[np.ndarray], np.ndarray]:
    """Vectorized 4-tick cyclic rollout across all P genomes simultaneously (exact parity with scalar)."""
    p_cnt = len(pop)
    n_rows = len(X_arr)
    n_pad = max_hid + n_out

    w_in_b = np.zeros((p_cnt, d_in, n_pad), dtype=np.float64)
    w_rec_b = np.zeros((p_cnt, n_pad, n_pad), dtype=np.float64)
    bias_b = np.zeros((p_cnt, n_pad), dtype=np.float64)
    act_b = np.zeros((p_cnt, max_hid), dtype=np.int64)
    live_h = np.zeros((p_cnt, max_hid), dtype=np.float64)
    n_hid_arr = np.zeros(p_cnt, dtype=np.int64)
    taus = np.empty(p_cnt, dtype=np.float64)
    sw_thrs = np.empty(p_cnt, dtype=np.float64)

    for idx_p, g in enumerate(pop):
        nh = int(g["n_hid"])
        n_hid_arr[idx_p] = nh
        taus[idx_p] = max(float(g["tau"]), 0.25)
        sw_thrs[idx_p] = float(g["switch_threshold"])
        if nh > 0:
            live_h[idx_p, :nh] = 1.0
            bias_b[idx_p, :nh] = g["bias"][:nh]
            act_b[idx_p, :nh] = g["act_ids"]
        bias_b[idx_p, max_hid:] = g["bias"][nh:]
        for src, dst, wt, en in g["edges"]:
            if not en or dst < d_in or dst >= d_in + nh + n_out:
                continue
            dst_slot = (dst - d_in) if (dst - d_in) < nh else (max_hid + (dst - d_in - nh))
            if src < d_in:
                w_in_b[idx_p, src, dst_slot] += wt
            elif src < d_in + nh + n_out:
                src_slot = (src - d_in) if (src - d_in) < nh else (max_hid + (src - d_in - nh))
                w_rec_b[idx_p, src_slot, dst_slot] += wt

    m0 = (act_b == 0) & (live_h > 0.5)
    m1 = (act_b == 1) & (live_h > 0.5)
    m2 = (act_b == 2) & (live_h > 0.5)
    m3 = (act_b == 3) & (live_h > 0.5)
    has_hid = n_hid_arr > 0

    drive_all = np.einsum("td,pds->tps", X_arr, w_in_b) + bias_b[None, :, :]
    state_mem = np.zeros((p_cnt, n_pad), dtype=np.float64)
    logits_all = np.empty((n_rows, p_cnt, n_out), dtype=np.float64)
    max_res = np.zeros(p_cnt, dtype=np.float64)
    h_act = np.zeros((p_cnt, max_hid), dtype=np.float64)
    cand = np.empty((p_cnt, n_pad), dtype=np.float64)
    has_m0 = bool(np.any(m0))
    has_m1 = bool(np.any(m1))
    has_m2 = bool(np.any(m2))
    has_m3 = bool(np.any(m3))
    has_any_hid = bool(np.any(has_hid))
    inv_nhid = 1.0 / np.maximum(n_hid_arr, 1)

    for t in range(n_rows):
        rec_mem = (state_mem[:, None, :] @ w_rec_b)[:, 0, :]
        base_d = drive_all[t] + 0.30 * rec_mem
        v = state_mem
        for idx_k in range(ticks):
            pre = base_d + (v[:, None, :] @ w_rec_b)[:, 0, :]
            if has_any_hid:
                pre_h = pre[:, :max_hid]
                h_act.fill(0.0)
                if has_m0:
                    h_act[m0] = np.tanh(pre_h[m0])
                if has_m1:
                    h_act[m1] = np.maximum(0.0, pre_h[m1])
                if has_m2:
                    z2 = pre_h[m2]
                    h_act[m2] = np.sin(z2) * np.exp(-0.25 * z2 * z2)
                if has_m3:
                    z3 = pre_h[m3]
                    h_act[m3] = z3 / (1.0 + np.abs(z3))
                if homeostasis:
                    denom = np.sum(np.abs(h_act), axis=1) * inv_nhid
                    scale = np.where(has_hid, np.maximum(denom, 0.15), 1.0)[:, None]
                    cand[:, :max_hid] = h_act / scale
                else:
                    cand[:, :max_hid] = h_act
            else:
                cand[:, :max_hid] = 0.0
            cand[:, max_hid:] = np.tanh(pre[:, max_hid:])
            v_next = (1.0 - damp) * v + damp * cand
            if idx_k == ticks - 1:
                max_res = np.maximum(max_res, np.max(np.abs(v_next - v), axis=1))
            v = v_next
        state_mem = v
        logits_all[t] = v[:, max_hid:] / taus[:, None]

    w_list: list[np.ndarray] = []
    for idx_p in range(p_cnt):
        lg_p = logits_all[:, idx_p, :]
        if target_mode == "crash_hazard_binary":
            p_cr = 1.0 / (1.0 + np.exp(-np.clip(lg_p[:, 0], -12.0, 12.0)))
            w_list.append(crash_prob_to_weights(p_cr, usual_rate, move_band=0.20, n_assets=n_assets))
        else:
            lg_sh = lg_p - lg_p.max(axis=1, keepdims=True)
            ex = np.exp(np.clip(lg_sh, -15.0, 15.0))
            w_prop = ex / ex.sum(axis=1, keepdims=True)
            w_list.append(apply_hold_deadband(w_prop, sw_thrs[idx_p]))
    return w_list, max_res


def _neat_fitness(
    W: np.ndarray,
    R_tr: np.ndarray,
    y_crash: np.ndarray,
    cost_vec: np.ndarray,
    lam_dd: float,
    target_mode: str,
) -> float:
    if target_mode == "crash_hazard_binary":
        # Score binary log-likelihood implied by inverse exposure + net protective log-wealth
        r_p = np.sum(W * R_tr, axis=1)
        ch = np.abs(np.diff(W, axis=0, prepend=W[:1]))
        fees = np.sum(ch * cost_vec[None, :], axis=1)
        g = np.log(np.maximum(1.0 + r_p - fees, 0.05))
        cum = np.cumsum(g)
        dd = float(np.max(np.maximum.accumulate(np.r_[0.0, cum])[1:] - cum))
        return float((252.0 / len(g)) * cum[-1] - lam_dd * dd)

    # Fast exact multiplicative/proportional self-financing evaluation on training window
    ch = np.abs(np.diff(W, axis=0, prepend=W[:1]))
    fees = np.sum(ch * cost_vec[None, :], axis=1)
    r_p = np.sum(W * R_tr, axis=1)
    g = np.log(np.maximum(1.0 + r_p - fees, 0.05))
    cum = np.cumsum(g)
    dd = float(np.max(np.maximum.accumulate(np.r_[0.0, cum])[1:] - cum))
    ann_g = (252.0 / max(len(g), 1)) * float(cum[-1])
    return float(ann_g - lam_dd * dd)


def fit_neat_recurrent(
    X_tr: np.ndarray,
    R_tr: np.ndarray,
    W_teach: np.ndarray,
    y_crash: np.ndarray,
    params: dict[str, Any],
    seed: int,
    cost_vec: np.ndarray = COST,
    mechanism_enabled: bool = True,
    homeostasis: bool = True,
    target_mode: str = "multi_asset_utility",
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    n_samples, d_in = X_tr.shape
    n_assets = W_teach.shape[1]
    n_out = 1 if target_mode == "crash_hazard_binary" else n_assets

    pop_size = 48
    generations = 30
    max_hid = 12
    p_add_conn = float(params.get("p_add_conn", 0.25))
    p_add_node = float(params.get("p_add_node", 0.10))
    lam_dd = float(params.get("lam_dd", 1.5))
    usual_rate = float(np.mean(y_crash)) if target_mode == "crash_hazard_binary" else 0.0

    # Use most recent <= 504 training sessions (2 trading years) for evolutionary fitness evaluation
    eval_sl = slice(max(0, n_samples - 504), n_samples)
    X_ev = X_tr[eval_sl]
    R_ev = R_tr[eval_sl]
    yc_ev = y_crash[eval_sl]

    def make_init_genome() -> dict[str, Any]:
        edges: list[tuple[int, int, float, bool]] = []
        # Sparse random initial input-to-output connections (6 inputs per output)
        for out_j in range(n_out):
            srcs = rng.choice(d_in, size=min(6, d_in), replace=False)
            for s in srcs:
                edges.append((int(s), int(d_in + out_j), float(rng.normal(0.0, 0.35)), True))
        return {
            "n_hid": 0,
            "edges": edges,
            "bias": rng.normal(0.0, 0.10, size=n_out),
            "act_ids": np.zeros(0, dtype=np.int64),
            "switch_threshold": float(rng.uniform(0.06, 0.22)) if mechanism_enabled else 0.12,
            "tau": float(rng.uniform(0.7, 1.4)),
        }

    def mutate(g_parent: dict[str, Any]) -> dict[str, Any]:
        n_hid = int(g_parent["n_hid"])
        edges = list(g_parent["edges"])
        bias = g_parent["bias"].copy()
        act_ids = g_parent["act_ids"].copy()
        sw_thr = float(g_parent["switch_threshold"])
        tau = float(g_parent["tau"])

        # Weight mutation
        for idx_e, (s, d, wt, en) in enumerate(edges):
            if rng.random() < 0.75:
                wt = float(np.clip(wt + rng.normal(0.0, 0.18), -2.5, 2.5))
            elif rng.random() < 0.05:
                wt = float(rng.normal(0.0, 0.5))
            if mechanism_enabled and rng.random() < 0.04 and len(edges) > n_out * 2:
                en = not en
            edges[idx_e] = (s, d, wt, en)

        bias = np.clip(bias + rng.normal(0.0, 0.06, size=len(bias)), -2.0, 2.0)
        tau = float(np.clip(tau * np.exp(rng.normal(0.0, 0.08)), 0.35, 2.5))

        if mechanism_enabled:
            sw_thr = float(np.clip(sw_thr + rng.normal(0.0, 0.03), 0.02, 0.45))

            # Structural mutation 1: add_node (splitting an enabled edge)
            en_indices = [i for i, e in enumerate(edges) if e[3]]
            if n_hid < max_hid and en_indices and rng.random() < p_add_node:
                pick = int(rng.choice(en_indices))
                s_old, d_old, w_old, _ = edges[pick]
                edges[pick] = (s_old, d_old, w_old, False)
                # Shift existing output node indices (+1) so hidden nodes occupy [d_in .. d_in + n_hid]
                new_hid_id = d_in + n_hid
                shifted_edges: list[tuple[int, int, float, bool]] = []
                for s, d, wt, en in edges:
                    s2 = s + 1 if s >= new_hid_id else s
                    d2 = d + 1 if d >= new_hid_id else d
                    shifted_edges.append((s2, d2, wt, en))
                d_old_shifted = d_old + 1 if d_old >= new_hid_id else d_old
                s_old_shifted = s_old + 1 if s_old >= new_hid_id else s_old
                shifted_edges.append((s_old_shifted, new_hid_id, 1.0, True))
                shifted_edges.append((new_hid_id, d_old_shifted, w_old, True))
                edges = shifted_edges
                bias = np.insert(bias, n_hid, 0.0)
                act_ids = np.append(act_ids, int(rng.integers(len(NEAT_ACT_NAMES))))
                n_hid += 1

            # Structural mutation 2: add_connection (explicitly allowing cyclic/recurrent edges!)
            if rng.random() < p_add_conn:
                total_nodes = d_in + n_hid + n_out
                src = int(rng.integers(0, total_nodes))
                dst = int(rng.integers(d_in, total_nodes))
                existing = {(e[0], e[1]) for e in edges}
                if (src, dst) not in existing:
                    edges.append((src, dst, float(rng.normal(0.0, 0.35)), True))

            # Prune weak disabled/tiny edges & clean isolated hidden nodes periodically
            if len(edges) > 48:
                edges = [e for e in edges if e[3] or abs(e[2]) > 0.08]

        return {
            "n_hid": n_hid,
            "edges": edges,
            "bias": bias,
            "act_ids": act_ids,
            "switch_threshold": sw_thr,
            "tau": tau,
        }

    pop = [make_init_genome() for _ in range(pop_size)]
    best_genome = pop[0]
    best_fit = -1e18
    best_res = 0.0

    for _ in range(generations):
        fits = np.empty(pop_size, dtype=np.float64)
        buckets: dict[int, list[int]] = {}
        w_batch, residuals = _rollout_neat_population_batch(
            pop,
            X_ev,
            d_in=d_in,
            max_hid=max_hid,
            n_out=n_out,
            homeostasis=homeostasis,
            ticks=4 if mechanism_enabled else 1,
            damp=0.65,
            target_mode=target_mode,
            usual_rate=usual_rate,
            n_assets=n_assets,
        )
        for idx_p, g in enumerate(pop):
            f_raw = _neat_fitness(w_batch[idx_p], R_ev, yc_ev, cost_vec, lam_dd, target_mode)
            fits[idx_p] = f_raw - 0.001 * len([e for e in g["edges"] if e[3]])
            buckets.setdefault(int(g["n_hid"]) // 2, []).append(idx_p)
            if fits[idx_p] > best_fit:
                best_fit = float(fits[idx_p])
                best_genome = g
                best_res = float(residuals[idx_p])

        # Speciated elitism + tournament reproduction
        next_pop: list[dict[str, Any]] = [best_genome]
        for members in buckets.values():
            champ = members[int(np.argmax(fits[members]))]
            if len(next_pop) < pop_size // 3:
                next_pop.append(pop[champ])
        while len(next_pop) < pop_size:
            cands = rng.integers(0, pop_size, size=3)
            winner = int(cands[int(np.argmax(fits[cands]))])
            next_pop.append(mutate(pop[winner]))
        pop = next_pop

    comp_best = _compile_neat_matrices(best_genome, d_in, n_out)
    en_edges = [e for e in best_genome["edges"] if e[3]]
    rec_cnt, scc_cnt = _count_directed_cycles_and_recurrent(d_in, int(best_genome["n_hid"]), n_out, best_genome["edges"])
    n_species = len({int(g["n_hid"]) // 2 for g in pop})

    telemetry = {
        "pop_size": pop_size,
        "generations": generations,
        "hidden_nodes_evolved": int(best_genome["n_hid"]),
        "enabled_edges": len(en_edges),
        "recurrent_cyclic_edges": int(rec_cnt),
        "directed_scc_cycles": int(scc_cnt),
        "relaxation_ticks": 4 if mechanism_enabled else 1,
        "tick_convergence_residual": float(best_res),
        "species_count": int(n_species),
        "evolved_switch_threshold": float(best_genome["switch_threshold"]),
        "active_parameters": int(len(en_edges) + len(best_genome["bias"]) + 2),
    }
    return {
        "kind": "NEAT_RECURRENT_POLICY",
        "compiled": comp_best,
        "homeostasis": homeostasis,
        "mechanism_enabled": mechanism_enabled,
        "target_mode": target_mode,
        "usual_rate": usual_rate,
        "n_assets": n_assets,
        "telemetry": telemetry,
    }


def predict_neat_recurrent(
    model: dict[str, Any],
    X_te: np.ndarray,
    W_teach_full: np.ndarray | None = None,
    te_start_idx: int = 0,
    horizon: int = 21,
    kappa_online: float = 0.0,
    init_w: np.ndarray | None = None,
) -> np.ndarray:
    comp = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in model["compiled"].items()}
    ticks = 4 if model["mechanism_enabled"] else 1
    if kappa_online <= 0.0 or model["target_mode"] == "crash_hazard_binary" or W_teach_full is None:
        w_out, _ = _rollout_neat_compiled(
            comp,
            X_te,
            homeostasis=model["homeostasis"],
            ticks=ticks,
            target_mode=model["target_mode"],
            usual_rate=model["usual_rate"],
            n_assets=model["n_assets"],
            init_w=init_w,
        )
        return w_out

    # Causal post-maturity online output-bias adaptation for NEAT when kappa_online > 0
    n_te = len(X_te)
    n_hid = int(comp["n_hid"])
    n_out = int(comp["n_out"])
    n_state = n_hid + n_out
    state_mem = np.zeros(n_state, dtype=np.float64)
    W_prop = np.empty((n_te, n_out), dtype=np.float64)
    tau = max(float(comp["tau"]), 0.25)

    for t in range(n_te):
        m_idx = te_start_idx + t - horizon
        m_loc = t - horizon
        if 0 <= m_idx < len(W_teach_full) and m_loc >= 0 and np.all(np.isfinite(W_teach_full[m_idx])):
            err_b = W_teach_full[m_idx] - W_prop[m_loc]
            comp["bias"][n_hid:] = np.clip(comp["bias"][n_hid:] + 0.08 * kappa_online * err_b, -2.5, 2.5)

        base_d = X_te[t] @ comp["w_in"] + comp["bias"] + 0.30 * (state_mem @ comp["w_rec"])
        v = state_mem.copy()
        for _ in range(ticks):
            pre = base_d + (v @ comp["w_rec"])
            if n_hid > 0:
                h_act = _apply_neat_act(pre[:n_hid], comp["act_ids"])
                if model["homeostasis"]:
                    h_act = h_act / max(float(np.mean(np.abs(h_act))), 0.15)
                cand = np.concatenate([h_act, np.tanh(pre[n_hid:])])
            else:
                cand = np.tanh(pre)
            v = 0.35 * v + 0.65 * cand
        state_mem = v
        lg = v[n_hid:] / tau
        lg -= lg.max()
        ex = np.exp(np.clip(lg, -15.0, 15.0))
        W_prop[t] = ex / ex.sum()

    return apply_hold_deadband(W_prop, comp["switch_threshold"], init_w=init_w)


# ---------------------------------------------------------------------------
# Unified Single-Refit Dispatcher & Annual Causal Walk-Forward Engine
# ---------------------------------------------------------------------------

def fit_single_refit(
    arch: str,
    X_tr: np.ndarray,
    X_seq_tr: np.ndarray | None,
    R_tr: np.ndarray,
    W_teach: np.ndarray,
    y_crash: np.ndarray,
    params: dict[str, Any],
    seed: int,
    cost_vec: np.ndarray = COST,
    mechanism_enabled: bool = True,
    homeostasis: bool = True,
    target_mode: str = "multi_asset_utility",
) -> dict[str, Any]:
    if arch == "KOHONEN_KSOM_REGIME":
        return fit_kohonen_ksom(
            X_tr, W_teach, y_crash, params, seed,
            mechanism_enabled=mechanism_enabled, homeostasis=homeostasis, target_mode=target_mode,
        )
    if arch == "GROWING_NEURAL_GAS_POLICY":
        return fit_growing_neural_gas(
            X_tr, W_teach, y_crash, params, seed,
            mechanism_enabled=mechanism_enabled, homeostasis=homeostasis, target_mode=target_mode,
        )
    if arch == "NEAT_RECURRENT_POLICY":
        return fit_neat_recurrent(
            X_tr, R_tr, W_teach, y_crash, params, seed, cost_vec=cost_vec,
            mechanism_enabled=mechanism_enabled, homeostasis=homeostasis, target_mode=target_mode,
        )
    return fit_torch_architecture(
        arch, X_tr, X_seq_tr, R_tr, W_teach, y_crash, params, seed, cost_vec=cost_vec,
        mechanism_enabled=mechanism_enabled, homeostasis=homeostasis, target_mode=target_mode,
    )


def run_walkforward_seed(
    arch: str,
    bundle: dict[str, Any],
    params: dict[str, Any],
    seed: int,
    eval_years: tuple[int, ...],
    state_key: str = "X_state",
    horizon: int = 21,
    mechanism_enabled: bool = True,
    homeostasis: bool = True,
    target_mode: str = "multi_asset_utility",
    kappa_online: float = 0.0,
    shuffle_train_seed: int | None = None,
    record_fast_norms: bool = False,
) -> tuple[np.ndarray, dict[int, dict[str, Any]], dict[str, Any]]:
    """Strictly causal annual expanding walk-forward for one deterministic seed.

    For each evaluation year y in eval_years:
      - Cutoff index cut_idx is the last calendar session strictly before Jan 1 of year y.
      - Eligible training samples t in [300, cut_idx) must satisfy maturity_idx[t] <= cut_idx
        (every horizon-H target and return completely matured on or before Dec 31 of y - 1!).
    """
    cal: pd.DatetimeIndex = bundle["cal"]
    n_steps = len(bundle["R_all"])
    X_raw = bundle[state_key][:n_steps]
    X_seq_raw = bundle["X_seq"][:n_steps]
    R_all = bundle["R_all"]
    tgt = bundle["targets_by_h"][horizon]
    W_teach_all = tgt["w_teacher"]
    y_crash_all = tgt["y_crash"]
    mat_idx = tgt["maturity_idx"]

    cal_steps = cal[:n_steps]
    yrs = cal_steps.year.values
    first_idx = int(np.flatnonzero(yrs == eval_years[0])[0])
    last_idx = int(np.flatnonzero(yrs == eval_years[-1])[-1]) + 1

    W_pred = np.zeros((last_idx - first_idx, 3), dtype=np.float64)
    W_pred[:, 2] = 1.0
    telemetry_by_year: dict[int, dict[str, Any]] = {}
    fast_norms_timeline: list[float] = []
    fast_state: tuple[torch.Tensor | None, torch.Tensor | None] = (None, None)
    prev_last_w: np.ndarray | None = None

    for y in eval_years:
        y_rows = np.flatnonzero(yrs == y)
        if len(y_rows) == 0:
            continue
        te_a, te_b = int(y_rows[0]), int(y_rows[-1]) + 1
        cut_idx = te_a - 1  # last price index on or before Dec 31 of year y - 1 (t + H <= cut_idx)

        valid_tr = (
            (np.arange(n_steps) >= 300)
            & (mat_idx <= cut_idx)
            & np.all(np.isfinite(W_teach_all), axis=1)
            & np.isfinite(y_crash_all)
        )
        tr_ix = np.flatnonzero(valid_tr)
        tr_end = int(tr_ix[-1]) + 1
        tr_start = int(tr_ix[0])

        scaler = fit_causal_scaler(X_raw[tr_start:tr_end])
        X_scaled_prefix = apply_causal_scaler(X_raw[:te_b], scaler)

        seq_scaler = fit_causal_scaler(X_seq_raw[tr_start:tr_end])
        X_seq_scaled_prefix = apply_causal_scaler(X_seq_raw[:te_b], seq_scaler)

        X_tr = X_scaled_prefix[tr_start:tr_end]
        X_seq_tr = X_seq_scaled_prefix[tr_start:tr_end]
        R_tr = R_all[tr_start:tr_end].copy()
        W_tr = W_teach_all[tr_start:tr_end].copy()
        yc_tr = y_crash_all[tr_start:tr_end].copy()

        if shuffle_train_seed is not None:
            sh_rng = np.random.default_rng(shuffle_train_seed + 1000 * seed + y)
            perm = sh_rng.permutation(len(R_tr))
            R_tr = R_tr[perm]
            W_tr = W_tr[perm]
            yc_tr = yc_tr[perm]

        run_seed = BASE_SEED + 10_000 * seed + 37 * y
        model = fit_single_refit(
            arch,
            X_tr,
            X_seq_tr,
            R_tr,
            W_tr,
            yc_tr,
            params,
            seed=run_seed,
            cost_vec=COST,
            mechanism_enabled=mechanism_enabled,
            homeostasis=homeostasis,
            target_mode=target_mode,
        )
        telemetry_by_year[y] = model["telemetry"] | {
            "train_rows": int(len(X_tr)),
            "last_train_maturity_date": str(cal[int(mat_idx[tr_end - 1])].date()),
        }

        X_te = X_scaled_prefix[te_a:te_b]
        if arch == "KOHONEN_KSOM_REGIME":
            w_yr = predict_kohonen_ksom(
                model, X_te, W_teach_full=W_teach_all, te_start_idx=te_a,
                horizon=horizon, kappa_online=kappa_online, init_w=prev_last_w,
            )
        elif arch == "GROWING_NEURAL_GAS_POLICY":
            w_yr = predict_growing_neural_gas(
                model, X_te, W_teach_full=W_teach_all, te_start_idx=te_a,
                horizon=horizon, kappa_online=kappa_online, init_w=prev_last_w,
            )
        elif arch == "NEAT_RECURRENT_POLICY":
            w_yr = predict_neat_recurrent(
                model, X_te, W_teach_full=W_teach_all, te_start_idx=te_a,
                horizon=horizon, kappa_online=kappa_online, init_w=prev_last_w,
            )
        else:
            w_yr, fast_state, st_ex = predict_torch_architecture(
                model,
                X_te,
                X_seq_full=X_seq_scaled_prefix,
                te_start_idx=te_a,
                te_end_idx=te_b,
                W_teach_full=W_teach_all,
                horizon=horizon,
                kappa_online=kappa_online,
                fast_state=fast_state,
                init_w=prev_last_w,
                record_fast_norms=record_fast_norms,
            )
            if record_fast_norms and "spectral_norms" in st_ex:
                fast_norms_timeline.extend(st_ex["spectral_norms"])

        W_pred[te_a - first_idx : te_b - first_idx] = w_yr
        prev_last_w = w_yr[-1].copy()

    return W_pred, telemetry_by_year, {"fast_spectral_timeline": fast_norms_timeline}


# ---------------------------------------------------------------------------
# Non-Neural & Linear Reference Benchmarks (Strictly Causal)
# ---------------------------------------------------------------------------

def build_reference_benchmarks(bundle: dict[str, Any], eval_years: tuple[int, ...]) -> dict[str, np.ndarray]:
    """Build 7 non-neural and linear reference benchmarks over the exact eval_years slice."""
    cal = bundle["cal"]
    n_steps = len(bundle["R_all"])
    yrs = cal[:n_steps].year.values
    first_idx = int(np.flatnonzero(yrs == eval_years[0])[0])
    last_idx = int(np.flatnonzero(yrs == eval_years[-1])[-1]) + 1
    T_eval = last_idx - first_idx

    lb = bundle["lb_close"][:n_steps]
    lm = np.log(bundle["p"]["MSCI"].astype(float).values[:n_steps])
    sg_b = bundle["sg_b"][:n_steps]

    out: dict[str, np.ndarray] = {}
    out["Always Bitcoin"] = np.tile(np.array([1.0, 0.0, 0.0]), (T_eval, 1))
    out["Always MSCI World"] = np.tile(np.array([0.0, 1.0, 0.0]), (T_eval, 1))
    out["Always US T-Bills"] = np.tile(np.array([0.0, 0.0, 1.0]), (T_eval, 1))

    # Monthly rebalanced 1/3 equal portfolio (HOLD between first session of each month)
    w_eq = np.empty((T_eval, 3), dtype=np.float64)
    months = cal[first_idx:last_idx].to_period("M")
    cur_eq = np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0], dtype=np.float64)
    for t in range(T_eval):
        if t == 0 or months[t] != months[t - 1]:
            # Tiny deterministic toggle (1e-8 > rebal_tol=1e-9) triggers exact monthly rebalance to 1/3
            eps = 2e-8 if (t // 15) % 2 == 1 else 0.0
            cur_eq = np.array([1.0 / 3.0 + eps, 1.0 / 3.0 - eps, 1.0 / 3.0], dtype=np.float64)
        w_eq[t] = cur_eq
    out["Equal 1/3 Rebalanced"] = w_eq

    # Causal 200-Day Moving Average across BTC / MSCI / TBILL
    ma_b = pd.Series(lb).rolling(200, min_periods=100).mean().values
    ma_m = pd.Series(lm).rolling(200, min_periods=100).mean().values
    w_ma = np.zeros((T_eval, 3), dtype=np.float64)
    for idx_t, g_t in enumerate(range(first_idx, last_idx)):
        b_up = bool(lb[g_t] > ma_b[g_t])
        m_up = bool(lm[g_t] > ma_m[g_t])
        if b_up and m_up:
            w_ma[idx_t] = [0.5, 0.5, 0.0]
        elif b_up:
            w_ma[idx_t] = [1.0, 0.0, 0.0]
        elif m_up:
            w_ma[idx_t] = [0.0, 1.0, 0.0]
        else:
            w_ma[idx_t] = [0.0, 0.0, 1.0]
    out["200-Day Moving Average"] = w_ma

    # Causal Adaptive Volatility Targeting (504d causal median BTC volatility target with 0.10 deadband)
    med_vol = pd.Series(sg_b).rolling(504, min_periods=126).median().values
    raw_vt = np.clip(med_vol / np.maximum(sg_b, 1e-6), 0.0, 1.0)
    w_vt = np.zeros((T_eval, 3), dtype=np.float64)
    cur_b = float(raw_vt[first_idx])
    for idx_t, g_t in enumerate(range(first_idx, last_idx)):
        if idx_t > 0 and abs(float(raw_vt[g_t]) - cur_b) >= 0.10:
            cur_b = float(raw_vt[g_t])
        rem = 1.0 - cur_b
        w_vt[idx_t] = [cur_b, 0.5 * rem, 0.5 * rem]
    out["Adaptive Volatility Targeting"] = w_vt

    # Strictly Causal Annual Static Ridge Policy Baseline on the exact 28 state features
    X_raw = bundle["X_state"][:n_steps]
    tgt21 = bundle["targets_by_h"][21]
    W_teach = tgt21["w_teacher"]
    mat_idx = tgt21["maturity_idx"]
    w_ridge = np.zeros((T_eval, 3), dtype=np.float64)
    prev_r: np.ndarray | None = None
    for y in eval_years:
        y_rows = np.flatnonzero(yrs == y)
        if len(y_rows) == 0:
            continue
        te_a, te_b = int(y_rows[0]), int(y_rows[-1]) + 1
        tr_mask = (np.arange(n_steps) >= 300) & (mat_idx <= te_a - 1) & np.all(np.isfinite(W_teach), axis=1)
        tr_ix = np.flatnonzero(tr_mask)
        tr_s, tr_e = int(tr_ix[0]), int(tr_ix[-1]) + 1
        sc = fit_causal_scaler(X_raw[tr_s:tr_e])
        X_sc = apply_causal_scaler(X_raw[:te_b], sc)
        A = np.column_stack([X_sc[tr_s:tr_e], np.ones(tr_e - tr_s)])
        B = np.column_stack([X_sc[te_a:te_b], np.ones(te_b - te_a)])
        Y_log = np.log(np.clip(W_teach[tr_s:tr_e], 1e-3, 1.0))
        Y_log -= Y_log.mean(axis=1, keepdims=True)
        reg = 10.0 * np.eye(A.shape[1])
        reg[-1, -1] = 0.1
        coef = np.linalg.solve(A.T @ A + reg, A.T @ Y_log)
        lg = np.clip(B @ coef, -12.0, 12.0)
        lg -= lg.max(axis=1, keepdims=True)
        ex = np.exp(lg)
        w_yr = apply_hold_deadband(ex / ex.sum(axis=1, keepdims=True), 0.10, init_w=prev_r)
        w_ridge[te_a - first_idx : te_b - first_idx] = w_yr
        prev_r = w_yr[-1].copy()
    out["Static Ridge Policy Baseline"] = w_ridge
    return out


# ---------------------------------------------------------------------------
# Universal 2-Asset (Risky vs TBILL) Trainer & Predictor for Cross-Market Panels
# ---------------------------------------------------------------------------

def fit_universal_2asset(
    arch: str,
    X_tr: np.ndarray,
    R2_tr: np.ndarray,
    W2_teach: np.ndarray,
    params: dict[str, Any],
    seed: int,
    cost_asset: float,
    cost_bill: float = 0.0002,
) -> tuple[dict[str, Any], tuple[np.ndarray, np.ndarray, np.ndarray]]:
    scaler = fit_causal_scaler(X_tr, min_valid=25)
    X_sc = apply_causal_scaler(X_tr, scaler)
    y_dummy = (R2_tr[:, 0] < -0.04).astype(np.float64)
    c2 = np.array([cost_asset, cost_bill], dtype=np.float64)
    X_seq_2 = X_sc[:, : min(8, X_sc.shape[1])] if arch == "PLASTIC_REWIRING_TDNN" else None
    model = fit_single_refit(
        arch,
        X_sc,
        X_seq_2,
        R2_tr,
        W2_teach,
        y_dummy,
        params,
        seed=seed,
        cost_vec=c2,
        mechanism_enabled=True,
        homeostasis=True,
        target_mode="multi_asset_utility",
    )
    return model, scaler


def predict_universal_2asset(
    model: dict[str, Any],
    scaler: tuple[np.ndarray, np.ndarray, np.ndarray],
    X_te: np.ndarray,
) -> np.ndarray:
    """Return 1D risky-asset allocation w_t in [0, 1] for cross-market transfer."""
    X_sc = apply_causal_scaler(X_te, scaler)
    arch = model["kind"]
    if arch == "KOHONEN_KSOM_REGIME":
        w2 = predict_kohonen_ksom(model, X_sc)
    elif arch == "GROWING_NEURAL_GAS_POLICY":
        w2 = predict_growing_neural_gas(model, X_sc)
    elif arch == "NEAT_RECURRENT_POLICY":
        w2 = predict_neat_recurrent(model, X_sc)
    else:
        x_seq = X_sc[:, : min(8, X_sc.shape[1])] if arch == "PLASTIC_REWIRING_TDNN" else None
        w2, _, _ = predict_torch_architecture(model, X_sc, X_seq_full=x_seq, te_start_idx=0, te_end_idx=len(X_sc))
    return np.clip(np.nan_to_num(w2[:, 0], nan=1.0), 0.0, 1.0)


def run_selforg_smoke_check() -> dict[str, Any]:
    """Zero-data smoke check exercising all 8 neural architectures and ablation toggles."""
    rng = np.random.default_rng(19)
    n_tr, n_te, d_in = 160, 32, 28
    X_tr = rng.standard_normal((n_tr, d_in))
    X_te = rng.standard_normal((n_te, d_in))
    X_seq = rng.standard_normal((n_tr + n_te, 8))
    R_tr = rng.normal(0.0003, 0.015, size=(n_tr, 3))
    R_tr[:, 2] = 0.0001
    W_teach = rng.dirichlet(np.ones(3), size=n_tr)
    y_crash = (rng.random(n_tr) < 0.18).astype(np.float64)

    checked = {}
    for arch in ALL_NEURAL_ARCHS:
        p0 = VALIDATION_GRIDS[arch][0]
        for mech in (True, False):
            m = fit_single_refit(
                arch,
                X_tr,
                X_seq[:n_tr] if arch == "PLASTIC_REWIRING_TDNN" else None,
                R_tr,
                W_teach,
                y_crash,
                p0,
                seed=BASE_SEED + 7,
                mechanism_enabled=mech,
                homeostasis=True,
                target_mode="multi_asset_utility",
            )
            if arch == "KOHONEN_KSOM_REGIME":
                w = predict_kohonen_ksom(m, X_te)
            elif arch == "GROWING_NEURAL_GAS_POLICY":
                w = predict_growing_neural_gas(m, X_te)
            elif arch == "NEAT_RECURRENT_POLICY":
                w = predict_neat_recurrent(m, X_te)
            else:
                w, _, _ = predict_torch_architecture(
                    m, X_te, X_seq_full=X_seq, te_start_idx=n_tr, te_end_idx=n_tr + n_te
                )
            assert w.shape == (n_te, 3), f"{arch} bad output shape {w.shape}"
            assert np.all(np.isfinite(w)) and np.allclose(w.sum(axis=1), 1.0, atol=1e-6)
        checked[arch] = "ok"

    return {
        "status": "ok",
        "mode": "zero-data-check",
        "script": "selforg19.py",
        "primary_architectures": len(PRIMARY_ARCHS),
        "companion_architectures": len(COMPANION_ARCHS),
        "checked": checked,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 19 self-organizing neural architectures smoke check.")
    parser.add_argument("--data-root", default=None, help="Unused in standalone model module; accepted for CLI parity.")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup and model check.")
    args = parser.parse_args()
    if args.check or args.data_root is None:
        print(json.dumps(run_selforg_smoke_check()))
        return
    print(json.dumps(run_selforg_smoke_check()))


if __name__ == "__main__":
    main()
