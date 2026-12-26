#!/usr/bin/env python3
"""Round 17 Part 2: Five end-to-end neural policy network architectures.

Architectures (all trained directly on net-of-cost portfolio actions/weights, never 30d MSE):
  1. DIFF_WEALTH_POLICY      - Differentiable log-wealth & drawdown-penalized simplex MLP
  2. STATEFUL_HYSTERESIS_NET - Position-aware recurrent policy with learned hold/stay gate
  3. TDNN_DIRECT_POLICY      - 63-day dilated causal temporal convolution direct policy
  4. COST_AWARE_Q_POLICY     - Distributional Quantile Fitted Q-Iteration with switching costs
  5. NEAT_TINY_POLICY        - Neuroevolved compact sparse policy graph (<= 20 connections)

All models support:
  - Strict causal annual expanding refits (training returns finish strictly before Jan 1 of year y)
  - 9 deterministic seeds (s = 0..8) with exact CPU reproducibility
  - Both 3-asset Bitcoin policies (BTC, MSCI, TBILL) and 2-asset universal cross-market policies
    (Asset, TBILL) for 98 global markets and 483 survivorship-free crypto pairs
  - Policy surface & evolved graph export for diagnostic inspection
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import warnings
from typing import Any

for _v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from data17 import BASE_SEED, COST

torch.set_num_threads(1)


# ---------------------------------------------------------------------------
# Causal Feature Scaler & Portfolio Differentiable Loss
# ---------------------------------------------------------------------------

def fit_causal_scaler(X: np.ndarray, min_valid: int = 50) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Fit mean/std strictly on training slice X; zero-mask sparse columns."""
    valid = np.isfinite(X).sum(axis=0)
    use = valid >= min_valid
    mu = np.where(use, np.nanmean(np.where(np.isfinite(X), X, np.nan), axis=0), 0.0)
    sd = np.where(use, np.nanstd(np.where(np.isfinite(X), X, np.nan), axis=0) + 1e-6, 1.0)
    mu = np.nan_to_num(mu, nan=0.0)
    sd = np.where(np.isfinite(sd) & (sd > 1e-6), sd, 1.0)
    return mu.astype(np.float32), sd.astype(np.float32), use


def apply_causal_scaler(X: np.ndarray, mu: np.ndarray, sd: np.ndarray, use: np.ndarray) -> np.ndarray:
    z = (X - mu) / sd
    z = np.where(use, np.nan_to_num(np.clip(z, -4.0, 4.0), nan=0.0), 0.0)
    return z.astype(np.float32)


def diff_wealth_loss(
    W: torch.Tensor,
    R: torch.Tensor,
    cost_vec: torch.Tensor,
    lam_dd: float = 1.5,
    lam_down: float = 2.0,
) -> torch.Tensor:
    """Exact differentiable net-of-cost log-wealth + squared drawdown + downside semivariance loss.

    Args:
      W: [B, L, A] simplex portfolio weights decided at each step
      R: [B, L, A] next-day simple returns earned by W
      cost_vec: [A] per-side proportional trading costs
    """
    B, L, A = W.shape
    # Drifted previous weight at each step t >= 1
    prev_gross = W[:, :-1, :] * (1.0 + R[:, :-1, :])
    prev_sum = prev_gross.sum(dim=-1, keepdim=True).clamp(min=1e-6)
    w_prev_drifted = prev_gross / prev_sum

    # Smooth pseudo-L1 exact proportional turnover cost (eps = 1e-5)
    diff_w = W[:, 1:, :] - w_prev_drifted
    step_cost = (torch.sqrt(diff_w * diff_w + 1e-10) * cost_vec.view(1, 1, A)).sum(dim=-1)
    init_cost = (W[:, 0, :] * cost_vec.view(1, A)).sum(dim=-1, keepdim=True)
    tot_cost = torch.cat([init_cost, step_cost], dim=1)

    rp = (W * R).sum(dim=-1)
    g = torch.log((1.0 + rp - tot_cost).clamp(min=0.05))

    cum = torch.cumsum(g, dim=1)
    peak = torch.cummax(cum, dim=1).values
    dd = peak - cum

    ann_log_growth = (252.0 / float(L)) * g.sum(dim=1).mean()
    dd_pen = (dd * dd).mean()
    down_pen = (torch.clamp(-g, min=0.0).pow(2)).mean() * 252.0
    return -ann_log_growth + lam_dd * dd_pen + lam_down * down_pen


# ---------------------------------------------------------------------------
# 1. DIFF_WEALTH_POLICY
# ---------------------------------------------------------------------------

class DiffWealthNet(nn.Module):
    def __init__(self, d_in: int, n_out: int = 3, hidden: tuple[int, int] = (24, 12), drop: float = 0.15):
        super().__init__()
        self.fc1 = nn.Linear(d_in, hidden[0])
        self.fc2 = nn.Linear(hidden[0], hidden[1])
        self.head = nn.Linear(hidden[1], n_out)
        self.drop = nn.Dropout(drop)
        nn.init.normal_(self.head.weight, mean=0.0, std=0.05)
        nn.init.zeros_(self.head.bias)

    def forward(self, x: torch.Tensor, tau: float = 1.0) -> torch.Tensor:
        h = torch.tanh(self.fc1(x))
        h = self.drop(h)
        h = torch.tanh(self.fc2(h))
        return F.softmax(self.head(h) / tau, dim=-1)


def fit_diff_wealth(
    X_tr: np.ndarray,
    R_tr: np.ndarray,
    cost: np.ndarray,
    seed: int,
    n_out: int = 3,
    lam_dd: float = 1.5,
    lam_down: float = 2.0,
    tau: float = 1.0,
    steps: int = 200,
    chunk_len: int = 126,
    batch_size: int = 16,
    lr: float = 3e-3,
    wd: float = 1e-2,
) -> tuple[DiffWealthNet, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    mu, sd, use = fit_causal_scaler(X_tr)
    Xs = apply_causal_scaler(X_tr, mu, sd, use)
    N = len(Xs)
    L = min(chunk_len, max(21, N - 1))
    net = DiffWealthNet(Xs.shape[1], n_out=n_out)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=wd)
    cost_t = torch.tensor(cost[:n_out], dtype=torch.float32)
    Xt = torch.from_numpy(Xs)
    Rt = torch.from_numpy(R_tr.astype(np.float32))

    max_start = max(1, N - L + 1)
    net.train()
    for step in range(steps):
        if step == int(0.7 * steps):
            opt.param_groups[0]["lr"] = lr * 0.3
        starts = rng.integers(0, max_start, size=batch_size)
        idx = starts[:, None] + np.arange(L)[None, :]
        xb = Xt[idx]
        rb = Rt[idx]
        wb = net(xb, tau=tau)
        loss = diff_wealth_loss(wb, rb, cost_t, lam_dd=lam_dd, lam_down=lam_down)
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 2.0)
        opt.step()
    net.eval()
    return net, (mu, sd, use)


def predict_diff_wealth(
    net: DiffWealthNet,
    scaler: tuple[np.ndarray, np.ndarray, np.ndarray],
    X: np.ndarray,
    tau: float = 1.0,
) -> np.ndarray:
    mu, sd, use = scaler
    Xs = apply_causal_scaler(X, mu, sd, use)
    with torch.no_grad():
        return net(torch.from_numpy(Xs), tau=tau).numpy().astype(np.float64)


# ---------------------------------------------------------------------------
# 2. STATEFUL_HYSTERESIS_NET
# ---------------------------------------------------------------------------

