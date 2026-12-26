#!/usr/bin/env python3
"""Round 18: nine multi-horizon neural network architectures, linear Ridge,
static and prior-round benchmarks, four optimizers (including SAM), four losses,
depth/width and epoch variations, causal annual walk-forward refits, and causal
hysteresis and rolling-H portfolio rebalancing translators.

Supports zero-data clean startup verification via --check.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import warnings
from typing import Any

for _env_var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F

from data18 import (
    BASE_SEED,
    COST,
    idx_of,
    pos_to_weights,
    project_simplex,
)

torch.set_num_threads(1)

NEURAL_ARCHS = (
    "DENSE_MLP",
    "RESNET_TABULAR",
    "GRU_SEQ",
    "CLASSIC_TDNN",
    "DILATED_MULTISCALE_TDNN",
    "SEQ2SEQ_WINDOW_TDNN",
    "PATCH_ATTENTION_NET",
    "STATEFUL_HYSTERESIS_NET",
    "DIFF_WEALTH_POLICY",
)

SEQUENCE_ARCHS = {
    "GRU_SEQ",
    "CLASSIC_TDNN",
    "DILATED_MULTISCALE_TDNN",
    "SEQ2SEQ_WINDOW_TDNN",
    "PATCH_ATTENTION_NET",
}

DIRECT_POLICY_ARCHS = {
    "STATEFUL_HYSTERESIS_NET",
    "DIFF_WEALTH_POLICY",
}

OPTIMIZERS = ("adamw", "sgd_nesterov", "rmsprop", "sam")
LOSSES = ("cross_entropy_3way", "huber_excess", "pairwise_margin", "cost_aware_log_utility")
DEPTH_WIDTH_CONFIGS: dict[str, tuple[int, int, bool]] = {
    "1x32": (1, 32, False),
    "2x64": (2, 64, False),
    "3x128": (3, 128, False),
    "4x256": (4, 256, False),
    "6x128_res": (6, 128, True),
}
EPOCH_BUDGETS = (10, 25, 60, 150)
REBALANCE_RULES = ("conviction_hysteresis", "rolling_H")


# ---------------------------------------------------------------------------
# 1. Strictly Causal Fold Scalers (Tab & Sequence)
# ---------------------------------------------------------------------------

def fit_tab_scaler(X_tr: np.ndarray, min_valid: int = 25) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    valid = np.isfinite(X_tr).sum(axis=0)
    use = valid >= min_valid
    safe = np.where(np.isfinite(X_tr), X_tr, np.nan)
    mu = np.where(use, np.nanmean(safe, axis=0), 0.0)
    sd = np.where(use, np.nanstd(safe, axis=0) + 1e-6, 1.0)
    mu = np.nan_to_num(mu, nan=0.0).astype(np.float32)
    sd = np.where(np.isfinite(sd) & (sd > 1e-6), sd, 1.0).astype(np.float32)
    return mu, sd, use


def apply_tab_scaler(X: np.ndarray, scaler: tuple[np.ndarray, np.ndarray, np.ndarray]) -> np.ndarray:
    mu, sd, use = scaler
    z = (X - mu) / sd
    z = np.where(use, np.nan_to_num(np.clip(z, -4.0, 4.0), nan=0.0), 0.0)
    return z.astype(np.float32)


def fit_seq_scaler(X_seq_tr: np.ndarray, min_valid: int = 25) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # X_seq_tr: [N_tr, L, C] -> fit per-channel stats across terminal token L-1
    term = X_seq_tr[:, -1, :]
    return fit_tab_scaler(term, min_valid=min_valid)


def apply_seq_scaler(X_seq: np.ndarray, scaler: tuple[np.ndarray, np.ndarray, np.ndarray]) -> np.ndarray:
    mu, sd, use = scaler
    z = (X_seq - mu.reshape(1, 1, -1)) / sd.reshape(1, 1, -1)
    z = np.where(use.reshape(1, 1, -1), np.nan_to_num(np.clip(z, -4.0, 4.0), nan=0.0), 0.0)
    return z.astype(np.float32)


def softmax_np(logits: np.ndarray, temp: float = 1.0) -> np.ndarray:
    z = np.asarray(logits, dtype=np.float64) / max(float(temp), 1e-4)
    z = z - np.max(z, axis=-1, keepdims=True)
    e = np.exp(np.clip(z, -40.0, 40.0))
    return e / np.sum(e, axis=-1, keepdims=True)


# ---------------------------------------------------------------------------
# 2. Shared Configurable Trunk & All Nine Neural Architectures
# ---------------------------------------------------------------------------

class ConfigurableTrunk(nn.Module):
    """Depth/width configurable hidden stack supporting plain or pre-norm residual blocks."""

    def __init__(self, d_in: int, depth: int, width: int, residual: bool = False, dropout: float = 0.12):
        super().__init__()
        self.in_proj = nn.Linear(d_in, width)
        self.in_norm = nn.LayerNorm(width)
        self.residual = residual
        self.drop = nn.Dropout(dropout)
        self.layers = nn.ModuleList()
        self.norms = nn.ModuleList()
        n_extra = max(0, depth - 1)
        for _ in range(n_extra):
            self.norms.append(nn.LayerNorm(width))
            self.layers.append(nn.Linear(width, width))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = F.gelu(self.in_norm(self.in_proj(x)))
        h = self.drop(h)
        for ln, fc in zip(self.norms, self.layers):
            u = self.drop(F.gelu(fc(ln(h))))
            h = (h + u) if self.residual else u
        return h


def _gather_causal_taps(x: torch.Tensor, taps: tuple[int, ...]) -> torch.Tensor:
    """AMX-friendly causal delay tap gather on x [B, L, C] -> [B, L, len(taps)*C]."""
    B, L, C = x.shape
    parts = []
    for d in taps:
        if d == 0:
            parts.append(x)
        elif d < L:
            pad = torch.zeros((B, d, C), dtype=x.dtype, device=x.device)
            parts.append(torch.cat([pad, x[:, : L - d, :]], dim=1))
        else:
            parts.append(torch.zeros_like(x))
    return torch.cat(parts, dim=-1)


def _gather_terminal_taps(x: torch.Tensor, taps: tuple[int, ...]) -> torch.Tensor:
    """Gather specific backward causal offsets from terminal index L-1: [B, len(taps)*C]."""
    B, L, C = x.shape
    parts = []
    for d in taps:
        pos = L - 1 - d
        if pos >= 0:
            parts.append(x[:, pos, :])
        else:
            parts.append(torch.zeros((B, C), dtype=x.dtype, device=x.device))
    return torch.cat(parts, dim=-1)


class DenseMLPNet(nn.Module):
    def __init__(self, d_in: int, depth: int = 2, width: int = 64, residual: bool = False, dropout: float = 0.12):
        super().__init__()
        self.trunk = ConfigurableTrunk(d_in, depth, width, residual=residual, dropout=dropout)
        self.head = nn.Linear(width, 3)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.trunk(x))


class ResNetTabularNet(nn.Module):
    def __init__(self, d_in: int, depth: int = 2, width: int = 64, dropout: float = 0.12):
        super().__init__()
        self.trunk = ConfigurableTrunk(d_in, max(2, depth), width, residual=True, dropout=dropout)
        self.head = nn.Linear(width, 3)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.trunk(x))


class GRUSeqNet(nn.Module):
    def __init__(self, c_in: int, depth: int = 2, width: int = 64, residual: bool = False, dropout: float = 0.12):
        super().__init__()
        gru_layers = 1 if depth <= 2 else 2
        self.gru = nn.GRU(
            c_in,
            width,
            num_layers=gru_layers,
            batch_first=True,
            dropout=(dropout if gru_layers > 1 else 0.0),
        )
        self.post = ConfigurableTrunk(width, max(1, depth - 1), width, residual=residual, dropout=dropout)
        self.head = nn.Linear(width, 3)

    def forward(self, x_seq: torch.Tensor) -> torch.Tensor:
        out, _ = self.gru(x_seq)
        return self.head(self.post(out[:, -1, :]))


class ClassicTDNNNet(nn.Module):
    """Waibel-style tapped-delay neural network using AMX-fast linear tap projections."""

    def __init__(self, c_in: int, depth: int = 2, width: int = 64, residual: bool = False, dropout: float = 0.12):
        super().__init__()
        self.taps1 = (0, 1, 2, 4)
        self.taps2 = (0, 2, 4)
        self.l1 = nn.Linear(len(self.taps1) * c_in, width)
        self.ln1 = nn.LayerNorm(width)
        self.trunk = ConfigurableTrunk(len(self.taps2) * width, max(1, depth - 1), width, residual=residual, dropout=dropout)
        self.head = nn.Linear(width, 3)

    def forward(self, x_seq: torch.Tensor) -> torch.Tensor:
        L = x_seq.shape[1]
        # Only compute layer 1 at the positions needed by layer 2's terminal taps
        needed_pos = [L - 1 - d for d in self.taps2]
        h2_parts = []
        for pos in needed_pos:
            if pos < 0:
                h2_parts.append(torch.zeros((x_seq.shape[0], self.l1.out_features), dtype=x_seq.dtype, device=x_seq.device))
            else:
                sub_taps = []
                for d1 in self.taps1:
                    p1 = pos - d1
                    if p1 >= 0:
                        sub_taps.append(x_seq[:, p1, :])
                    else:
                        sub_taps.append(torch.zeros((x_seq.shape[0], x_seq.shape[2]), dtype=x_seq.dtype, device=x_seq.device))
                h1_pos = F.gelu(self.ln1(self.l1(torch.cat(sub_taps, dim=-1))))
                h2_parts.append(h1_pos)
        h_cat = torch.cat(h2_parts, dim=-1)
        return self.head(self.trunk(h_cat))


class DilatedMultiscaleTDNNNet(nn.Module):
    """Parallel fast (d=1) and slow (d=3,6) causal dilated delay branches fused at day t."""

    def __init__(self, c_in: int, depth: int = 2, width: int = 64, residual: bool = False, dropout: float = 0.12):
        super().__init__()
        self.fast_taps = (0, 1, 2, 3)
        self.slow_taps = (0, 3, 6, 10)
        half = max(16, width // 2)
        self.fast_fc = nn.Linear(len(self.fast_taps) * c_in, half)
        self.slow_fc = nn.Linear(len(self.slow_taps) * c_in, half)
        self.trunk = ConfigurableTrunk(2 * half, depth, width, residual=residual, dropout=dropout)
        self.head = nn.Linear(width, 3)

    def forward(self, x_seq: torch.Tensor) -> torch.Tensor:
        hf = F.gelu(self.fast_fc(_gather_terminal_taps(x_seq, self.fast_taps)))
        hs = F.gelu(self.slow_fc(_gather_terminal_taps(x_seq, self.slow_taps)))
        return self.head(self.trunk(torch.cat([hf, hs], dim=-1)))


class Seq2SeqWindowTDNNNet(nn.Module):
    """Causal window encoder across all tokens with learned causal recency pooling anchored at t."""

    def __init__(self, c_in: int, depth: int = 2, width: int = 64, residual: bool = False, dropout: float = 0.12):
        super().__init__()
        self.local_taps = (0, 1, 2)
        self.enc = nn.Linear(len(self.local_taps) * c_in, width)
        self.enc_ln = nn.LayerNorm(width)
        self.score_fc = nn.Linear(width, 1)
        self.trunk = ConfigurableTrunk(2 * width, max(1, depth - 1), width, residual=residual, dropout=dropout)
        self.head = nn.Linear(width, 3)

    def forward(self, x_seq: torch.Tensor) -> torch.Tensor:
        tapped = _gather_causal_taps(x_seq, self.local_taps)
        h_all = F.gelu(self.enc_ln(self.enc(tapped)))  # [B, L, W]
        attn = F.softmax(self.score_fc(h_all).squeeze(-1), dim=-1).unsqueeze(-1)
        h_pool = (h_all * attn).sum(dim=1)
        h_last = h_all[:, -1, :]
        return self.head(self.trunk(torch.cat([h_last, h_pool], dim=-1)))


class PatchAttentionNet(nn.Module):
    """Causal multi-head self-attention over multi-scale window tokens reading terminal token."""

    def __init__(self, c_in: int, max_len: int = 32, depth: int = 2, width: int = 64, residual: bool = False, dropout: float = 0.12):
        super().__init__()
        d_model = max(32, (width // 4) * 4)
        self.in_proj = nn.Linear(c_in, d_model)
        self.pos_emb = nn.Parameter(torch.zeros(1, max_len, d_model))
        nn.init.normal_(self.pos_emb, mean=0.0, std=0.02)
        self.qkv = nn.Linear(d_model, 3 * d_model)
        self.n_heads = 4
        self.d_head = d_model // 4
        self.out_proj = nn.Linear(d_model, d_model)
        self.ln1 = nn.LayerNorm(d_model)
        self.trunk = ConfigurableTrunk(d_model, max(1, depth - 1), width, residual=(residual or True), dropout=dropout)
        self.head = nn.Linear(width, 3)

    def forward(self, x_seq: torch.Tensor) -> torch.Tensor:
        B, L, _ = x_seq.shape
        pos = self.pos_emb[:, :L, :]
        h = self.ln1(self.in_proj(x_seq) + pos)
        qkv = self.qkv(h).reshape(B, L, 3, self.n_heads, self.d_head)
        # Terminal query at L-1 attends causally to all tokens 0..L-1 (all <= L-1, strictly causal!)
        q_last = qkv[:, -1:, 0].permute(0, 2, 1, 3)  # [B, H, 1, Dh]
        k_all = qkv[:, :, 1].permute(0, 2, 3, 1)    # [B, H, Dh, L]
        v_all = qkv[:, :, 2].permute(0, 2, 1, 3)    # [B, H, L, Dh]
        scores = torch.matmul(q_last, k_all) / math.sqrt(self.d_head)
        attn = F.softmax(scores, dim=-1)
        ctx = torch.matmul(attn, v_all).permute(0, 2, 1, 3).reshape(B, -1)
        h_term = h[:, -1, :] + self.out_proj(ctx)
        return self.head(self.trunk(h_term))


class StatefulHysteresisNet(nn.Module):
    """Position-aware recurrent policy with learned stay-gate g_t * w_{t-1} + (1 - g_t) * w_prop."""

    def __init__(self, d_in: int, depth: int = 2, width: int = 64, residual: bool = False, dropout: float = 0.12):
        super().__init__()
        self.trunk = ConfigurableTrunk(d_in + 3, depth, width, residual=residual, dropout=dropout)
        self.prop_head = nn.Linear(width, 3)
        self.gate_head = nn.Linear(width, 1)
        nn.init.normal_(self.prop_head.weight, 0.0, 0.05)
        nn.init.zeros_(self.prop_head.bias)
        nn.init.zeros_(self.gate_head.weight)
        nn.init.constant_(self.gate_head.bias, 1.1)  # Favor staying unless conviction overcomes cost

    def step(self, x_t: torch.Tensor, w_prev: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        h = self.trunk(torch.cat([x_t, w_prev], dim=-1))
        logits = self.prop_head(h)
        w_prop = F.softmax(logits, dim=-1)
        stay_g = torch.sigmoid(self.gate_head(h))
        w_new = stay_g * w_prev + (1.0 - stay_g) * w_prop
        return w_new, logits

    def rollout(self, x_chunk: torch.Tensor, w0: torch.Tensor | None = None) -> tuple[torch.Tensor, torch.Tensor]:
        # x_chunk: [B, L, D] or [T, D]
        single = x_chunk.ndim == 2
        if single:
            x_chunk = x_chunk.unsqueeze(0)
        B, L, _ = x_chunk.shape
        if w0 is None:
            w_cur = torch.full((B, 3), 1.0 / 3.0, dtype=x_chunk.dtype, device=x_chunk.device)
        else:
            w_cur = w0
        ws, lgs = [], []
        for t in range(L):
            w_cur, lg = self.step(x_chunk[:, t, :], w_cur)
            ws.append(w_cur)
            lgs.append(lg)
        W_out = torch.stack(ws, dim=1)
        L_out = torch.stack(lgs, dim=1)
        if single:
            return W_out.squeeze(0), L_out.squeeze(0)
        return W_out, L_out


class DiffWealthPolicyNet(nn.Module):
    """End-to-end differentiable simplex policy network."""

    def __init__(self, d_in: int, depth: int = 2, width: int = 64, residual: bool = False, dropout: float = 0.12):
        super().__init__()
        self.trunk = ConfigurableTrunk(d_in, depth, width, residual=residual, dropout=dropout)
        self.head = nn.Linear(width, 3)
        nn.init.normal_(self.head.weight, 0.0, 0.05)
        nn.init.zeros_(self.head.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.trunk(x))


def instantiate_network(
    arch: str,
    d_tab: int,
    c_seq: int,
    l_tok: int,
    depth_width: str = "2x64",
    dropout: float = 0.12,
) -> nn.Module:
    depth, width, res = DEPTH_WIDTH_CONFIGS[depth_width]
    if arch == "DENSE_MLP":
        return DenseMLPNet(d_tab, depth=depth, width=width, residual=res, dropout=dropout)
    if arch == "RESNET_TABULAR":
        return ResNetTabularNet(d_tab, depth=depth, width=width, dropout=dropout)
    if arch == "GRU_SEQ":
        return GRUSeqNet(c_seq, depth=depth, width=width, residual=res, dropout=dropout)
    if arch == "CLASSIC_TDNN":
        return ClassicTDNNNet(c_seq, depth=depth, width=width, residual=res, dropout=dropout)
    if arch == "DILATED_MULTISCALE_TDNN":
        return DilatedMultiscaleTDNNNet(c_seq, depth=depth, width=width, residual=res, dropout=dropout)
    if arch == "SEQ2SEQ_WINDOW_TDNN":
        return Seq2SeqWindowTDNNNet(c_seq, depth=depth, width=width, residual=res, dropout=dropout)
    if arch == "PATCH_ATTENTION_NET":
        return PatchAttentionNet(c_seq, max_len=max(32, l_tok + 2), depth=depth, width=width, residual=res, dropout=dropout)
    if arch == "STATEFUL_HYSTERESIS_NET":
        return StatefulHysteresisNet(d_tab, depth=depth, width=width, residual=res, dropout=dropout)
    if arch == "DIFF_WEALTH_POLICY":
        return DiffWealthPolicyNet(d_tab, depth=depth, width=width, residual=res, dropout=dropout)
    raise ValueError(f"Unknown neural architecture: {arch}")


# ---------------------------------------------------------------------------
# 3. Four Loss Functions & Four Optimizers (Including SAM)
# ---------------------------------------------------------------------------

def compute_batch_loss(
    logits: torch.Tensor,
    probs: torch.Tensor,
    g_H_b: torch.Tensor,
    y_reg_b: torch.Tensor,
    y_cls_b: torch.Tensor,
    cost_t: torch.Tensor,
    H: int,
    loss_name: str,
    w_prev: torch.Tensor | None = None,
) -> torch.Tensor:
    if loss_name == "cross_entropy_3way":
        return F.cross_entropy(logits, y_cls_b, label_smoothing=0.05)

    if loss_name == "huber_excess":
        return F.huber_loss(logits, y_reg_b, delta=1.0)

    if loss_name == "pairwise_margin":
        total = logits.new_tensor(0.0)
        for a, b in ((0, 1), (0, 2), (1, 2)):
            diff_y = y_reg_b[:, a] - y_reg_b[:, b]
            sgn = torch.sign(diff_y)
            wt = torch.abs(diff_y) + 0.10
            margin = F.softplus(-sgn * (logits[:, a] - logits[:, b]) + 0.25)
            total = total + (wt * margin).mean()
        return total / 3.0

    if loss_name == "cost_aware_log_utility":
        # Horizon-normalized net relative log-utility over TBILL minus switching fee & downside risk
        scale = 1.0 / math.sqrt(max(float(H), 1.0))
        rel_g = (g_H_b - g_H_b[:, [2]]) * scale
        exp_u = (probs * rel_g).sum(dim=-1)
        if w_prev is None:
            # Compare against shifted batch row / uniform anchor to penalize extreme churn
            anchor = torch.roll(probs.detach(), shifts=1, dims=0)
            anchor[0] = 1.0 / 3.0
            turn_scale = 1.0 / max(1.0, math.sqrt(float(H)))
        else:
            anchor = w_prev
            turn_scale = 1.5 / max(1.0, math.sqrt(float(H)))
        fee_pen = turn_scale * (torch.sqrt((probs - anchor) ** 2 + 1e-8) * cost_t.view(1, 3)).sum(dim=-1)
        down_pen = 0.6 * F.relu(-exp_u).pow(2)
        ent = -(probs * torch.log(probs.clamp(min=1e-6))).sum(dim=-1)
        return -(exp_u - fee_pen - down_pen + 0.008 * ent).mean()

    raise ValueError(f"Unknown loss_name: {loss_name}")


def _build_optimizer(
    params: list[nn.Parameter],
    optimizer_name: str,
    lr: float,
    wd: float,
) -> torch.optim.Optimizer:
    if optimizer_name in ("adamw", "sam"):
        return torch.optim.AdamW(params, lr=lr, weight_decay=wd)
    if optimizer_name == "sgd_nesterov":
        return torch.optim.SGD(params, lr=lr * 6.0, momentum=0.90, nesterov=True, weight_decay=wd)
    if optimizer_name == "rmsprop":
        return torch.optim.RMSprop(params, lr=lr * 0.75, alpha=0.95, weight_decay=wd)
    raise ValueError(f"Unknown optimizer_name: {optimizer_name}")


def _sam_step(
    net: nn.Module,
    base_opt: torch.optim.Optimizer,
    loss_closure: Any,
    rho: float = 0.05,
) -> None:
    """Two-step Sharpness-Aware Minimization update."""
    params = [p for p in net.parameters() if p.requires_grad]
    base_opt.zero_grad()
    loss1 = loss_closure()
    loss1.backward()

    grad_norm = torch.norm(
        torch.stack([p.grad.norm(p=2) for p in params if p.grad is not None]),
        p=2,
    )
    scale = rho / (grad_norm + 1e-12)
    saved_eps: list[torch.Tensor] = []
    with torch.no_grad():
        for p in params:
            if p.grad is None:
                saved_eps.append(torch.zeros_like(p))
            else:
                e_w = p.grad * scale
                p.add_(e_w)
                saved_eps.append(e_w)

    base_opt.zero_grad()
    loss2 = loss_closure()
    loss2.backward()

    with torch.no_grad():
        for p, e_w in zip(params, saved_eps):
            p.sub_(e_w)

    nn.utils.clip_grad_norm_(params, 2.0)
    base_opt.step()


# ---------------------------------------------------------------------------
# 4. Single-Fold Neural & Ridge Fitters + Predictors
# ---------------------------------------------------------------------------

def fit_predict_ridge_fold(
    X_tab: np.ndarray,
    targets: dict[str, Any],
    tr_idx: np.ndarray,
    te_idx: np.ndarray,
    target_mode: str = "endpoint",
    alpha_scale: float = 0.40,
) -> np.ndarray:
    """Closed-form L2 Ridge predictor returning calibrated simplex probabilities [len(te_idx), 3]."""
    scaler = fit_tab_scaler(X_tab[tr_idx], min_valid=20)
    Xtr = apply_tab_scaler(X_tab[tr_idx], scaler).astype(np.float64)
    Xte = apply_tab_scaler(X_tab[te_idx], scaler).astype(np.float64)

    # Augment bias term
    Xtr_b = np.hstack([Xtr, np.ones((len(Xtr), 1), dtype=np.float64)])
    Xte_b = np.hstack([Xte, np.ones((len(Xte), 1), dtype=np.float64)])

    Ytr = (
        targets["y_rel_norm"][tr_idx]
        if target_mode == "endpoint"
        else targets["y_exc_scores"][tr_idx]
    ).astype(np.float64)

    d = Xtr_b.shape[1]
    reg = alpha_scale * max(len(Xtr_b), 20) * np.eye(d, dtype=np.float64)
    reg[-1, -1] = 1e-4  # Unpenalized intercept
    W = np.linalg.solve(Xtr_b.T @ Xtr_b + reg, Xtr_b.T @ Ytr)
    raw_te = Xte_b @ W
    return softmax_np(raw_te, temp=0.65)


def fit_predict_neural_fold(
    arch: str,
    win_rep: dict[str, Any],
    targets: dict[str, Any],
    tr_idx: np.ndarray,
    te_idx: np.ndarray,
    seed: int,
    config: dict[str, Any],
    prev_last_w: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Fit one causal fold on tr_idx and predict simplex probabilities/weights on te_idx."""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)

    H = int(targets["H"])
    target_mode = str(config.get("target_mode", "endpoint"))
    loss_name = str(config.get("loss", "cost_aware_log_utility" if arch in DIRECT_POLICY_ARCHS else "huber_excess"))
    optimizer_name = str(config.get("optimizer", "adamw"))
    depth_width = str(config.get("depth_width", "2x64"))
    epochs = int(config.get("epochs", 25))
    lr = float(config.get("lr", 2.0e-3))
    wd = float(config.get("wd", 2.0e-3))
    batch_size = int(config.get("batch_size", 192))
    dropout = float(config.get("dropout", 0.12))

    use_seq = arch in SEQUENCE_ARCHS
    if use_seq:
        X_raw = win_rep["X_seq"]
        scaler = fit_seq_scaler(X_raw[tr_idx], min_valid=20)
        Xtr_np = apply_seq_scaler(X_raw[tr_idx], scaler)
        Xte_np = apply_seq_scaler(X_raw[te_idx], scaler)
        d_tab, c_seq, l_tok = 1, Xtr_np.shape[2], Xtr_np.shape[1]
    else:
        X_raw = win_rep["X_tab"]
        scaler = fit_tab_scaler(X_raw[tr_idx], min_valid=20)
        Xtr_np = apply_tab_scaler(X_raw[tr_idx], scaler)
        Xte_np = apply_tab_scaler(X_raw[te_idx], scaler)
        d_tab, c_seq, l_tok = Xtr_np.shape[1], 1, 1

    net = instantiate_network(arch, d_tab=d_tab, c_seq=c_seq, l_tok=l_tok, depth_width=depth_width, dropout=dropout)
    params = [p for p in net.parameters() if p.requires_grad]
    base_opt = _build_optimizer(params, optimizer_name, lr=lr, wd=wd)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(base_opt, T_max=max(epochs, 1), eta_min=lr * 0.15)

    Xtr = torch.from_numpy(Xtr_np)
    Xte = torch.from_numpy(Xte_np)
    if target_mode == "endpoint":
        g_tr = torch.from_numpy(targets["g_H"][tr_idx].astype(np.float32))
    else:
        exc_util = targets["y_exc_scores"][tr_idx] * (0.05 * math.sqrt(max(float(H), 1.0)))
        g_tr = torch.from_numpy(exc_util.astype(np.float32))
    y_reg_tr = torch.from_numpy(
        (targets["y_rel_norm"][tr_idx] if target_mode == "endpoint" else targets["y_exc_scores"][tr_idx]).astype(
            np.float32
        )
    )
    y_cls_tr = torch.from_numpy(
        (targets["y_winner"][tr_idx] if target_mode == "endpoint" else targets["y_exc_class"][tr_idx]).astype(
            np.int64
        )
    )
    cost_t = torch.tensor(COST, dtype=torch.float32)

    N_tr = len(tr_idx)
    net.train()

    if arch == "STATEFUL_HYSTERESIS_NET":
        # Train on contiguous causal trajectory chunks so stay-gate learns true switching persistence
        chunk_len = min(64, max(16, N_tr // 3))
        n_chunks = max(8, min(20, N_tr // max(chunk_len // 2, 1)))
        max_start = max(1, N_tr - chunk_len + 1)
        for _ in range(epochs):
            starts = rng.integers(0, max_start, size=n_chunks)
            idx_c = starts[:, None] + np.arange(chunk_len)[None, :]
            xb = Xtr[idx_c]      # [B, Lc, D]
            gb = g_tr[idx_c]     # [B, Lc, 3]
            rb = y_reg_tr[idx_c] # [B, Lc, 3]
            cb = y_cls_tr[idx_c] # [B, Lc]

            def _closure_hyst() -> torch.Tensor:
                w_seq, lg_seq = net.rollout(xb)
                w_prev_seq = torch.cat([w_seq[:, :1, :].detach(), w_seq[:, :-1, :]], dim=1)
                return compute_batch_loss(
                    lg_seq.reshape(-1, 3),
                    w_seq.reshape(-1, 3),
                    gb.reshape(-1, 3),
                    rb.reshape(-1, 3),
                    cb.reshape(-1),
                    cost_t,
                    H=H,
                    loss_name=loss_name,
                    w_prev=w_prev_seq.reshape(-1, 3),
                )

            if optimizer_name == "sam":
                _sam_step(net, base_opt, _closure_hyst, rho=0.05)
            else:
                base_opt.zero_grad()
                loss = _closure_hyst()
                loss.backward()
                nn.utils.clip_grad_norm_(params, 2.0)
                base_opt.step()
            sched.step()

        net.eval()
        with torch.no_grad():
            w0_t = (
                torch.tensor(prev_last_w, dtype=torch.float32).view(1, 3)
                if prev_last_w is not None
                else None
            )
            if w0_t is not None:
                w_te, _ = net.rollout(Xte.unsqueeze(0), w0=w0_t)
                P_out = w_te.squeeze(0).numpy().astype(np.float64)
            else:
                w_te, _ = net.rollout(Xte)
                P_out = w_te.numpy().astype(np.float64)
        P_out = project_simplex(P_out)
        return P_out, P_out[-1].copy()

    # Standard mini-batch training (and contiguous mini-batch ordering for DIFF_WEALTH_POLICY)
    for _ in range(epochs):
        if arch == "DIFF_WEALTH_POLICY":
            # Contiguous blocks preserve sequential turnover structure
            start0 = int(rng.integers(0, min(batch_size, max(1, N_tr))))
            perm = np.roll(np.arange(N_tr), -start0)
        else:
            perm = rng.permutation(N_tr)

        for i in range(0, N_tr, batch_size):
            b_idx = perm[i : i + batch_size]
            if len(b_idx) < 4:
                continue
            xb = Xtr[b_idx]
            gb = g_tr[b_idx]
            rb = y_reg_tr[b_idx]
            cb = y_cls_tr[b_idx]

            def _closure_std() -> torch.Tensor:
                lg = net(xb)
                pr = F.softmax(lg, dim=-1)
                wp = None
                if arch == "DIFF_WEALTH_POLICY":
                    wp = torch.cat([pr[:1].detach(), pr[:-1]], dim=0)
                return compute_batch_loss(
                    lg,
                    pr,
                    gb,
                    rb,
                    cb,
                    cost_t,
                    H=H,
                    loss_name=loss_name,
                    w_prev=wp,
                )

            if optimizer_name == "sam":
                _sam_step(net, base_opt, _closure_std, rho=0.05)
            else:
                base_opt.zero_grad()
                loss = _closure_std()
                loss.backward()
                nn.utils.clip_grad_norm_(params, 2.0)
                base_opt.step()
        sched.step()

    net.eval()
    with torch.no_grad():
        lg_te = net(Xte).numpy().astype(np.float64)

    temp = 1.0 if loss_name in ("cross_entropy_3way", "cost_aware_log_utility") else 0.70
    P_out = softmax_np(lg_te, temp=temp)
    return P_out, P_out[-1].copy()


# ---------------------------------------------------------------------------
# 5. Strictly Causal Annual Walk-Forward Engine & Rebalancing Translators
# ---------------------------------------------------------------------------

def walkforward_predict(
    model_name: str,
    cal: pd.DatetimeIndex,
    win_rep: dict[str, Any],
    targets: dict[str, Any],
    eval_years: list[int],
    seed: int = 0,
    config: dict[str, Any] | None = None,
    max_train_cutoff_idx: int | None = None,
) -> dict[str, Any]:
    """Run causal annual expanding walk-forward refits across eval_years.

    Strict Causality Invariant:
      For prediction year Y starting at index a = idx_of(cal, f"{Y}-01-01"),
      every training origin k MUST satisfy:
        valid_x[k] and valid_y[k] and (k + H <= a - 1).
      If max_train_cutoff_idx is provided (e.g., i19_end for pre-2020 verification),
      additionally enforces k + H <= max_train_cutoff_idx.
    """
    cfg = dict(config or {})
    N = len(cal)
    H = int(targets["H"])
    P_pred = np.full((N, 3), np.nan, dtype=np.float64)
    predicted_mask = np.zeros(N, dtype=bool)
    fold_train_counts: dict[int, int] = {}
    max_label_maturity_used: dict[int, str] = {}

    prev_last_w: np.ndarray | None = None

    for y in eval_years:
        a = idx_of(cal, f"{y}-01-01")
        b = idx_of(cal, f"{y + 1}-01-01")
        a = max(0, min(a, N))
        b = max(a, min(b, N))
        if a >= b:
            continue

        # Training endpoint k + H must finish strictly on or before a - 1
        cutoff = a - 1
        if max_train_cutoff_idx is not None:
            cutoff = min(cutoff, int(max_train_cutoff_idx))

        max_origin_k = cutoff - H
        if max_origin_k < 0:
            continue

        cand_mask = win_rep["valid_x"].copy() & targets["valid_y"].copy()
        cand_mask[max_origin_k + 1 :] = False
        tr_idx = np.flatnonzero(cand_mask)

        te_valid = np.flatnonzero(win_rep["valid_x"][a:b]) + a
        if len(te_valid) == 0:
            continue

        fold_train_counts[y] = int(len(tr_idx))
        if len(tr_idx) < 40:
            P_pred[te_valid] = 1.0 / 3.0
            predicted_mask[te_valid] = True
            continue

        last_mat_idx = int(tr_idx[-1] + H)
        assert last_mat_idx <= cutoff, f"Label maturity leak: {last_mat_idx} > {cutoff}"
        max_label_maturity_used[y] = str(cal[last_mat_idx].date())

        if model_name == "RIDGE_RELATIVE":
            p_fold = fit_predict_ridge_fold(
                win_rep["X_tab"],
                targets,
                tr_idx,
                te_valid,
                target_mode=str(cfg.get("target_mode", "endpoint")),
                alpha_scale=float(cfg.get("alpha_scale", 0.40)),
            )
        else:
            fold_seed = BASE_SEED + 1009 * int(seed) + 37 * int(y) + 7 * int(H)
            p_fold, prev_last_w = fit_predict_neural_fold(
                model_name,
                win_rep,
                targets,
                tr_idx,
                te_valid,
                seed=fold_seed,
                config=cfg,
                prev_last_w=prev_last_w,
            )

        P_pred[te_valid] = p_fold
        predicted_mask[te_valid] = True

    return {
        "P_pred": P_pred,
        "predicted_mask": predicted_mask,
        "fold_train_counts": fold_train_counts,
        "max_label_maturity_used": max_label_maturity_used,
    }


def translate_signals_to_weights(
    P_pred: np.ndarray,
    start: int,
    end: int,
    H: int,
    lag: int = 1,
    rule: str = "conviction_hysteresis",
    direct_policy: bool = False,
) -> tuple[np.ndarray, np.ndarray]:
    """Translate causal model simplex outputs into (W_target [T, 3], rebal_mask [T]).

    Step-local causal translation: decision for return R[t] (t in start..end-1) reads only
    P_pred[t - lag]. Non-rebalance days emit rebal_mask[k] = False (explicit HOLD at 0.0 fee).
    """
    assert start - lag >= 0, f"start={start} < lag={lag}"
    raw = P_pred[start - lag : end - lag].copy()
    bad = ~np.isfinite(raw).all(axis=1)
    if np.any(bad):
        raw[bad] = 1.0 / 3.0
    P_lag = project_simplex(raw)
    T = len(P_lag)

    if direct_policy:
        w_cand = P_lag
    else:
        # Sharpen relative probabilities modestly toward conviction leaders
        w_cand = project_simplex(P_lag ** 1.85)

    if rule == "rolling_H":
        step_H = max(1, int(H))
        rmask = (np.arange(T) % step_H) == 0
        rmask[0] = True
        return w_cand, rmask

    if rule == "conviction_hysteresis":
        W_out = np.empty((T, 3), dtype=np.float64)
        rmask = np.zeros(T, dtype=bool)
        min_hold = 1 if direct_policy else max(1, min(int(H) // 3, 15))
        deadband = 0.045 if direct_policy else min(0.22, 0.075 + 0.015 * math.log1p(float(H)))

        w_active = w_cand[0].copy()
        W_out[0] = w_active
        rmask[0] = True
        held_days = 1

        for k in range(1, T):
            cand = w_cand[k]
            l1_half = 0.5 * float(np.abs(cand - w_active).sum())
            # Defensive TBILL override bypasses min_hold when cash/Treasury probability surges
            defensive_override = (P_lag[k, 2] >= 0.52) and (w_active[2] < 0.45) and (l1_half >= 0.10)
            if defensive_override or ((held_days >= min_hold) and (l1_half >= deadband)):
                w_active = cand.copy()
                W_out[k] = w_active
                rmask[k] = True
                held_days = 1
            else:
                W_out[k] = w_active
                rmask[k] = False
                held_days += 1
        return W_out, rmask

    raise ValueError(f"Unknown rebalancing rule: {rule}")


# ---------------------------------------------------------------------------
# 6. Static & Prior-Round Benchmark Allocators (Unified Ledger Compatible)
# ---------------------------------------------------------------------------

def build_benchmark_allocation(
    name: str,
    bundle: dict[str, Any],
    start: int,
    end: int,
    lag: int = 1,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (W_target [T, 3], rebal_mask [T]) for static and prior-round comparators."""
    T = end - start
    cal_slice = bundle["cal"][start:end]

    if name == "BUY_HOLD_BTC":
        W = np.tile(np.array([1.0, 0.0, 0.0]), (T, 1))
        rm = np.zeros(T, dtype=bool)
        rm[0] = True
        return W, rm

    if name == "BUY_HOLD_MSCI":
        W = np.tile(np.array([0.0, 1.0, 0.0]), (T, 1))
        rm = np.zeros(T, dtype=bool)
        rm[0] = True
        return W, rm

    if name == "BUY_HOLD_TBILL":
        W = np.tile(np.array([0.0, 0.0, 1.0]), (T, 1))
        rm = np.zeros(T, dtype=bool)
        rm[0] = True
        return W, rm

    if name in ("SIXTY_FORTY", "EQUAL_WEIGHT"):
        target = np.array([0.0, 0.60, 0.40]) if name == "SIXTY_FORTY" else np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0])
        W = np.tile(target, (T, 1))
        qtr = cal_slice.quarter.values
        rm = np.zeros(T, dtype=bool)
        rm[0] = True
        rm[1:] = qtr[1:] != qtr[:-1]
        return W, rm

    if name == "JOINT_OR_ALARM":
        fl = bundle["lead_fc"]
        fs = bundle["causal_stress_fc"] if bundle["cut"] else bundle["stress_fc"]

        def _pos(F_arr: np.ndarray) -> np.ndarray:
            risky = 1
            cash = False
            out = np.empty(T, dtype=np.int64)
            for k, t in enumerate(range(start - lag, end - lag)):
                b_v, m_v = float(F_arr[t, 0]), float(F_arr[t, 1])
                need = 0.5 * abs(m_v)
                d = b_v - m_v
                if d >= need and d > 0.0:
                    risky = 0
                elif -d >= need and d < 0.0:
                    risky = 1
                cash = (b_v < 0.0) and (m_v < 0.0)
                out[k] = 2 if cash else risky
            return out

        pa = _pos(fl)
        pb = _pos(fs)
        pos = np.where(pa != 0, pa, pb)
        W = pos_to_weights(pos, 3)
        rm = np.ones(T, dtype=bool)
        return W, rm

    raise ValueError(f"Unknown benchmark allocator: {name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 18 multi-horizon neural models zero-data self-check.")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup check across all 9 architectures.")
    args = parser.parse_args()
    if not args.check:
        parser.print_help()
        return

    from data18 import build_horizon_targets, build_window_representations, wealth_ledger

    rng = np.random.default_rng(18)
    N, C = 420, 12
    cal = pd.bdate_range("2017-01-02", periods=N)
    S = rng.normal(0.0, 1.0, size=(N, C))
    px = 100.0 * np.exp(np.cumsum(rng.normal(0.0002, 0.012, size=(N, 3)), axis=0))
    R = px[1:] / px[:-1] - 1.0

    rep = build_window_representations(S, W=21)
    tgt = build_horizon_targets(px, H=5)

    checked = []
    for arch in (*NEURAL_ARCHS, "RIDGE_RELATIVE"):
        wf = walkforward_predict(
            arch,
            cal,
            rep,
            tgt,
            eval_years=[2018],
            seed=0,
            config={"epochs": 4, "depth_width": "1x32", "optimizer": "adamw", "loss": "huber_excess"},
        )
        i0 = idx_of(cal, "2018-02-01")
        i1 = min(N - 1, i0 + 60)
        W_h, rm_h = translate_signals_to_weights(
            wf["P_pred"], i0, i1, H=5, lag=1, rule="conviction_hysteresis", direct_policy=(arch in DIRECT_POLICY_ARCHS)
        )
        led = wealth_ledger(W_h, R[i0:i1], rebal_mask=rm_h)
        assert np.isfinite(led["wealth"][-1]) and led["wealth"][-1] > 0.0
        checked.append(arch)

    # Verify SAM, SGD+Nesterov, RMSprop, and all 4 losses
    for opt_n, loss_n in zip(OPTIMIZERS, LOSSES):
        wf_v = walkforward_predict(
            "DENSE_MLP",
            cal,
            rep,
            tgt,
            eval_years=[2018],
            seed=1,
            config={"epochs": 3, "depth_width": "2x64", "optimizer": opt_n, "loss": loss_n},
        )
        assert int(wf_v["predicted_mask"].sum()) > 0

    print(
        json.dumps(
            {
                "status": "ok",
                "mode": "zero-data-check",
                "models_verified": checked,
                "optimizers_verified": list(OPTIMIZERS),
                "losses_verified": list(LOSSES),
            }
        )
    )


if __name__ == "__main__":
    main()