class StatefulHysteresisNet(nn.Module):
    """Position-aware stateful policy taking [x_t, w_{t-1}^drifted] and learning hold gate g_t."""

    def __init__(self, d_in: int, n_out: int = 3, hidden: int = 24, drop: float = 0.10):
        super().__init__()
        self.n_out = n_out
        self.fc1 = nn.Linear(d_in + n_out, hidden)
        self.fc2 = nn.Linear(hidden, hidden // 2)
        self.head_target = nn.Linear(hidden // 2, n_out)
        self.head_stay = nn.Linear(hidden // 2, 1)
        self.drop = nn.Dropout(drop)
        nn.init.normal_(self.head_target.weight, mean=0.0, std=0.05)
        nn.init.zeros_(self.head_target.bias)
        nn.init.normal_(self.head_stay.weight, mean=0.0, std=0.05)
        nn.init.constant_(self.head_stay.bias, 1.0)  # Start with gentle hold inertia (~0.73)

    def step(self, x_t: torch.Tensor, w_prev: torch.Tensor, tau: float = 1.0) -> tuple[torch.Tensor, torch.Tensor]:
        z = torch.cat([x_t, w_prev], dim=-1)
        h = torch.tanh(self.fc1(z))
        h = self.drop(h)
        h = torch.tanh(self.fc2(h))
        w_tilde = F.softmax(self.head_target(h) / tau, dim=-1)
        g_stay = torch.sigmoid(self.head_stay(h))
        w_t = g_stay * w_prev + (1.0 - g_stay) * w_tilde
        w_t = w_t / w_t.sum(dim=-1, keepdim=True).clamp(min=1e-8)
        return w_t, g_stay

    def rollout_train(self, X_chunk: torch.Tensor, R_chunk: torch.Tensor, tau: float = 1.0) -> torch.Tensor:
        B, L, _ = X_chunk.shape
        w_prev = torch.full((B, self.n_out), 1.0 / self.n_out, dtype=X_chunk.dtype)
        ws = []
        for t in range(L):
            w_t, _ = self.step(X_chunk[:, t, :], w_prev, tau=tau)
            ws.append(w_t)
            gross = w_t * (1.0 + R_chunk[:, t, :])
            w_prev = gross / gross.sum(dim=-1, keepdim=True).clamp(min=1e-6)
        return torch.stack(ws, dim=1)


def fit_stateful_hysteresis(
    X_tr: np.ndarray,
    R_tr: np.ndarray,
    cost: np.ndarray,
    seed: int,
    n_out: int = 3,
    lam_dd: float = 1.5,
    lam_down: float = 2.0,
    tau: float = 1.0,
    steps: int = 160,
    chunk_len: int = 100,
    batch_size: int = 12,
    lr: float = 3e-3,
    wd: float = 1e-2,
) -> tuple[StatefulHysteresisNet, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    mu, sd, use = fit_causal_scaler(X_tr)
    Xs = apply_causal_scaler(X_tr, mu, sd, use)
    N = len(Xs)
    L = min(chunk_len, max(21, N - 1))
    net = StatefulHysteresisNet(Xs.shape[1], n_out=n_out)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=wd)
    cost_t = torch.tensor(cost[:n_out], dtype=torch.float32)
    Xt = torch.from_numpy(Xs)
    Rt = torch.from_numpy(R_tr.astype(np.float32))

    max_start = max(1, N - L + 1)
    net.train()
    for step in range(steps):
        if step == int(0.7 * steps):
            opt.param_groups[0]["lr"] = lr * 0.3
        starts = rng.integers(0, max_start, size=batch_size)
        idx = starts[:, None] + np.arange(L)[None, :]
        wb = net.rollout_train(Xt[idx], Rt[idx], tau=tau)
        loss = diff_wealth_loss(wb, Rt[idx], cost_t, lam_dd=lam_dd, lam_down=lam_down)
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 2.0)
        opt.step()
    net.eval()
    return net, (mu, sd, use)


def predict_stateful_hysteresis(
    net: StatefulHysteresisNet,
    scaler: tuple[np.ndarray, np.ndarray, np.ndarray],
    X: np.ndarray,
    R_prev: np.ndarray,
    w_init: np.ndarray | None = None,
    tau: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Causal sequential rollout where R_prev[t] is the realized return from t-1 to t (known at t)."""
    mu, sd, use = scaler
    Xs = torch.from_numpy(apply_causal_scaler(X, mu, sd, use))
    T = len(X)
    A = net.n_out
    W_out = np.empty((T, A), dtype=np.float64)
    G_out = np.empty(T, dtype=np.float64)
    if w_init is None:
        w_cur = torch.full((1, A), 1.0 / A, dtype=torch.float32)
    else:
        w_cur = torch.tensor(w_init, dtype=torch.float32).view(1, A)
    with torch.no_grad():
        for t in range(T):
            if t > 0:
                rp = torch.tensor(R_prev[t], dtype=torch.float32).view(1, A)
                gross = w_cur * (1.0 + rp)
                w_cur = gross / gross.sum(dim=-1, keepdim=True).clamp(min=1e-6)
            w_cur, g_t = net.step(Xs[t : t + 1], w_cur, tau=tau)
            W_out[t] = w_cur[0].numpy()
            G_out[t] = float(g_t[0, 0].item())
    return W_out, G_out


# ---------------------------------------------------------------------------
# 3. TDNN_DIRECT_POLICY (63-day dilated causal temporal convolution)
# ---------------------------------------------------------------------------

class TDNNPolicyNet(nn.Module):
    """Multi-scale 1D causal dilated TDNN reading 63-day windows directly into simplex weights."""

    def __init__(self, c_in: int = 8, n_out: int = 3, channels: int = 16, win: int = 63, drop: float = 0.15):
        super().__init__()
        self.win = win
        self.c1 = nn.Conv1d(c_in, channels, kernel_size=3, dilation=1)
        self.c2 = nn.Conv1d(channels, channels, kernel_size=3, dilation=3)
        self.c3 = nn.Conv1d(channels, channels, kernel_size=3, dilation=9)
        self.drop = nn.Dropout(drop)
        self.fc1 = nn.Linear(channels * 3, 16)
        self.head = nn.Linear(16, n_out)
        nn.init.normal_(self.head.weight, mean=0.0, std=0.05)
        nn.init.zeros_(self.head.bias)

    def forward_sequence(self, x_seq: torch.Tensor, tau: float = 1.0) -> torch.Tensor:
        """Causal sequence forward.

        Args:
          x_seq: [B, C, L + win - 1] contiguous daily channel history
        Returns:
          weights: [B, L, n_out] where index t depends ONLY on x_seq[:, :, t : t + win]
        """
        h = torch.tanh(self.c1(F.pad(x_seq, (2, 0))))
        h = self.drop(h)
        h = torch.tanh(self.c2(F.pad(h, (6, 0))))
        h = torch.tanh(self.c3(F.pad(h, (18, 0))))
        # h has shape [B, ch, L + win - 1]
        # 1) Most recent step feature at each output day
        h_last = h[:, :, self.win - 1 :]
        # 2) Causal 5-day mean
        h_m5 = F.avg_pool1d(h[:, :, self.win - 5 :], kernel_size=5, stride=1)
        # 3) Full 63-day window causal mean
        h_m63 = F.avg_pool1d(h, kernel_size=self.win, stride=1)
        pooled = torch.cat([h_last, h_m5, h_m63], dim=1).transpose(1, 2)  # [B, L, 3*ch]
        z = torch.tanh(self.fc1(pooled))
        return F.softmax(self.head(z) / tau, dim=-1)


def fit_tdnn_policy(
    X_seq_tr: np.ndarray,
    R_tr: np.ndarray,
    cost: np.ndarray,
    seed: int,
    n_out: int = 3,
    win: int = 63,
    lam_dd: float = 1.5,
    lam_down: float = 2.0,
    tau: float = 1.0,
    steps: int = 180,
    chunk_len: int = 126,
    batch_size: int = 12,
    lr: float = 2.5e-3,
    wd: float = 1e-2,
) -> tuple[TDNNPolicyNet, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    mu, sd, use = fit_causal_scaler(X_seq_tr)
    Xs = apply_causal_scaler(X_seq_tr, mu, sd, use)  # [N, C]
    N, C = Xs.shape
    L = min(chunk_len, max(21, N - win))
    net = TDNNPolicyNet(c_in=C, n_out=n_out, win=win)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=wd)
    cost_t = torch.tensor(cost[:n_out], dtype=torch.float32)
    Xt = torch.from_numpy(Xs)
    Rt = torch.from_numpy(R_tr.astype(np.float32))

    min_start = win - 1
    max_start = max(min_start + 1, N - L + 1)
    net.train()
    for step in range(steps):
        if step == int(0.7 * steps):
            opt.param_groups[0]["lr"] = lr * 0.3
        starts = rng.integers(min_start, max_start, size=batch_size)
        seq_idx = (starts - (win - 1))[:, None] + np.arange(L + win - 1)[None, :]
        r_idx = starts[:, None] + np.arange(L)[None, :]
        xb = Xt[seq_idx].transpose(1, 2)  # [B, C, L + win - 1]
        rb = Rt[r_idx]
        wb = net.forward_sequence(xb, tau=tau)
        loss = diff_wealth_loss(wb, rb, cost_t, lam_dd=lam_dd, lam_down=lam_down)
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 2.0)
        opt.step()
    net.eval()
    return net, (mu, sd, use)


def predict_tdnn_policy(
    net: TDNNPolicyNet,
    scaler: tuple[np.ndarray, np.ndarray, np.ndarray],
    X_seq_full: np.ndarray,
    a: int,
    b: int,
    tau: float = 1.0,
) -> np.ndarray:
    """Predict weights for days [a, b) using strictly causal history ending at each day."""
    mu, sd, use = scaler
    win = net.win
    pad_left = max(0, (win - 1) - a)
    sl_start = max(0, a - (win - 1))
    seg = apply_causal_scaler(X_seq_full[sl_start:b], mu, sd, use)
    if pad_left > 0:
        seg = np.vstack([np.zeros((pad_left, seg.shape[1]), dtype=np.float32), seg])
    xt = torch.from_numpy(seg.T[None, :, :])  # [1, C, (b-a) + win - 1]
    with torch.no_grad():
        return net.forward_sequence(xt, tau=tau)[0].numpy().astype(np.float64)


# ---------------------------------------------------------------------------
# 4. COST_AWARE_Q_POLICY (Distributional Quantile FQI with Switching Costs)
# ---------------------------------------------------------------------------

QUANTILES = np.array([0.10, 0.30, 0.50, 0.70, 0.90], dtype=np.float32)


class QuantileQNet(nn.Module):
    """Distributional Q-network Q(x_t, a_{t-1}, a_t) outputting 5 return quantiles per action."""

    def __init__(self, d_in: int, n_actions: int = 3, n_quantiles: int = 5):
        super().__init__()
        self.n_actions = n_actions
        self.n_quantiles = n_quantiles
        self.fc1 = nn.Linear(d_in + n_actions, 32)
        self.fc2 = nn.Linear(32, 16)
        self.head = nn.Linear(16, n_actions * n_quantiles)
        self.drop = nn.Dropout(0.10)
        nn.init.normal_(self.head.weight, mean=0.0, std=0.02)
        nn.init.zeros_(self.head.bias)

    def forward(self, x: torch.Tensor, prev_oh: torch.Tensor) -> torch.Tensor:
        z = torch.cat([x, prev_oh], dim=-1)
        h = torch.tanh(self.fc1(z))
        h = self.drop(h)
        h = torch.tanh(self.fc2(h))
        return self.head(h).view(*x.shape[:-1], self.n_actions, self.n_quantiles)


def quantile_huber_loss(pred: torch.Tensor, target: torch.Tensor, taus: torch.Tensor, delta: float = 0.01) -> torch.Tensor:
    # pred, target: [..., N_q]
    err = target - pred
    abs_err = err.abs()
    huber = torch.where(abs_err <= delta, 0.5 * err * err, delta * (abs_err - 0.5 * delta))
    weight = torch.abs(taus - (err.detach() < 0.0).float())
    return (weight * huber).mean()


def q_risk_score(q_vals: np.ndarray, kappa: float = 0.5) -> np.ndarray:
    """Risk-adjusted action score: E[Q] - kappa * max(0, -q_10)."""
    mean_q = q_vals.mean(axis=-1)
    tail_pen = np.maximum(0.0, -q_vals[..., 0])
    return mean_q - kappa * tail_pen


def fit_cost_aware_q(
    X_tr: np.ndarray,
    R_tr: np.ndarray,
    cost: np.ndarray,
    seed: int,
    n_actions: int = 3,
    gamma: float = 0.92,
    kappa: float = 0.50,
    lam_down: float = 1.5,
    fqi_rounds: int = 4,
    steps_per_round: int = 60,
    batch_size: int = 256,
    lr: float = 3e-3,
    wd: float = 5e-3,
) -> tuple[QuantileQNet, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    mu, sd, use = fit_causal_scaler(X_tr)
    Xs = apply_causal_scaler(X_tr, mu, sd, use)
    N = len(Xs)
    A = n_actions
    Nq = len(QUANTILES)
    c_vec = cost[:A].astype(np.float32)

    # Exact 1-step net reward matrix: [N, A_prev, A_act]
    log_r = np.log(np.clip(1.0 + R_tr[:, :A], 0.05, None)).astype(np.float32)
    down_pen = lam_down * (np.maximum(0.0, -log_r) ** 2) * 20.0
    sw_cost = np.zeros((A, A), dtype=np.float32)
    for ap in range(A):
        for ac in range(A):
            if ap != ac:
                sw_cost[ap, ac] = c_vec[ap] + c_vec[ac]
    rew = log_r[:, None, :] - down_pen[:, None, :] - sw_cost[None, :, :]  # [N, A_prev, A_act]

    net = QuantileQNet(Xs.shape[1], n_actions=A, n_quantiles=Nq)
    taus = torch.from_numpy(QUANTILES).view(1, 1, Nq)
    Xt = torch.from_numpy(Xs)
    eye_A = torch.eye(A, dtype=torch.float32)

    # Precompute repeated [N * A_prev] index arrays for full-information counterfactual FQI
    q_target_np = np.zeros((N, A, A, Nq), dtype=np.float32)

    for rnd in range(fqi_rounds):
        # Compute Bellman quantile targets strictly inside training slice (zero bootstrap at last step)
        if rnd == 0:
            y_np = np.repeat(rew[:, :, :, None], Nq, axis=-1)
        else:
            net.eval()
            with torch.no_grad():
                # Evaluate Q(x_{t+1}, a_act, :) for all t < N - 1 and all a_act
                next_q = np.zeros((N, A, A, Nq), dtype=np.float32)
                for a_prev in range(A):
                    oh = eye_A[a_prev].expand(N - 1, A)
                    next_q[:-1, a_prev] = net(Xt[1:], oh).numpy()
                # Best next action a*(t+1, a_act) by risk-adjusted score
                scores = q_risk_score(next_q[:-1], kappa=kappa)  # [N-1, A_act, A_next]
                best_next = np.argmax(scores, axis=-1)  # [N-1, A_act]
                v_next = np.zeros((N, A, Nq), dtype=np.float32)
                rows = np.arange(N - 1)[:, None]
                cols = np.arange(A)[None, :]
                v_next[:-1] = next_q[:-1][rows, cols, best_next]  # [N-1, A_act, Nq]
            y_np = rew[:, :, :, None] + gamma * v_next[:, None, :, :]

        Yt = torch.from_numpy(y_np)  # [N, A_prev, A_act, Nq]
        opt = torch.optim.AdamW(net.parameters(), lr=lr * (0.7 ** rnd), weight_decay=wd)
        net.train()
        for _ in range(steps_per_round):
            idx = rng.integers(0, N, size=batch_size)
            ap = rng.integers(0, A, size=batch_size)
            xb = Xt[idx]
            oh = eye_A[ap]
            pred = net(xb, oh)  # [B, A_act, Nq]
            targ = Yt[idx, ap]  # [B, A_act, Nq]
            loss = quantile_huber_loss(pred, targ, taus)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 2.0)
            opt.step()
    net.eval()
    return net, (mu, sd, use)


def predict_q_table(
    net: QuantileQNet,
    scaler: tuple[np.ndarray, np.ndarray, np.ndarray],
    X: np.ndarray,
) -> np.ndarray:
    """Return full Q-value quantile table [T, A_prev, A_act, N_q]."""
    mu, sd, use = scaler
    Xs = torch.from_numpy(apply_causal_scaler(X, mu, sd, use))
    T = len(X)
    A = net.n_actions
    eye_A = torch.eye(A, dtype=torch.float32)
    out = np.empty((T, A, A, net.n_quantiles), dtype=np.float64)
    with torch.no_grad():
        for ap in range(A):
            oh = eye_A[ap].expand(T, A)
            out[:, ap] = net(Xs, oh).numpy()
    return out


def rollout_q_policy(q_table: np.ndarray, kappa: float = 0.50, init_action: int = 1) -> np.ndarray:
    """Greedy sequential discrete policy rollout from Q-table [T, A_prev, A_act, N_q] -> [T, A] one-hot."""
    T, A, _, _ = q_table.shape
    scores = q_risk_score(q_table, kappa=kappa)  # [T, A_prev, A_act]
    W = np.zeros((T, A), dtype=np.float64)
    cur = min(init_action, A - 1)
    for t in range(T):
        cur = int(np.argmax(scores[t, cur]))
        W[t, cur] = 1.0
    return W


# ---------------------------------------------------------------------------
# 5. NEAT_TINY_POLICY (Neuroevolved Compact Sparse Policy Graph <= 20 edges)
# ---------------------------------------------------------------------------

ACT_NAMES = ("tanh", "relu", "sigmoid", "linear")


def _apply_act(z: np.ndarray, act: str) -> np.ndarray:
    if act == "tanh":
        return np.tanh(z)
    if act == "relu":
        return np.maximum(0.0, z)
    if act == "sigmoid":
        return 1.0 / (1.0 + np.exp(-np.clip(z, -20.0, 20.0)))
    return z


class CompactGraphGenome:
    """Sparse DAG policy graph with <= max_edges active connections and 0..max_hidden hidden nodes."""

    def __init__(
        self,
        n_inputs: int,
        n_outputs: int = 3,
        max_hidden: int = 4,
        max_edges: int = 20,
        edges: list[tuple[int, int, float]] | None = None,
        hidden_acts: list[str] | None = None,
        hidden_biases: np.ndarray | None = None,
        out_biases: np.ndarray | None = None,
    ):
        self.n_inputs = n_inputs  # includes 1 slot for prev_risky_weight at index n_inputs - 1
        self.n_outputs = n_outputs
        self.max_hidden = max_hidden
        self.max_edges = max_edges
        self.hid_start = n_inputs
        self.out_start = n_inputs + max_hidden
        self.edges: list[tuple[int, int, float]] = list(edges) if edges is not None else []
        self.hidden_acts: list[str] = list(hidden_acts) if hidden_acts is not None else ["tanh"] * max_hidden
        self.hidden_biases = (
            np.array(hidden_biases, dtype=np.float64) if hidden_biases is not None else np.zeros(max_hidden)
        )
        self.out_biases = (
            np.array(out_biases, dtype=np.float64) if out_biases is not None else np.zeros(n_outputs)
        )

    def copy(self) -> CompactGraphGenome:
        return CompactGraphGenome(
            self.n_inputs,
            self.n_outputs,
            self.max_hidden,
            self.max_edges,
            edges=list(self.edges),
            hidden_acts=list(self.hidden_acts),
            hidden_biases=self.hidden_biases.copy(),
            out_biases=self.out_biases.copy(),
        )

    def _active_edges(self) -> list[tuple[int, int, float]]:
        return self.edges[: self.max_edges]

    def uses_state_input(self) -> bool:
        st_idx = self.n_inputs - 1
        return any(src == st_idx for src, _, _ in self.edges)

    def _eval_batch_with_state(self, Xs: np.ndarray, prev_w0: np.ndarray, tau: float = 1.0) -> np.ndarray:
        """Vectorized forward pass over [T, d_in] given prev_w0 [T]."""
        T = len(Xs)
        vals = np.zeros((T, self.out_start + self.n_outputs), dtype=np.float64)
        vals[:, : self.n_inputs - 1] = Xs
        vals[:, self.n_inputs - 1] = prev_w0

        # Group edges by dst (topological order guaranteed because src < dst)
        by_dst: dict[int, list[tuple[int, float]]] = {}
        for src, dst, w in self._active_edges():
            by_dst.setdefault(dst, []).append((src, w))

        for h in range(self.max_hidden):
            node = self.hid_start + h
            inc = by_dst.get(node)
            if inc:
                acc = np.full(T, self.hidden_biases[h], dtype=np.float64)
                for src, w in inc:
                    acc += w * vals[:, src]
                vals[:, node] = _apply_act(acc, self.hidden_acts[h])

        logits = np.tile(self.out_biases, (T, 1))
        for o in range(self.n_outputs):
            node = self.out_start + o
            inc = by_dst.get(node)
            if inc:
                for src, w in inc:
                    logits[:, o] += w * vals[:, src]
        logits = logits / tau
        logits -= logits.max(axis=1, keepdims=True)
        ex = np.exp(np.clip(logits, -30.0, 0.0))
        return ex / ex.sum(axis=1, keepdims=True)

    def evaluate_weights(self, Xs: np.ndarray, tau: float = 1.0, exact_stateful: bool = True) -> np.ndarray:
        """Evaluate simplex weights [T, n_outputs] over scaled features Xs."""
        T = len(Xs)
        if not self.uses_state_input():
            return self._eval_batch_with_state(Xs, np.zeros(T, dtype=np.float64), tau=tau)
        # Fast 2-branch interpolation exact for linear state edges, or exact sequential for inference
        w_if0 = self._eval_batch_with_state(Xs, np.zeros(T, dtype=np.float64), tau=tau)
        w_if1 = self._eval_batch_with_state(Xs, np.ones(T, dtype=np.float64), tau=tau)
        if not exact_stateful:
            # 1D linear interpolation recurrence in numpy (exact when state feeds output logits linearly)
            W = np.empty((T, self.n_outputs), dtype=np.float64)
            p = 0.5
            for t in range(T):
                wt = (1.0 - p) * w_if0[t] + p * w_if1[t]
                W[t] = wt
                p = float(wt[0])
            return W

        # Exact step-by-step evaluation for inference / final scoring
        by_dst: dict[int, list[tuple[int, float]]] = {}
        for src, dst, w in self._active_edges():
            by_dst.setdefault(dst, []).append((src, w))
        W = np.empty((T, self.n_outputs), dtype=np.float64)
        buf = np.zeros(self.out_start + self.n_outputs, dtype=np.float64)
        p = 0.5
        for t in range(T):
            buf[: self.n_inputs - 1] = Xs[t]
            buf[self.n_inputs - 1] = p
            buf[self.hid_start :] = 0.0
            for h in range(self.max_hidden):
                node = self.hid_start + h
                inc = by_dst.get(node)
                if inc:
                    acc = float(self.hidden_biases[h])
                    for src, w in inc:
                        acc += w * buf[src]
                    act = self.hidden_acts[h]
                    if act == "tanh":
                        buf[node] = np.tanh(acc)
                    elif act == "relu":
                        buf[node] = max(0.0, acc)
                    elif act == "sigmoid":
                        buf[node] = 1.0 / (1.0 + np.exp(-np.clip(acc, -20.0, 20.0)))
                    else:
                        buf[node] = acc
            logits = self.out_biases.copy()
            for o in range(self.n_outputs):
                node = self.out_start + o
                inc = by_dst.get(node)
                if inc:
                    for src, w in inc:
                        logits[o] += w * buf[src]
            logits = logits / tau
            logits -= logits.max()
            ex = np.exp(np.clip(logits, -30.0, 0.0))
            wt = ex / ex.sum()
            W[t] = wt
            p = float(wt[0])
        return W

    def to_dict(self, feature_names: list[str], asset_names: tuple[str, ...] = ("BTC", "MSCI", "TBILL")) -> dict[str, Any]:
        names = list(feature_names) + ["prev_risky_weight"]
        for h in range(self.max_hidden):
            names.append(f"H{h}")
        for o in range(self.n_outputs):
            names.append(f"logit_{asset_names[o]}")
        edges_clean = [
            {"src": names[s], "dst": names[d], "src_id": int(s), "dst_id": int(d), "weight": round(float(w), 4)}
            for s, d, w in self._active_edges()
        ]
        # Build readable symbolic formulas
        by_dst: dict[int, list[tuple[int, float]]] = {}
        for s, d, w in self._active_edges():
            by_dst.setdefault(d, []).append((s, w))
        formulas = {}
        for h in range(self.max_hidden):
            node = self.hid_start + h
            if node in by_dst:
                terms = [f"{w:+.3f}*{names[s]}" for s, w in by_dst[node]]
                formulas[f"H{h}"] = f"{self.hidden_acts[h]}({self.hidden_biases[h]:+.3f} " + " ".join(terms) + ")"
        for o in range(self.n_outputs):
            node = self.out_start + o
            terms = [f"{w:+.3f}*{names[s]}" for s, w in by_dst.get(node, [])]
            formulas[f"logit_{asset_names[o]}"] = f"{self.out_biases[o]:+.3f}" + (" " + " ".join(terms) if terms else "")
        return {
            "n_edges": len(edges_clean),
            "uses_state_hysteresis": self.uses_state_input(),
            "edges": edges_clean,
            "hidden_activations": {f"H{h}": self.hidden_acts[h] for h in range(self.max_hidden) if (self.hid_start + h) in by_dst},
            "formulas": formulas,
        }


def _neat_fitness(
    genome: CompactGraphGenome,
    Xs: np.ndarray,
    R_tr: np.ndarray,
    cost: np.ndarray,
    lam_dd: float = 0.8,
    edge_pen: float = 0.005,
    tau: float = 1.0,
) -> float:
    W = genome.evaluate_weights(Xs, tau=tau, exact_stateful=False)
    A = genome.n_outputs
    c_vec = cost[:A]
    # Fast exact vectorized log-wealth with exact proportional turnover cost
    rp = (W * R_tr[:, :A]).sum(axis=1)
    prev_g = W[:-1] * (1.0 + R_tr[:-1, :A])
    w_prev = prev_g / np.maximum(prev_g.sum(axis=1, keepdims=True), 1e-8)
    turn_c = np.empty(len(W), dtype=np.float64)
    turn_c[0] = float((W[0] * c_vec).sum())
    turn_c[1:] = (np.abs(W[1:] - w_prev) * c_vec[None, :]).sum(axis=1)
    g = np.log(np.maximum(1.0 + rp - turn_c, 0.05))
    cum = np.cumsum(g)
    dd = np.maximum.accumulate(np.r_[0.0, cum])[1:] - cum
    max_dd = float(1.0 - np.exp(-dd.max())) if len(dd) else 0.0
    years = max(len(W) / 252.0, 1e-6)
    ann_log_g = float(cum[-1] / years)
    calmar_bonus = 0.25 * (ann_log_g / (max_dd + 0.15))
    return ann_log_g + calmar_bonus - lam_dd * max_dd - edge_pen * len(genome.edges)


def _random_genome(n_feat: int, n_out: int, rng: np.random.Generator, max_hidden: int = 4, max_edges: int = 20) -> CompactGraphGenome:
    g = CompactGraphGenome(n_inputs=n_feat + 1, n_outputs=n_out, max_hidden=max_hidden, max_edges=max_edges)
    # Start sparse: 5..10 random edges connecting inputs -> outputs/hidden
    n_init = int(rng.integers(5, 11))
    seen = set()
    for _ in range(n_init * 3):
        if len(g.edges) >= n_init:
            break
        src = int(rng.integers(0, g.n_inputs))
        if rng.random() < 0.7:
            dst = int(g.out_start + rng.integers(0, n_out))
        else:
            dst = int(g.hid_start + rng.integers(0, max_hidden))
        if src < dst and (src, dst) not in seen:
            seen.add((src, dst))
            g.edges.append((src, dst, float(rng.normal(0.0, 0.6))))
    # Connect any populated hidden node to an output
    for h in range(max_hidden):
        node = g.hid_start + h
        if any(d == node for _, d, _ in g.edges) and len(g.edges) < max_edges:
            dst = int(g.out_start + rng.integers(0, n_out))
            if (node, dst) not in seen:
                seen.add((node, dst))
                g.edges.append((node, dst, float(rng.normal(0.0, 0.6))))
    g.out_biases = rng.normal(0.0, 0.2, size=n_out)
    return g


def _mutate_genome(g: CompactGraphGenome, rng: np.random.Generator) -> CompactGraphGenome:
    c = g.copy()
    existing = {(s, d) for s, d, _ in c.edges}
    # Parametric mutation
    if rng.random() < 0.75 and c.edges:
        new_edges = []
        for s, d, w in c.edges:
            if rng.random() < 0.45:
                w = float(np.clip(w + rng.normal(0.0, 0.35), -4.0, 4.0))
            new_edges.append((s, d, w))
        c.edges = new_edges
        c.out_biases = np.clip(c.out_biases + rng.normal(0.0, 0.15, size=c.n_outputs), -3.0, 3.0)
        c.hidden_biases = np.clip(c.hidden_biases + rng.normal(0.0, 0.15, size=c.max_hidden), -3.0, 3.0)

    # Structural: add connection (strictly capped at max_edges)
    if rng.random() < 0.35 and len(c.edges) < c.max_edges:
        for _ in range(8):
            src = int(rng.integers(0, c.out_start))
            dst = int(rng.integers(max(c.hid_start, src + 1), c.out_start + c.n_outputs))
            if src < dst and (src, dst) not in existing:
                c.edges.append((src, dst, float(rng.normal(0.0, 0.5))))
                existing.add((src, dst))
                break

    # Structural: prune connection
    if rng.random() < 0.25 and len(c.edges) > 3:
        idx = int(rng.integers(0, len(c.edges)))
        c.edges.pop(idx)

    # Structural: split an edge by inserting an unused hidden node
    if rng.random() < 0.15 and len(c.edges) <= c.max_edges - 1 and c.edges:
        used_h = {d for _, d, _ in c.edges if c.hid_start <= d < c.out_start}
        free_h = [c.hid_start + h for h in range(c.max_hidden) if (c.hid_start + h) not in used_h]
        if free_h:
            idx = int(rng.integers(0, len(c.edges)))
            s, d, w = c.edges[idx]
            hnode = free_h[0]
            if s < hnode < d:
                c.edges[idx] = (s, hnode, 1.0)
                c.edges.append((hnode, d, w))

    # Activation mutation
    if rng.random() < 0.18:
        h = int(rng.integers(0, c.max_hidden))
        c.hidden_acts[h] = ACT_NAMES[int(rng.integers(0, len(ACT_NAMES)))]
    return c


def _crossover_genomes(a: CompactGraphGenome, b: CompactGraphGenome, rng: np.random.Generator) -> CompactGraphGenome:
    c = a.copy()
    map_a = {(s, d): w for s, d, w in a.edges}
    map_b = {(s, d): w for s, d, w in b.edges}
    merged = []
    for key in sorted(set(map_a) | set(map_b)):
        if key in map_a and key in map_b:
            w = map_a[key] if rng.random() < 0.5 else map_b[key]
            merged.append((key[0], key[1], w))
        elif key in map_a:
            if rng.random() < 0.65:
                merged.append((key[0], key[1], map_a[key]))
        else:
            if rng.random() < 0.35:
                merged.append((key[0], key[1], map_b[key]))
    if len(merged) > c.max_edges:
        merged.sort(key=lambda x: -abs(x[2]))
        merged = merged[: c.max_edges]
    if not merged:
        merged = list(a.edges[: c.max_edges])
    c.edges = merged
    c.out_biases = 0.5 * (a.out_biases + b.out_biases)
    return c


def fit_neat_policy(
    X_tr: np.ndarray,
    R_tr: np.ndarray,
    cost: np.ndarray,
    seed: int,
    n_out: int = 3,
    pop_size: int = 64,
    generations: int = 40,
    max_edges: int = 20,
    lam_dd: float = 0.8,
    edge_pen: float = 0.005,
    tau: float = 1.0,
) -> tuple[CompactGraphGenome, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    rng = np.random.default_rng(seed)
    mu, sd, use = fit_causal_scaler(X_tr)
    Xs = apply_causal_scaler(X_tr, mu, sd, use).astype(np.float64)
    n_feat = Xs.shape[1]

    pop = [_random_genome(n_feat, n_out, rng, max_edges=max_edges) for _ in range(pop_size)]
    fits = np.array([_neat_fitness(g, Xs, R_tr, cost, lam_dd=lam_dd, edge_pen=edge_pen, tau=tau) for g in pop])

    elites = 6
    for _ in range(generations):
        order = np.argsort(-fits)
        next_pop = [pop[i].copy() for i in order[:elites]]
        while len(next_pop) < pop_size:
            t1 = rng.integers(0, pop_size, size=4)
            p1 = pop[int(t1[np.argmax(fits[t1])])]
            if rng.random() < 0.35:
                t2 = rng.integers(0, pop_size, size=4)
                p2 = pop[int(t2[np.argmax(fits[t2])])]
                child = _crossover_genomes(p1, p2, rng)
            else:
                child = p1.copy()
            child = _mutate_genome(child, rng)
            next_pop.append(child)
        pop = next_pop
        fits = np.array([_neat_fitness(g, Xs, R_tr, cost, lam_dd=lam_dd, edge_pen=edge_pen, tau=tau) for g in pop])

    best = pop[int(np.argmax(fits))].copy()
    assert len(best.edges) <= max_edges, f"NEAT edge cap violated: {len(best.edges)}"
    return best, (mu, sd, use)


def predict_neat_policy(
    genome: CompactGraphGenome,
    scaler: tuple[np.ndarray, np.ndarray, np.ndarray],
    X: np.ndarray,
    tau: float = 1.0,
) -> np.ndarray:
    mu, sd, use = scaler
    Xs = apply_causal_scaler(X, mu, sd, use).astype(np.float64)
    return genome.evaluate_weights(Xs, tau=tau, exact_stateful=True)


# ---------------------------------------------------------------------------
# Annual Expanding Causal Refit Driver (Bitcoin 3-Asset Policies)
# ---------------------------------------------------------------------------

def run_policy_walkforward(
    arch: str,
    bundle: dict[str, Any],
    seed: int,
    years: list[int],
    feature_key: str = "X_btc",
    params: dict[str, Any] | None = None,
    return_last_model: bool = False,
) -> dict[str, Any]:
    """Run strictly causal expanding annual refits across `years` for one seed.

    Causal invariant:
      For year y starting at index jan_y:
        - Decision at day t executes at close t+1 and earns R_all[t+1] (close t+1 -> t+2).
        - Training uses ONLY decision indices t in [t_min, jan_y - 3], so the latest outcome
          closes on day jan_y - 1 (strictly BEFORE Jan 1 of year y!).
      Returns daily decision weight matrix W_dec of shape [n, 3] (NaN before first year),
      where holding day t_hold with execution lag `lag` holds W_dec[t_hold - lag].
    """
    params = dict(params or {})
    cal = bundle["cal"]
    n = bundle["n"]
    R_all = bundle["R_all"]  # length n - 1
    X_feat = bundle[feature_key]
    X_seq = bundle["X_seq"]

    W_dec = np.full((n, 3), np.nan, dtype=np.float64)
    Q_dec = np.full((n, 3, 3, len(QUANTILES)), np.nan, dtype=np.float64) if arch == "COST_AWARE_Q_POLICY" else None
    t_min = 260  # Warmup for 252d rolling features
    last_artifact = None

    # Precompute year boundaries
    y_bounds = []
    for idx_y, y in enumerate(years):
        a = int(np.searchsorted(cal.values, np.datetime64(f"{y}-01-01")))
        b = int(np.searchsorted(cal.values, np.datetime64(f"{y + 1}-01-01"))) if idx_y + 1 < len(years) else n
        if a < n:
            y_bounds.append((y, a, min(b, n)))

    # Maintain continuous stateful weight across year boundaries for STATEFUL_HYSTERESIS_NET
    prev_state_w = np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0], dtype=np.float64)
    prev_q_action = 1

    # R_prev[t] is realized return from t-1 to t (strictly known at close of t)
    R_prev_all = np.vstack([np.zeros((1, 3), dtype=np.float64), R_all])

    for y, a, b in y_bounds:
        # Strictly finished training rows: t + 2 < a  =>  t <= a - 3
        tr_end = a - 2  # slice [t_min : tr_end] has max index a - 3; R slice [t_min + 1 : tr_end + 1] has max index a - 2 (closes at a - 1!)
        if tr_end - t_min < 200:
            continue
        run_seed = BASE_SEED + 10_000 * seed + y
        R_tr = R_all[t_min + 1 : tr_end + 1]

        if arch == "DIFF_WEALTH_POLICY":
            net, sc = fit_diff_wealth(
                X_feat[t_min:tr_end],
                R_tr,
                COST,
                seed=run_seed,
                n_out=3,
                lam_dd=params.get("lam_dd", 1.5),
                lam_down=params.get("lam_down", 2.0),
                tau=params.get("tau", 1.0),
                steps=params.get("steps", 200),
            )
            W_dec[a:b] = predict_diff_wealth(net, sc, X_feat[a:b], tau=params.get("tau", 1.0))
            last_artifact = {"net": net, "scaler": sc, "year": y, "tau": params.get("tau", 1.0)}

        elif arch == "STATEFUL_HYSTERESIS_NET":
            net, sc = fit_stateful_hysteresis(
                X_feat[t_min:tr_end],
                R_tr,
                COST,
                seed=run_seed,
                n_out=3,
                lam_dd=params.get("lam_dd", 1.5),
                lam_down=params.get("lam_down", 2.0),
                tau=params.get("tau", 1.0),
                steps=params.get("steps", 160),
            )
            w_seg, g_seg = predict_stateful_hysteresis(
                net, sc, X_feat[a:b], R_prev_all[a:b], w_init=prev_state_w, tau=params.get("tau", 1.0)
            )
            W_dec[a:b] = w_seg
            prev_state_w = w_seg[-1].copy()
            last_artifact = {"net": net, "scaler": sc, "year": y, "tau": params.get("tau", 1.0), "mean_stay_gate": float(g_seg.mean())}

        elif arch == "TDNN_DIRECT_POLICY":
            net, sc = fit_tdnn_policy(
                X_seq[t_min:tr_end],
                R_tr,
                COST,
                seed=run_seed,
                n_out=3,
                win=63,
                lam_dd=params.get("lam_dd", 1.5),
                lam_down=params.get("lam_down", 2.0),
                tau=params.get("tau", 1.0),
                steps=params.get("steps", 180),
            )
            W_dec[a:b] = predict_tdnn_policy(net, sc, X_seq, a, b, tau=params.get("tau", 1.0))
            last_artifact = {"net": net, "scaler": sc, "year": y, "tau": params.get("tau", 1.0)}

        elif arch == "COST_AWARE_Q_POLICY":
            net, sc = fit_cost_aware_q(
                X_feat[t_min:tr_end],
                R_tr,
                COST,
                seed=run_seed,
                n_actions=3,
                gamma=params.get("gamma", 0.92),
                kappa=params.get("kappa", 0.50),
                lam_down=params.get("lam_down", 1.5),
                fqi_rounds=params.get("fqi_rounds", 4),
                steps_per_round=params.get("steps_per_round", 60),
            )
            qt = predict_q_table(net, sc, X_feat[a:b])
            Q_dec[a:b] = qt
            w_seg = rollout_q_policy(qt, kappa=params.get("kappa", 0.50), init_action=prev_q_action)
            W_dec[a:b] = w_seg
            prev_q_action = int(np.argmax(w_seg[-1]))
            last_artifact = {"net": net, "scaler": sc, "year": y, "kappa": params.get("kappa", 0.50)}

        elif arch == "NEAT_TINY_POLICY":
            genome, sc = fit_neat_policy(
                X_feat[t_min:tr_end],
                R_tr,
                COST,
                seed=run_seed,
                n_out=3,
                pop_size=params.get("pop_size", 64),
                generations=params.get("generations", 40),
                max_edges=20,
                lam_dd=params.get("lam_dd", 0.8),
                edge_pen=params.get("edge_pen", 0.005),
                tau=params.get("tau", 1.0),
            )
            W_dec[a:b] = predict_neat_policy(genome, sc, X_feat[a:b], tau=params.get("tau", 1.0))
            last_artifact = {"genome": genome, "scaler": sc, "year": y, "tau": params.get("tau", 1.0)}

        else:
            raise ValueError(f"Unknown architecture: {arch}")

    out = {"W_dec": W_dec, "Q_dec": Q_dec}
    if return_last_model:
        out["last_artifact"] = last_artifact
    return out


def extract_lagged_weights(W_dec: np.ndarray, start: int, end: int, lag: int = 1) -> np.ndarray:
    """Slice W_dec[start - lag : end - lag], safely filling any pre-start NaN with uniform."""
    seg = W_dec[start - lag : end - lag].copy()
    bad = ~np.isfinite(seg).all(axis=1)
    if bad.any():
        seg[bad] = 1.0 / seg.shape[1]
    return seg


# ---------------------------------------------------------------------------
# Pooled Cross-Market Universal Trainers (2-asset: Risky Market vs US T-Bills)
# ---------------------------------------------------------------------------

def fit_pooled_universal(
    arch: str,
    episodes_X: list[np.ndarray],
    episodes_R: list[np.ndarray],
    cost_market: float,
    cost_bill: float,
    seed: int,
    params: dict[str, Any] | None = None,
) -> tuple[Any, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Train one universal 2-asset policy (Market vs T-Bills) across pooled pre-cutoff market episodes.

    Each element of episodes_X is [T_m, D] (14 universal price features or 4 seq channels for TDNN)
    and episodes_R is [T_m, 2] (next-day simple returns of [market, tbill]) strictly ending before cutoff.
    """
    params = dict(params or {})
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    cost2 = np.array([cost_market, cost_bill], dtype=np.float64)
    cost_t = torch.tensor(cost2, dtype=torch.float32)

    # Fit single causal scaler across all pre-cutoff market rows
    cat_X = np.concatenate(episodes_X, axis=0)
    mu, sd, use = fit_causal_scaler(cat_X, min_valid=100)
    ep_Xs = [apply_causal_scaler(x, mu, sd, use) for x in episodes_X]
    ep_R = [r.astype(np.float32) for r in episodes_R]
    M = len(ep_Xs)
    lam_dd = float(params.get("lam_dd", 1.5))
    lam_down = float(params.get("lam_down", 2.0))
    tau = float(params.get("tau", 1.0))

    if arch == "DIFF_WEALTH_POLICY":
        L = 126
        eligible = [m for m in range(M) if len(ep_Xs[m]) >= L]
        net = DiffWealthNet(ep_Xs[0].shape[1], n_out=2)
        opt = torch.optim.AdamW(net.parameters(), lr=3e-3, weight_decay=1e-2)
        net.train()
        steps = int(params.get("steps", 220))
        B = 24
        for step in range(steps):
            if step == int(0.7 * steps):
                opt.param_groups[0]["lr"] = 1e-3
            xb_l, rb_l = [], []
            for _ in range(B):
                m = eligible[int(rng.integers(0, len(eligible)))]
                s0 = int(rng.integers(0, len(ep_Xs[m]) - L + 1))
                xb_l.append(ep_Xs[m][s0 : s0 + L])
                rb_l.append(ep_R[m][s0 : s0 + L])
            xb = torch.from_numpy(np.stack(xb_l))
            rb = torch.from_numpy(np.stack(rb_l))
            loss = diff_wealth_loss(net(xb, tau=tau), rb, cost_t, lam_dd=lam_dd, lam_down=lam_down)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 2.0)
            opt.step()
        net.eval()
        return net, (mu, sd, use)

    if arch == "STATEFUL_HYSTERESIS_NET":
        L = 100
        eligible = [m for m in range(M) if len(ep_Xs[m]) >= L]
        net = StatefulHysteresisNet(ep_Xs[0].shape[1], n_out=2)
        opt = torch.optim.AdamW(net.parameters(), lr=3e-3, weight_decay=1e-2)
        net.train()
        steps = int(params.get("steps", 160))
        B = 16
        for step in range(steps):
            if step == int(0.7 * steps):
                opt.param_groups[0]["lr"] = 1e-3
            xb_l, rb_l = [], []
            for _ in range(B):
                m = eligible[int(rng.integers(0, len(eligible)))]
                s0 = int(rng.integers(0, len(ep_Xs[m]) - L + 1))
                xb_l.append(ep_Xs[m][s0 : s0 + L])
                rb_l.append(ep_R[m][s0 : s0 + L])
            xb = torch.from_numpy(np.stack(xb_l))
            rb = torch.from_numpy(np.stack(rb_l))
            loss = diff_wealth_loss(net.rollout_train(xb, rb, tau=tau), rb, cost_t, lam_dd=lam_dd, lam_down=lam_down)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 2.0)
            opt.step()
        net.eval()
        return net, (mu, sd, use)

    if arch == "TDNN_DIRECT_POLICY":
        win, L = 63, 126
        eligible = [m for m in range(M) if len(ep_Xs[m]) >= L + win]
        net = TDNNPolicyNet(c_in=ep_Xs[0].shape[1], n_out=2, win=win)
        opt = torch.optim.AdamW(net.parameters(), lr=2.5e-3, weight_decay=1e-2)
        net.train()
        steps = int(params.get("steps", 180))
        B = 16
        for step in range(steps):
            if step == int(0.7 * steps):
                opt.param_groups[0]["lr"] = 8e-4
            xb_l, rb_l = [], []
            for _ in range(B):
                m = eligible[int(rng.integers(0, len(eligible)))]
                s0 = int(rng.integers(win - 1, len(ep_Xs[m]) - L + 1))
                xb_l.append(ep_Xs[m][s0 - (win - 1) : s0 + L].T)
                rb_l.append(ep_R[m][s0 : s0 + L])
            xb = torch.from_numpy(np.stack(xb_l))
            rb = torch.from_numpy(np.stack(rb_l))
            loss = diff_wealth_loss(net.forward_sequence(xb, tau=tau), rb, cost_t, lam_dd=lam_dd, lam_down=lam_down)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 2.0)
            opt.step()
        net.eval()
        return net, (mu, sd, use)

    if arch == "COST_AWARE_Q_POLICY":
        # Concatenate subsampled transition pairs (keeping next-step continuity via valid mask!)
        xs_list, xnext_list, r_list, has_next_list = [], [], [], []
        for m in range(M):
            Tm = len(ep_Xs[m])
            if Tm < 60:
                continue
            xs_list.append(ep_Xs[m])
            xn = np.vstack([ep_Xs[m][1:], ep_Xs[m][-1:]])
            xnext_list.append(xn)
            r_list.append(ep_R[m])
            hn = np.ones(Tm, dtype=np.float32)
            hn[-1] = 0.0
            has_next_list.append(hn)
        Xs_all = np.concatenate(xs_list, axis=0)
        Xn_all = np.concatenate(xnext_list, axis=0)
        R_all_m = np.concatenate(r_list, axis=0)
        HN = np.concatenate(has_next_list, axis=0)
        # Subsample every 3rd row if huge so FQI stays fast & deterministic
        if len(Xs_all) > 60_000:
            sl = slice(None, None, 3)
            Xs_all, Xn_all, R_all_m, HN = Xs_all[sl], Xn_all[sl], R_all_m[sl], HN[sl]

        N = len(Xs_all)
        A, Nq = 2, len(QUANTILES)
        gamma = float(params.get("gamma", 0.92))
        kappa = float(params.get("kappa", 0.50))
        log_r = np.log(np.clip(1.0 + R_all_m, 0.05, None)).astype(np.float32)
        down_pen = float(params.get("lam_down", 1.5)) * (np.maximum(0.0, -log_r) ** 2) * 20.0
        sw_cost = np.array([[0.0, cost_market + cost_bill], [cost_market + cost_bill, 0.0]], dtype=np.float32)
        rew = log_r[:, None, :] - down_pen[:, None, :] - sw_cost[None, :, :]

        net = QuantileQNet(Xs_all.shape[1], n_actions=A, n_quantiles=Nq)
        taus = torch.from_numpy(QUANTILES).view(1, 1, Nq)
        Xt = torch.from_numpy(Xs_all)
        Xnt = torch.from_numpy(Xn_all)
        eye_A = torch.eye(A, dtype=torch.float32)

        for rnd in range(4):
            if rnd == 0:
                y_np = np.repeat(rew[:, :, :, None], Nq, axis=-1)
            else:
                net.eval()
                with torch.no_grad():
                    nq = np.zeros((N, A, A, Nq), dtype=np.float32)
                    for ap in range(A):
                        nq[:, ap] = net(Xnt, eye_A[ap].expand(N, A)).numpy()
                    sc_n = q_risk_score(nq, kappa=kappa)
                    bn = np.argmax(sc_n, axis=-1)
                    vn = nq[np.arange(N)[:, None], np.arange(A)[None, :], bn] * HN[:, None, None]
                y_np = rew[:, :, :, None] + gamma * vn[:, None, :, :]
            Yt = torch.from_numpy(y_np)
            opt = torch.optim.AdamW(net.parameters(), lr=3e-3 * (0.7 ** rnd), weight_decay=5e-3)
            net.train()
            for _ in range(70):
                idx = rng.integers(0, N, size=384)
                ap = rng.integers(0, A, size=384)
                pred = net(Xt[idx], eye_A[ap])
                loss = quantile_huber_loss(pred, Yt[idx, ap], taus)
                opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(net.parameters(), 2.0)
                opt.step()
        net.eval()
        return net, (mu, sd, use)

    if arch == "NEAT_TINY_POLICY":
        # Sample 12 balanced 500-day chunks across diverse markets for fast universal neuroevolution
        chunks_X, chunks_R = [], []
        eligible = [m for m in range(M) if len(ep_Xs[m]) >= 252]
        n_pick = min(16, len(eligible))
        chosen = rng.choice(eligible, size=n_pick, replace=False)
        for m in chosen:
            Tm = len(ep_Xs[m])
            L_c = min(504, Tm)
            chunks_X.append(ep_Xs[m][Tm - L_c :].astype(np.float64))
            chunks_R.append(ep_R[m][Tm - L_c :].astype(np.float64))

        def pooled_fit(g: CompactGraphGenome) -> float:
            vals = [
                _neat_fitness(g, cx, cr, cost2, lam_dd=float(params.get("lam_dd", 0.8)), edge_pen=0.0, tau=tau)
                for cx, cr in zip(chunks_X, chunks_R)
            ]
            return float(np.mean(vals)) - float(params.get("edge_pen", 0.005)) * len(g.edges)

        pop_size = int(params.get("pop_size", 48))
        gens = int(params.get("generations", 30))
        pop = [_random_genome(ep_Xs[0].shape[1], 2, rng, max_edges=20) for _ in range(pop_size)]
        fits = np.array([pooled_fit(g) for g in pop])
        for _ in range(gens):
            order = np.argsort(-fits)
            nxt = [pop[i].copy() for i in order[:5]]
            while len(nxt) < pop_size:
                t1 = rng.integers(0, pop_size, size=4)
                p1 = pop[int(t1[np.argmax(fits[t1])])]
                if rng.random() < 0.35:
                    t2 = rng.integers(0, pop_size, size=4)
                    p2 = pop[int(t2[np.argmax(fits[t2])])]
                    ch = _crossover_genomes(p1, p2, rng)
                else:
                    ch = p1.copy()
                nxt.append(_mutate_genome(ch, rng))
            pop = nxt
            fits = np.array([pooled_fit(g) for g in pop])
        return pop[int(np.argmax(fits))].copy(), (mu, sd, use)

    raise ValueError(f"Unknown universal architecture: {arch}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 17 neural policy architectures zero-data smoke check.")
    parser.add_argument("--check", action="store_true", help="Run synthetic zero-data check across all 5 policy networks.")
    args = parser.parse_args()
    if not args.check:
        parser.print_help()
        return

    rng = np.random.default_rng(42)
    N, D = 320, 14
    X = rng.normal(0.0, 1.0, size=(N, D))
    X_seq = rng.normal(0.0, 1.0, size=(N, 8))
    R = rng.normal(0.0005, 0.02, size=(N, 3))
    R[:, 2] = 0.0001

    results = {}
    n1, s1 = fit_diff_wealth(X[:240], R[:240], COST, seed=1, steps=20)
    w1 = predict_diff_wealth(n1, s1, X[240:])
    assert w1.shape == (80, 3) and np.allclose(w1.sum(1), 1.0, atol=1e-5)
    results["DIFF_WEALTH_POLICY"] = "ok"

    n2, s2 = fit_stateful_hysteresis(X[:240], R[:240], COST, seed=1, steps=20, chunk_len=50)
    w2, g2 = predict_stateful_hysteresis(n2, s2, X[240:], R[240:])
    assert w2.shape == (80, 3) and np.allclose(w2.sum(1), 1.0, atol=1e-5)
    results["STATEFUL_HYSTERESIS_NET"] = f"ok (mean_stay={g2.mean():.2f})"

    n3, s3 = fit_tdnn_policy(X_seq[:240], R[:240], COST, seed=1, steps=20, chunk_len=64)
    w3 = predict_tdnn_policy(n3, s3, X_seq, 240, 320)
    assert w3.shape == (80, 3) and np.allclose(w3.sum(1), 1.0, atol=1e-5)
    results["TDNN_DIRECT_POLICY"] = "ok"

    n4, s4 = fit_cost_aware_q(X[:240], R[:240], COST, seed=1, fqi_rounds=2, steps_per_round=15)
    qt = predict_q_table(n4, s4, X[240:])
    w4 = rollout_q_policy(qt)
    assert w4.shape == (80, 3) and np.allclose(w4.sum(1), 1.0)
    results["COST_AWARE_Q_POLICY"] = "ok"

    g5, s5 = fit_neat_policy(X[:240], R[:240], COST, seed=1, pop_size=16, generations=8, max_edges=20)
    w5 = predict_neat_policy(g5, s5, X[240:])
    assert w5.shape == (80, 3) and np.allclose(w5.sum(1), 1.0, atol=1e-5) and len(g5.edges) <= 20
    results["NEAT_TINY_POLICY"] = f"ok (edges={len(g5.edges)})"

    print(json.dumps({"status": "ok", "mode": "zero-data-check", "architectures": results}, indent=2))


if __name__ == "__main__":
    main()
