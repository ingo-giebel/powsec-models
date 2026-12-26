"""Round 16 TDNN architectures, baselines, causal walk-forward training, and statistical scoring."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import copy
import math
import os
from typing import Any

import numpy as np
import pandas as pd
from scipy import optimize, stats
import torch
from torch import nn
import torch.nn.functional as F

for _env_k in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_env_k, "1")
torch.set_num_threads(1)

TDNN_ARCHS = (
    "CLASSIC_TDNN",
    "DILATED_MULTISCALE_TDNN",
    "SEQ2SEQ_WINDOW_TDNN",
    "PATCH_DELAY_NET",
    "PLASTIC_REWIRING_TDNN",
)

ALL_MODELS = (
    *TDNN_ARCHS,
    "DENSE_SUMMARY",
    "HAR_LINEAR",
    "TRAILING_BASERATE",
    "EMPIRICAL_PERSISTENCE",
)

DEFAULT_CONFIG: dict[str, Any] = {
    "seed": 20261226,
    "ensemble_members": 5,
    "windows": (21, 63, 126),
    "horizons": (7, 14, 30),
    "embargo_days": 35,
    "train_steps": 600,
    "batch_size": 256,
    "lr": 2.0e-3,
    "lr_final": 5.0e-4,
    "weight_decay": 1.0e-3,
    "eval_every": 25,
    "dropout": 0.10,
    "hidden_channels": 32,
    "plastic_units": 48,
    "classic_delays_l1": (0, 1, 2, 3, 5, 8, 13, 21),
    "classic_delays_l2": (0, 2, 4, 8),
    "dilated_fast": (1, 2, 4),
    "dilated_slow": (8, 16, 32),
    "patch_len": 7,
    "patch_stride": 3,
    "rewire_density": 0.20,
    "rewire_every": 60,
    "rewire_stop_frac": 0.75,
    "rewire_prune_max": 0.25,
    "rewire_prune_min": 0.05,
    "dense_widths": (48, 24),
    "har_ridge_penalty": 0.05,
    "har_logistic_penalty": 0.03,
    "persistence_window": 63,
    "costs": {"BTC": 0.0020, "MSCI": 0.0005, "TBILL": 0.0002},
    "start_capital_usd": 100000.0,
    "rebalance_band": 0.20,
    "bootstrap_block": 28,
    "bootstrap_draws": 2000,
    "shift_guard_days": 21,
}


def expit_np(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def logit_np(p: np.ndarray | float) -> np.ndarray | float:
    q = np.clip(p, 1e-5, 1.0 - 1e-5)
    return np.log(q / (1.0 - q))


def softmax_np(z: np.ndarray) -> np.ndarray:
    s = z - np.max(z, axis=-1, keepdims=True)
    e = np.exp(np.clip(s, -40.0, 40.0))
    return e / np.sum(e, axis=-1, keepdims=True)


# ---------------------------------------------------------------------------
# Batched E-member neural building blocks
# ---------------------------------------------------------------------------


class ELinear(nn.Module):
    """Independent linear layer for E ensemble members trained in one batched tensor."""

    def __init__(
        self,
        e_members: int,
        in_features: int,
        out_features: int,
        zero: bool = False,
        init_scale: float = 1.0,
        gen: torch.Generator | None = None,
    ) -> None:
        super().__init__()
        if zero:
            w = torch.zeros(e_members, in_features, out_features)
        else:
            bound = float(init_scale) / math.sqrt(max(1, in_features))
            w = torch.empty(e_members, in_features, out_features).uniform_(-bound, bound, generator=gen)
        self.w = nn.Parameter(w)
        self.b = nn.Parameter(torch.zeros(e_members, 1, out_features))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        shape = x.shape
        flat = x.reshape(shape[0], -1, shape[-1])
        out = torch.baddbmm(self.b, flat, self.w)
        return out.reshape(*shape[:-1], -1)


class ECausalDelayTap(nn.Module):
    """Waibel-style tapped delay line with shift-invariant weights inside [0 .. W-1]."""

    def __init__(
        self,
        e_members: int,
        in_ch: int,
        out_ch: int,
        delays: tuple[int, ...],
        gen: torch.Generator | None = None,
    ) -> None:
        super().__init__()
        self.delays = tuple(int(d) for d in delays)
        self.in_ch = in_ch
        self.out_ch = out_ch
        self.proj = ELinear(e_members, len(self.delays) * in_ch, out_ch, gen=gen)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: [E, B, W, C], index W-1 is current day t
        e_m, b_sz, w_len, c_in = x.shape
        k_taps = len(self.delays)
        c_out = self.out_ch
        w_amx = (
            self.proj.w.reshape(e_m, k_taps, c_in, c_out)
            .permute(0, 2, 1, 3)
            .reshape(e_m, c_in, k_taps * c_out)
        )
        p_all = torch.bmm(x.reshape(e_m, b_sz * w_len, c_in), w_amx).reshape(
            e_m, b_sz, w_len, k_taps, c_out
        )
        terms = [self.proj.b.unsqueeze(2)]
        for j, d in enumerate(self.delays):
            if d == 0:
                terms.append(p_all[:, :, :, j, :])
            elif d < w_len:
                terms.append(F.pad(p_all[:, :, : w_len - d, j, :], (0, 0, d, 0)))
        out = terms[0]
        for t_j in terms[1:]:
            out = out + t_j
        return out


class ECausalDilatedBlock(nn.Module):
    """Causal dilated 1D convolution block (kernel=3, dilation=d) batched across E members via AMX bmm."""

    def __init__(
        self,
        e_members: int,
        channels: int,
        dilation: int,
        dropout: float,
        gen: torch.Generator | None = None,
    ) -> None:
        super().__init__()
        self.e_members = e_members
        self.channels = channels
        self.dilation = int(dilation)
        self.tap = ECausalDelayTap(
            e_members,
            channels,
            channels,
            delays=(0, int(dilation), 2 * int(dilation)),
            gen=gen,
        )
        self.drop = dropout

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: [E, B, W, H]
        h_ch = self.channels
        z = F.layer_norm(x, (h_ch,))
        z = F.silu(self.tap(z))
        z = F.dropout(z, p=self.drop, training=self.training)
        return x + z


def _stats_pool(z: torch.Tensor) -> torch.Tensor:
    """Concatenate temporal mean, std, max, and final aligned step over axis 2."""
    mean = z.mean(dim=2)
    std = torch.sqrt(z.var(dim=2, unbiased=False) + 1e-5)
    amax = z.amax(dim=2)
    last = z[:, :, -1, :]
    return torch.cat([mean, std, amax, last], dim=-1)


class TDNNForecaster(nn.Module):
    """Unified multi-task wrapper for all 5 TDNN architectures and DENSE_SUMMARY."""

    def __init__(
        self,
        arch: str,
        window: int,
        in_channels: int,
        summary_dim: int,
        cfg: dict[str, Any],
        base_stats: dict[str, np.ndarray],
        seed: int,
    ) -> None:
        super().__init__()
        self.arch = arch
        self.window = int(window)
        self.in_channels = int(in_channels)
        self.summary_dim = int(summary_dim)
        self.e_members = int(cfg["ensemble_members"])
        self.h_dim = int(cfg["hidden_channels"])
        self.drop = float(cfg["dropout"])
        e_m = self.e_members
        h_ch = self.h_dim
        gen = torch.Generator().manual_seed(int(seed))

        for k, arr in base_stats.items():
            self.register_buffer(k, torch.tensor(np.asarray(arr, dtype=np.float32)))

        if arch == "CLASSIC_TDNN":
            self.tap1 = ECausalDelayTap(e_m, in_channels, h_ch, tuple(cfg["classic_delays_l1"]), gen=gen)
            self.tap2 = ECausalDelayTap(e_m, h_ch, h_ch, tuple(cfg["classic_delays_l2"]), gen=gen)
            self.neck = ELinear(e_m, 4 * h_ch, h_ch, gen=gen)
            feat_dim = h_ch

        elif arch == "DILATED_MULTISCALE_TDNN":
            self.in_proj = ELinear(e_m, in_channels, h_ch, gen=gen)
            self.fast_blocks = nn.ModuleList(
                [ECausalDilatedBlock(e_m, h_ch, d, self.drop, gen=gen) for d in cfg["dilated_fast"]]
            )
            self.slow_blocks = nn.ModuleList(
                [ECausalDilatedBlock(e_m, h_ch, d, self.drop, gen=gen) for d in cfg["dilated_slow"]]
            )
            self.gate_proj = ELinear(e_m, 2 * h_ch + 4, h_ch, gen=gen)
            self.neck = ELinear(e_m, 4 * h_ch, h_ch, gen=gen)
            self.last_gate_mean: torch.Tensor | None = None
            feat_dim = h_ch

        elif arch == "SEQ2SEQ_WINDOW_TDNN":
            self.enc_tap1 = ECausalDelayTap(e_m, in_channels, h_ch, (0, 1, 2, 4, 8, 16), gen=gen)
            self.enc_tap2 = ECausalDelayTap(e_m, h_ch, h_ch, (0, 3, 7), gen=gen)
            self.ctx_proj = ELinear(e_m, 3 * h_ch, h_ch, gen=gen)
            self.step_emb = nn.Parameter(torch.randn(e_m, 3, h_ch, generator=gen) * 0.05)
            self.dec_in = ELinear(e_m, 2 * h_ch, 2 * h_ch, gen=gen)
            self.sub_head = ELinear(e_m, h_ch, 4, init_scale=0.05, gen=gen)  # [log_span_res, log_rvar_res, up_logit_res, dn_logit_res]
            self.neck = ELinear(e_m, 3 * h_ch + 12, h_ch, gen=gen)
            feat_dim = h_ch

        elif arch == "PATCH_DELAY_NET":
            self.patch_len = int(cfg["patch_len"])
            self.patch_stride = int(cfg["patch_stride"])
            starts = list(range(self.window - self.patch_len, -1, -self.patch_stride))[::-1]
            if not starts:
                starts = [0]
            self.patch_starts = tuple(starts)
            n_p = len(self.patch_starts)
            eff_plen = min(self.patch_len, self.window)
            self.eff_plen = eff_plen
            self.patch_enc1 = ELinear(e_m, eff_plen * in_channels, h_ch, gen=gen)
            self.patch_enc2 = ELinear(e_m, h_ch, h_ch, gen=gen)
            self.q_proj = ELinear(e_m, h_ch, h_ch, gen=gen)
            self.k_proj = ELinear(e_m, h_ch, h_ch, gen=gen)
            self.v_proj = ELinear(e_m, h_ch, h_ch, gen=gen)
            self.delay_bias = nn.Parameter(torch.zeros(e_m, 1, n_p))
            self.neck = ELinear(e_m, 3 * h_ch, h_ch, gen=gen)
            self.last_patch_alpha: torch.Tensor | None = None
            feat_dim = h_ch

        elif arch == "PLASTIC_REWIRING_TDNN":
            p_units = int(cfg["plastic_units"])
            self.p_units = p_units
            rho = float(cfg["rewire_density"])
            in_flat = self.window * in_channels
            self.tap_lin = ELinear(e_m, in_flat, p_units, gen=gen)
            init_mask = (torch.rand(e_m, in_flat, p_units, generator=gen) < rho).float()
            # Ensure every unit starts with at least 2 active taps
            for e_i in range(e_m):
                empty = init_mask[e_i].sum(dim=0) < 2
                if empty.any():
                    init_mask[e_i, :2, empty] = 1.0
            with torch.no_grad():
                self.tap_lin.w.mul_(1.0 / math.sqrt(max(rho, 0.05)))
            self.register_buffer("tap_mask", init_mask.clone())
            self.register_buffer("initial_tap_mask", init_mask.clone())
            self.register_buffer("unit_utility", torch.ones(e_m, p_units) * 0.1)
            self.register_buffer("unit_age", torch.zeros(e_m, p_units))
            self.mix = ELinear(e_m, p_units, h_ch, gen=gen)
            self.rewired_count = 0
            self.replaced_units = 0
            feat_dim = h_ch

        elif arch == "DENSE_SUMMARY":
            w1, w2 = int(cfg["dense_widths"][0]), int(cfg["dense_widths"][1])
            self.fc1 = ELinear(e_m, summary_dim, w1, gen=gen)
            self.fc2 = ELinear(e_m, w1, w2, gen=gen)
            feat_dim = w2

        else:
            raise ValueError(f"Unknown architecture: {arch}")

        # Linear skip from standardized final-step summary features + small-scale residual neural head
        self.linear_skip = ELinear(e_m, summary_dim, 24, zero=True, gen=gen)
        self.head = ELinear(e_m, feat_dim, 24, init_scale=0.05, gen=gen)

    def _norm_seq(self, seq: torch.Tensor) -> torch.Tensor:
        z = (seq - self.seq_mean) / self.seq_std
        return torch.nan_to_num(z, 0.0, 0.0, 0.0).clamp(-6.0, 6.0)

    def _norm_sum(self, summary: torch.Tensor) -> torch.Tensor:
        z = (summary - self.sum_mean) / self.sum_std
        return torch.nan_to_num(z, 0.0, 0.0, 0.0).clamp(-6.0, 6.0)

    def forward(
        self,
        seq: torch.Tensor,
        summary: torch.Tensor,
        anchor_span: torch.Tensor,
        anchor_rvar: torch.Tensor,
    ) -> dict[str, torch.Tensor]:
        # seq: [E, B, W, C], summary: [E, B, S], anchors: [E, B, 3]
        x = self._norm_seq(seq)
        s = self._norm_sum(summary)
        sub_out: dict[str, torch.Tensor] = {}

        if self.arch == "CLASSIC_TDNN":
            z = F.dropout(F.silu(F.layer_norm(self.tap1(x), (self.h_dim,))), self.drop, self.training)
            z = F.silu(F.layer_norm(self.tap2(z), (self.h_dim,)))
            pooled = _stats_pool(z)
            feat = F.dropout(F.silu(self.neck(pooled)), self.drop, self.training)

        elif self.arch == "DILATED_MULTISCALE_TDNN":
            z0 = F.silu(self.in_proj(x))
            zf = z0
            for blk in self.fast_blocks:
                zf = blk(zf)
            zs = z0
            for blk in self.slow_blocks:
                zs = blk(zs)
            # Explicit volatility compression (ch 5) and volume-range divergence (ch 8 - ch 6)
            comp_now = x[:, :, -1, 5:6]
            comp_mean = x[:, :, -min(14, self.window) :, 5:6].mean(dim=2)
            div_now = x[:, :, -1, 8:9] - x[:, :, -1, 6:7]
            div_mean = (x[:, :, -min(14, self.window) :, 8:9] - x[:, :, -min(14, self.window) :, 6:7]).mean(dim=2)
            gate_in = torch.cat([zf[:, :, -1, :], zs[:, :, -1, :], comp_now, comp_mean, div_now, div_mean], dim=-1)
            gate = torch.sigmoid(self.gate_proj(gate_in))
            self.last_gate_mean = gate.detach().mean(dim=(0, 1))
            fused = gate.unsqueeze(2) * zf + (1.0 - gate.unsqueeze(2)) * zs
            cat_feat = torch.cat([fused[:, :, -1, :], zf[:, :, -1, :], zs[:, :, -1, :], fused.mean(dim=2)], dim=-1)
            feat = F.dropout(F.silu(self.neck(cat_feat)), self.drop, self.training)

        elif self.arch == "SEQ2SEQ_WINDOW_TDNN":
            z1 = F.silu(F.layer_norm(self.enc_tap1(x), (self.h_dim,)))
            z2 = F.silu(F.layer_norm(self.enc_tap2(z1), (self.h_dim,)))
            k_fast = min(7, self.window)
            k_mid = min(21, self.window)
            c_fast = z2[:, :, -k_fast:, :].mean(dim=2)
            c_mid = z2[:, :, -k_mid:, :].mean(dim=2)
            c_slow = z2.mean(dim=2)
            h_dec = torch.tanh(self.ctx_proj(torch.cat([c_fast, c_mid, c_slow], dim=-1)))
            ctxs = (c_fast, c_mid, c_slow)
            dec_states = []
            sub_preds = []
            for m_i in range(3):
                step_c = ctxs[m_i] + self.step_emb[:, m_i : m_i + 1, :]
                ug = self.dec_in(torch.cat([h_dec, step_c], dim=-1))
                u_gate = torch.sigmoid(ug[..., : self.h_dim])
                cand = torch.tanh(ug[..., self.h_dim :])
                h_dec = (1.0 - u_gate) * h_dec + u_gate * cand
                dec_states.append(h_dec)
                sub_preds.append(self.sub_head(h_dec))
            sub_raw = torch.stack(sub_preds, dim=2)  # [E, B, 3, 4]
            # Sub-window predictions anchored to trailing scale
            sub_span_anc = torch.stack(
                [anchor_span[..., 0], anchor_span[..., 0], anchor_span[..., 1]], dim=-1
            )
            sub_rvar_anc = anchor_rvar
            sub_log_span = sub_span_anc + 3.0 * torch.tanh(sub_raw[..., 0] / 3.0)
            sub_log_rvar = sub_rvar_anc + 4.0 * torch.tanh(sub_raw[..., 1] / 4.0)
            sub_up_logit = self.base_sub_up + sub_raw[..., 2]
            sub_dn_logit = self.base_sub_dn + sub_raw[..., 3]
            sub_out = {
                "sub_log_span": sub_log_span,
                "sub_log_rvar": sub_log_rvar,
                "sub_up_logit": sub_up_logit,
                "sub_dn_logit": sub_dn_logit,
            }
            flat_dec = torch.cat([*dec_states, sub_raw.flatten(start_dim=2)], dim=-1)
            feat = F.dropout(F.silu(self.neck(flat_dec)), self.drop, self.training)

        elif self.arch == "PATCH_DELAY_NET":
            patches = []
            for st in self.patch_starts:
                seg = x[:, :, st : st + self.eff_plen, :].flatten(start_dim=2)
                patches.append(seg)
            p_tensor = torch.stack(patches, dim=2)  # [E, B, N_p, plen*C]
            zp = F.silu(F.layer_norm(self.patch_enc1(p_tensor), (self.h_dim,)))
            zp = zp + F.dropout(F.silu(self.patch_enc2(zp)), self.drop, self.training)
            q_now = self.q_proj(zp[:, :, -1:, :])  # [E, B, 1, H]
            keys = self.k_proj(zp)  # [E, B, N_p, H]
            vals = self.v_proj(zp)
            # Reverse order index so lag 0 = latest patch, lag N_p-1 = oldest patch
            keys_rev = torch.flip(keys, dims=[2])
            vals_rev = torch.flip(vals, dims=[2])
            scores = (q_now * keys_rev).sum(dim=-1) / math.sqrt(self.h_dim) + self.delay_bias
            alpha = torch.softmax(scores, dim=-1)  # [E, B, N_p] over patch lags 0, 1, ...
            self.last_patch_alpha = alpha.detach().mean(dim=(0, 1))
            gated = (alpha.unsqueeze(-1) * vals_rev).sum(dim=2)
            cat_p = torch.cat([zp[:, :, -1, :], gated, zp.amax(dim=2)], dim=-1)
            feat = F.dropout(F.silu(self.neck(cat_p)), self.drop, self.training)

        elif self.arch == "PLASTIC_REWIRING_TDNN":
            flat_x = x.flatten(start_dim=2)  # [E, B, W*C]
            eff_w = self.tap_lin.w * self.tap_mask
            h_p = torch.tanh(torch.baddbmm(self.tap_lin.b, flat_x, eff_w))
            if self.training:
                with torch.no_grad():
                    act_std = h_p.detach().std(dim=1)
                    out_mag = self.mix.w.detach().abs().mean(dim=-1)
                    util = act_std * out_mag
                    self.unit_utility.mul_(0.95).add_(0.05 * util)
                    self.unit_age.add_(1.0)
            feat = F.dropout(F.silu(F.layer_norm(self.mix(h_p), (self.h_dim,))), self.drop, self.training)

        elif self.arch == "DENSE_SUMMARY":
            h1 = F.dropout(F.silu(self.fc1(s)), self.drop, self.training)
            feat = F.dropout(F.silu(self.fc2(h1)), self.drop, self.training)

        raw24 = self.linear_skip(s) + self.head(feat)
        # Partition 24 outputs:
        # 0..9   -> bin_logits [E, B, 3 horizons, 3 thresholds]
        # 9..18  -> dir3_logits [E, B, 3 horizons, 3 classes]
        # 18..21 -> log_span residual [E, B, 3 horizons]
        # 21..24 -> log_rvar residual [E, B, 3 horizons]
        bin_logits = self.base_bin + raw24[..., 0:9].reshape(self.e_members, -1, 3, 3)
        dir3_logits = self.base_dir3 + raw24[..., 9:18].reshape(self.e_members, -1, 3, 3)
        span_res = raw24[..., 18:21]
        rvar_res = raw24[..., 21:24]

        if self.arch == "SEQ2SEQ_WINDOW_TDNN":
            # Structural variance additivity anchor from predicted sub-windows [days 1..7, 8..14, 15..30]
            v1 = torch.exp(sub_out["sub_log_rvar"][..., 0])
            v2 = torch.exp(sub_out["sub_log_rvar"][..., 1])
            v3 = torch.exp(sub_out["sub_log_rvar"][..., 2])
            agg_rvar = torch.stack(
                [
                    torch.log(v1 + 1e-9),
                    torch.log((7.0 * v1 + 7.0 * v2) / 14.0 + 1e-9),
                    torch.log((7.0 * v1 + 7.0 * v2 + 16.0 * v3) / 30.0 + 1e-9),
                ],
                dim=-1,
            )
            r1 = torch.exp(sub_out["sub_log_span"][..., 0])
            r2 = torch.exp(sub_out["sub_log_span"][..., 1])
            r3 = torch.exp(sub_out["sub_log_span"][..., 2])
            agg_span = torch.stack(
                [
                    torch.log(r1 + 1e-6),
                    torch.log(torch.sqrt(r1 * r1 + r2 * r2) + 1e-6),
                    torch.log(torch.sqrt(r1 * r1 + r2 * r2 + r3 * r3) + 1e-6),
                ],
                dim=-1,
            )
            log_span = agg_span + 3.0 * torch.tanh(span_res / 3.0)
            log_rvar = agg_rvar + 4.0 * torch.tanh(rvar_res / 4.0)
        else:
            log_span = anchor_span + 3.5 * torch.tanh(span_res / 3.5)
            log_rvar = anchor_rvar + 4.5 * torch.tanh(rvar_res / 4.5)

        return {
            "bin_logits": bin_logits,
            "dir3_logits": dir3_logits,
            "log_span": log_span,
            "log_rvar": log_rvar,
            **sub_out,
        }

    def rewire_step(self, batch: dict[str, torch.Tensor], frac: float, gen: torch.Generator) -> None:
        """Dynamic sparse delay-tap pruning + gradient-guided regrowth + dormant unit replacement."""
        if self.arch != "PLASTIC_REWIRING_TDNN":
            return
        self.train()
        x = self._norm_seq(batch["seq"]).flatten(start_dim=2)
        s = self._norm_sum(batch["summary"])
        full_w = (self.tap_lin.w * self.tap_mask).detach().requires_grad_(True)
        h_p = torch.tanh(torch.baddbmm(self.tap_lin.b.detach(), x, full_w))
        feat = F.silu(F.layer_norm(self.mix(h_p), (self.h_dim,)))
        raw24 = self.linear_skip(s) + self.head(feat)
        probe_out = {
            "bin_logits": self.base_bin + raw24[..., 0:9].reshape(self.e_members, -1, 3, 3),
            "dir3_logits": self.base_dir3 + raw24[..., 9:18].reshape(self.e_members, -1, 3, 3),
            "log_span": batch["anchor_span"] + 3.5 * torch.tanh(raw24[..., 18:21] / 3.5),
            "log_rvar": batch["anchor_rvar"] + 4.5 * torch.tanh(raw24[..., 21:24] / 4.5),
        }
        loss = compute_multitask_loss(probe_out, batch).sum()
        loss.backward()
        grad = full_w.grad.detach().abs()

        with torch.no_grad():
            for e_i in range(self.e_members):
                m = self.tap_mask[e_i]
                active = m > 0.5
                n_act = int(active.sum().item())
                k = int(frac * n_act)
                if k > 0:
                    w_mag = torch.where(active, self.tap_lin.w[e_i].abs(), torch.tensor(float("inf")))
                    cut_idx = w_mag.flatten().topk(k, largest=False).indices
                    m.view(-1)[cut_idx] = 0.0

                    g_mag = torch.where(m > 0.5, torch.tensor(float("-inf")), grad[e_i])
                    grow_idx = g_mag.flatten().topk(k, largest=True).indices
                    m.view(-1)[grow_idx] = 1.0
                    self.tap_lin.w[e_i].view(-1)[grow_idx] = 0.0
                    self.rewired_count += k

                # Plastic replacement of dormant mature delay units
                med_u = float(self.unit_utility[e_i].median().item())
                dormant = (self.unit_age[e_i] >= 120.0) & (self.unit_utility[e_i] < 0.02 * max(med_u, 1e-6))
                if dormant.any():
                    u_idx = int(torch.nonzero(dormant, as_tuple=False)[0].item())
                    n_taps = max(2, int(round(m[:, u_idx].sum().item())))
                    m[:, u_idx] = 0.0
                    top_lags = grad[e_i, :, u_idx].topk(min(n_taps, m.shape[0])).indices
                    m[top_lags, u_idx] = 1.0
                    bound = 1.0 / math.sqrt(max(1, n_taps))
                    self.tap_lin.w[e_i, :, u_idx].zero_()
                    self.tap_lin.w[e_i, top_lags, u_idx] = torch.empty(len(top_lags)).uniform_(
                        -bound, bound, generator=gen
                    )
                    self.tap_lin.b[e_i, 0, u_idx] = 0.0
                    self.mix.w[e_i, u_idx, :].zero_()
                    self.unit_utility[e_i, u_idx] = med_u
                    self.unit_age[e_i, u_idx] = 0.0
                    self.replaced_units += 1


def _qlike_tensor(logf: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    log_t = torch.log(target.clamp(min=1e-8))
    diff = (log_t - logf).clamp(-10.0, 10.0)
    return torch.exp(diff) - diff - 1.0


def compute_multitask_loss(out: dict[str, torch.Tensor], batch: dict[str, torch.Tensor]) -> torch.Tensor:
    """Per-member [E] proper scoring loss across Q1 (BCE), Q2 (QLIKE + log-Huber), and Q3 (3-class CE)."""
    l_bin = F.binary_cross_entropy_with_logits(out["bin_logits"], batch["y_bin"], reduction="none").mean(dim=(1, 2, 3))

    e_m, b_sz = out["dir3_logits"].shape[:2]
    ce_flat = F.cross_entropy(
        out["dir3_logits"].reshape(-1, 3),
        batch["y_dir3"].reshape(-1),
        reduction="none",
    ).reshape(e_m, b_sz, 3)
    l_dir3 = ce_flat.mean(dim=(1, 2))

    q_span = _qlike_tensor(out["log_span"], batch["y_span"]).mean(dim=(1, 2))
    q_rvar = _qlike_tensor(out["log_rvar"], batch["y_rvar"]).mean(dim=(1, 2))
    h_span = F.huber_loss(out["log_span"], torch.log(batch["y_span"].clamp(min=1e-6)), reduction="none", delta=1.0).mean(dim=(1, 2))
    h_rvar = F.huber_loss(out["log_rvar"], torch.log(batch["y_rvar"].clamp(min=1e-8)), reduction="none", delta=1.5).mean(dim=(1, 2))

    total = l_bin + l_dir3 + 0.6 * (q_span + q_rvar) + 0.25 * (h_span + h_rvar)

    if "sub_log_span" in out and "y_sub_span" in batch:
        qs_sub = _qlike_tensor(out["sub_log_span"], batch["y_sub_span"]).mean(dim=(1, 2))
        qv_sub = _qlike_tensor(out["sub_log_rvar"], batch["y_sub_rvar"]).mean(dim=(1, 2))
        bu_sub = F.binary_cross_entropy_with_logits(out["sub_up_logit"], batch["y_sub_up"], reduction="none").mean(dim=(1, 2))
        bd_sub = F.binary_cross_entropy_with_logits(out["sub_dn_logit"], batch["y_sub_dn"], reduction="none").mean(dim=(1, 2))
        total = total + 0.35 * (qs_sub + qv_sub + bu_sub + bd_sub)
    return total


# ---------------------------------------------------------------------------
# Causal indexing, embargoed validation splits, and batch assembly
# ---------------------------------------------------------------------------


def eligible_rows(
    panel: dict[str, Any],
    window: int,
    cutoff_day: str | None = None,
    start_day: str | None = None,
    end_day: str | None = None,
    require_targets: bool = True,
) -> np.ndarray:
    """Return row indices with complete W-day history and causal target completion."""
    n = len(panel["days"])
    ok = (
        (np.arange(n) >= max(window - 1, 63))
        & np.isfinite(panel["summary"]).all(axis=1)
        & np.isfinite(panel["har"]).all(axis=1)
        & np.isfinite(panel["anchor_span"]).all(axis=1)
        & np.isfinite(panel["anchor_rvar"]).all(axis=1)
    )
    if start_day is not None:
        ok &= panel["days"] >= start_day
    if end_day is not None:
        ok &= panel["days"] <= end_day
    if require_targets:
        ok &= (
            np.isfinite(panel["y_bin"]).all(axis=(1, 2))
            & np.isfinite(panel["y_span"]).all(axis=1)
            & np.isfinite(panel["y_rvar"]).all(axis=1)
            & (panel["y_dir3"] >= 0).all(axis=1)
            & np.isfinite(panel["y_sub_span"]).all(axis=1)
            & np.isfinite(panel["y_sub_rvar"]).all(axis=1)
        )
        if cutoff_day is not None:
            # Strict boundary embargo: all 30-day outcomes complete before cutoff_day
            ok &= panel["known_day"][:, -1] < cutoff_day
    return np.flatnonzero(ok)


def make_embargo_splits(
    rows: np.ndarray, e_members: int, embargo: int
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Split sorted pre-cutoff rows into E contiguous validation blocks with +/- embargo gap."""
    m = len(rows)
    block_len = max(45, min(int(0.15 * m), m // (e_members + 1)))
    splits: list[tuple[np.ndarray, np.ndarray]] = []
    # Place validation blocks across the second half of history where regimes are diverse
    span_start = max(60, m - e_members * block_len - 10)
    step = max(15, (m - span_start - block_len) // max(1, e_members - 1)) if e_members > 1 else 0
    for e_i in range(e_members):
        v_a = min(m - block_len, span_start + e_i * step)
        v_b = v_a + block_len
        val_rows = rows[v_a:v_b]
        lo_val, hi_val = int(val_rows[0]), int(val_rows[-1])
        tr_mask = (rows < lo_val - embargo) | (rows > hi_val + embargo)
        tr_rows = rows[tr_mask]
        if len(tr_rows) < 60:
            tr_rows = rows[: max(60, v_a - embargo)]
        splits.append((tr_rows, val_rows))
    return splits


class MultiPanelTensorStore:
    """Fast contiguous tensor store supporting one or many asset panels without cross-asset window bleed."""

    def __init__(self, panels: list[dict[str, Any]]) -> None:
        self.panels = panels
        lengths = [len(p["days"]) for p in panels]
        offsets = np.cumsum([0, *lengths[:-1]])
        self.offsets = offsets
        self.seq = torch.from_numpy(np.concatenate([p["seq"] for p in panels], axis=0).astype(np.float32))
        self.summary = torch.from_numpy(np.concatenate([p["summary"] for p in panels], axis=0).astype(np.float32))
        self.anchor_span = torch.from_numpy(np.concatenate([p["anchor_span"] for p in panels], axis=0).astype(np.float32))
        self.anchor_rvar = torch.from_numpy(np.concatenate([p["anchor_rvar"] for p in panels], axis=0).astype(np.float32))
        self.y_bin = torch.from_numpy(np.nan_to_num(np.concatenate([p["y_bin"] for p in panels], axis=0), nan=0.0).astype(np.float32))
        self.y_span = torch.from_numpy(np.nan_to_num(np.concatenate([p["y_span"] for p in panels], axis=0), nan=1e-2).astype(np.float32))
        self.y_rvar = torch.from_numpy(np.nan_to_num(np.concatenate([p["y_rvar"] for p in panels], axis=0), nan=1e-4).astype(np.float32))
        self.y_dir3 = torch.from_numpy(np.maximum(np.concatenate([p["y_dir3"] for p in panels], axis=0), 0).astype(np.int64))
        self.y_sub_span = torch.from_numpy(np.nan_to_num(np.concatenate([p["y_sub_span"] for p in panels], axis=0), nan=1e-2).astype(np.float32))
        self.y_sub_rvar = torch.from_numpy(np.nan_to_num(np.concatenate([p["y_sub_rvar"] for p in panels], axis=0), nan=1e-4).astype(np.float32))
        self.y_sub_up = torch.from_numpy(np.nan_to_num(np.concatenate([p["y_sub_up"] for p in panels], axis=0), nan=0.0).astype(np.float32))
        self.y_sub_dn = torch.from_numpy(np.nan_to_num(np.concatenate([p["y_sub_dn"] for p in panels], axis=0), nan=0.0).astype(np.float32))

    def batch(self, idx_eb: np.ndarray, window: int) -> dict[str, torch.Tensor]:
        idx_t = torch.from_numpy(idx_eb.astype(np.int64))
        lags = torch.arange(window - 1, -1, -1, dtype=torch.int64)
        win_idx = idx_t.unsqueeze(-1) - lags
        return {
            "seq": self.seq[win_idx],
            "summary": self.summary[idx_t],
            "anchor_span": self.anchor_span[idx_t],
            "anchor_rvar": self.anchor_rvar[idx_t],
            "y_bin": self.y_bin[idx_t],
            "y_span": self.y_span[idx_t],
            "y_rvar": self.y_rvar[idx_t],
            "y_dir3": self.y_dir3[idx_t],
            "y_sub_span": self.y_sub_span[idx_t],
            "y_sub_rvar": self.y_sub_rvar[idx_t],
            "y_sub_up": self.y_sub_up[idx_t],
            "y_sub_dn": self.y_sub_dn[idx_t],
        }


def compute_base_stats(store: MultiPanelTensorStore, rows: np.ndarray) -> dict[str, np.ndarray]:
    """Compute strictly pre-cutoff channel normalizers and empirical base-rate logits."""
    seq_np = store.seq.numpy()[rows]
    sum_np = store.summary.numpy()[rows]
    yb = store.y_bin.numpy()[rows]
    yd = store.y_dir3.numpy()[rows]
    ysu = store.y_sub_up.numpy()[rows]
    ysd = store.y_sub_dn.numpy()[rows]

    base_bin = logit_np(np.clip(yb.mean(axis=0), 1e-3, 1.0 - 1e-3))
    dir_probs = np.zeros((3, 3), dtype=np.float64)
    for hi in range(3):
        counts = np.bincount(yd[:, hi], minlength=3).astype(np.float64)
        probs = np.clip(counts / max(1.0, counts.sum()), 1e-3, 1.0 - 1e-3)
        probs /= probs.sum()
        dir_probs[hi] = np.log(probs)

    return {
        "seq_mean": np.nanmean(seq_np, axis=0),
        "seq_std": np.nanstd(seq_np, axis=0) + 1e-5,
        "sum_mean": np.nanmean(sum_np, axis=0),
        "sum_std": np.nanstd(sum_np, axis=0) + 1e-5,
        "base_bin": base_bin.astype(np.float32),
        "base_dir3": dir_probs.astype(np.float32),
        "base_sub_up": np.asarray(logit_np(np.clip(ysu.mean(axis=0), 1e-3, 1.0 - 1e-3)), dtype=np.float32),
        "base_sub_dn": np.asarray(logit_np(np.clip(ysd.mean(axis=0), 1e-3, 1.0 - 1e-3)), dtype=np.float32),
    }


def fit_neural_model(
    arch: str,
    window: int,
    store: MultiPanelTensorStore,
    train_rows: np.ndarray,
    cfg: dict[str, Any],
    seed: int,
    splits: list[tuple[np.ndarray, np.ndarray]] | None = None,
) -> tuple[TDNNForecaster, dict[str, Any]]:
    """Train E ensemble members in parallel with member-specific embargoed early stopping."""
    torch.manual_seed(int(seed))
    rng = np.random.default_rng(int(seed))
    rewire_gen = torch.Generator().manual_seed(int(seed) + 77)
    e_m = int(cfg["ensemble_members"])

    if splits is None:
        splits = make_embargo_splits(train_rows, e_m, int(cfg["embargo_days"]))
    base_stats = compute_base_stats(store, train_rows)

    model = TDNNForecaster(
        arch=arch,
        window=window,
        in_channels=store.seq.shape[1],
        summary_dim=store.summary.shape[1],
        cfg=cfg,
        base_stats=base_stats,
        seed=seed,
    )

    # Pre-initialize linear skip for log_span and log_rvar via Ridge OLS on pre-cutoff rows
    with torch.no_grad():
        s_tr = ((store.summary.numpy()[train_rows] - base_stats["sum_mean"]) / base_stats["sum_std"]).clip(-6.0, 6.0)
        x_mat = np.column_stack([np.ones(len(train_rows)), s_tr])
        pen = 0.25 * len(train_rows) * np.eye(x_mat.shape[1])
        pen[0, 0] = 0.0
        lhs = x_mat.T @ x_mat + pen
        for hi in range(3):
            y_sp = np.log(store.y_span.numpy()[train_rows, hi]) - store.anchor_span.numpy()[train_rows, hi]
            b_sp = np.linalg.solve(lhs, x_mat.T @ y_sp)
            err_sp = float(np.var(y_sp - x_mat @ b_sp))
            model.linear_skip.w[:, :, 18 + hi] = torch.tensor(b_sp[1:], dtype=torch.float32).unsqueeze(0)
            model.linear_skip.b[:, 0, 18 + hi] = float(b_sp[0] + 0.5 * err_sp)

            y_rv = np.log(store.y_rvar.numpy()[train_rows, hi]) - store.anchor_rvar.numpy()[train_rows, hi]
            b_rv = np.linalg.solve(lhs, x_mat.T @ y_rv)
            err_rv = float(np.var(y_rv - x_mat @ b_rv))
            model.linear_skip.w[:, :, 21 + hi] = torch.tensor(b_rv[1:], dtype=torch.float32).unsqueeze(0)
            model.linear_skip.b[:, 0, 21 + hi] = float(b_rv[0] + 0.5 * err_rv)

    opt = torch.optim.AdamW(model.parameters(), lr=float(cfg["lr"]), weight_decay=float(cfg["weight_decay"]))
    steps = int(cfg["train_steps"])
    bsz = int(cfg["batch_size"])
    eval_every = int(cfg["eval_every"])

    # Member-specific early-stopping tracker (starts at step 0 calibrated baseline!)
    val_min_len = min(len(v) for _, v in splits)
    val_idx = np.stack([v[:val_min_len] for _, v in splits], axis=0)
    val_batch = store.batch(val_idx, window)

    model.eval()
    with torch.no_grad():
        best_val = compute_multitask_loss(
            model(val_batch["seq"], val_batch["summary"], val_batch["anchor_span"], val_batch["anchor_rvar"]),
            val_batch,
        ).numpy()
    best_step = np.zeros(e_m, dtype=int)
    best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}

    def _update_best(step_num: int) -> None:
        model.eval()
        with torch.no_grad():
            cur = compute_multitask_loss(
                model(val_batch["seq"], val_batch["summary"], val_batch["anchor_span"], val_batch["anchor_rvar"]),
                val_batch,
            ).numpy()
            cur_sd = model.state_dict()
            for e_i in range(e_m):
                if np.isfinite(cur[e_i]) and cur[e_i] < best_val[e_i] - 1e-5:
                    best_val[e_i] = float(cur[e_i])
                    best_step[e_i] = step_num
                    for name, tensor in cur_sd.items():
                        if tensor.ndim >= 1 and tensor.shape[0] == e_m:
                            best_state[name][e_i].copy_(tensor[e_i])

    lr0, lr1 = float(cfg["lr"]), float(cfg["lr_final"])
    rewire_every = int(cfg["rewire_every"])
    rewire_stop = int(float(cfg["rewire_stop_frac"]) * steps)
    p_max, p_min = float(cfg["rewire_prune_max"]), float(cfg["rewire_prune_min"])

    for st in range(1, steps + 1):
        prog = st / max(1, steps)
        cur_lr = lr1 + 0.5 * (lr0 - lr1) * (1.0 + math.cos(math.pi * prog))
        opt.param_groups[0]["lr"] = cur_lr

        idx_eb = np.stack([tr[rng.integers(0, len(tr), size=bsz)] for tr, _ in splits], axis=0)
        b_tr = store.batch(idx_eb, window)

        if arch == "PLASTIC_REWIRING_TDNN" and st % rewire_every == 0 and st <= rewire_stop:
            frac = p_min + 0.5 * (p_max - p_min) * (1.0 + math.cos(math.pi * (st / max(1, rewire_stop))))
            model.rewire_step(b_tr, frac, rewire_gen)
            opt.zero_grad()

        model.train()
        out = model(b_tr["seq"], b_tr["summary"], b_tr["anchor_span"], b_tr["anchor_rvar"])
        loss = compute_multitask_loss(out, b_tr).sum()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 3.0)
        opt.step()

        if st % eval_every == 0 or st == steps:
            _update_best(st)

    model.load_state_dict(best_state)
    model.eval()
    info = {
        "arch": arch,
        "window": window,
        "train_rows": int(len(train_rows)),
        "parameters_per_member": int(sum(p.numel() for p in model.parameters()) // e_m),
        "best_steps": best_step.tolist(),
        "best_val_loss": float(np.mean(best_val)),
        "zero_step_share": float(np.mean(best_step == 0)),
    }
    if arch == "PLASTIC_REWIRING_TDNN":
        init_m = model.initial_tap_mask.numpy()
        fin_m = model.tap_mask.numpy()
        info["rewired_connections_per_member"] = round(model.rewired_count / e_m, 1)
        info["replaced_units_per_member"] = round(model.replaced_units / e_m, 2)
        info["kept_initial_tap_fraction"] = float(np.mean((init_m * fin_m).sum(axis=(1, 2)) / np.maximum(init_m.sum(axis=(1, 2)), 1.0)))
    return model, info


@torch.no_grad()
def predict_neural_model(
    model: TDNNForecaster,
    store: MultiPanelTensorStore,
    rows: np.ndarray,
    chunk: int = 512,
) -> dict[str, np.ndarray]:
    """Predict ensemble-averaged probabilities and positive scales on global store rows."""
    model.eval()
    n = len(rows)
    p_bin = np.zeros((n, 3, 3), dtype=np.float64)
    p_dir3 = np.zeros((n, 3, 3), dtype=np.float64)
    pred_span = np.zeros((n, 3), dtype=np.float64)
    pred_log_span = np.zeros((n, 3), dtype=np.float64)
    pred_rvar = np.zeros((n, 3), dtype=np.float64)
    pred_log_rvar = np.zeros((n, 3), dtype=np.float64)
    sub_span = np.zeros((n, 3), dtype=np.float64)
    sub_rvar = np.zeros((n, 3), dtype=np.float64)
    sub_up = np.zeros((n, 3), dtype=np.float64)
    sub_dn = np.zeros((n, 3), dtype=np.float64)

    for a in range(0, n, chunk):
        sl = rows[a : a + chunk]
        idx_eb = np.broadcast_to(sl[None, :], (model.e_members, len(sl)))
        b = store.batch(idx_eb, model.window)
        out = model(b["seq"], b["summary"], b["anchor_span"], b["anchor_rvar"])

        pb = torch.sigmoid(out["bin_logits"]).mean(dim=0).numpy()
        pd3 = torch.softmax(out["dir3_logits"], dim=-1).mean(dim=0).numpy()
        ls = out["log_span"].numpy()
        lv = out["log_rvar"].numpy()

        p_bin[a : a + len(sl)] = pb
        p_dir3[a : a + len(sl)] = pd3
        pred_span[a : a + len(sl)] = np.exp(ls).mean(axis=0)
        pred_log_span[a : a + len(sl)] = ls.mean(axis=0)
        pred_rvar[a : a + len(sl)] = np.exp(lv).mean(axis=0)
        pred_log_rvar[a : a + len(sl)] = lv.mean(axis=0)

        if "sub_log_span" in out:
            sub_span[a : a + len(sl)] = np.exp(out["sub_log_span"].numpy()).mean(axis=0)
            sub_rvar[a : a + len(sl)] = np.exp(out["sub_log_rvar"].numpy()).mean(axis=0)
            sub_up[a : a + len(sl)] = torch.sigmoid(out["sub_up_logit"]).mean(dim=0).numpy()
            sub_dn[a : a + len(sl)] = torch.sigmoid(out["sub_dn_logit"]).mean(dim=0).numpy()

    res = {
        "p_bin": np.clip(p_bin, 1e-5, 1.0 - 1e-5),
        "p_dir3": np.clip(p_dir3, 1e-5, 1.0 - 1e-5),
        "span": np.maximum(pred_span, 1e-5),
        "log_span": pred_log_span,
        "rvar": np.maximum(pred_rvar, 1e-8),
        "log_rvar": pred_log_rvar,
    }
    res["p_dir3"] /= res["p_dir3"].sum(axis=-1, keepdims=True)
    if model.arch == "SEQ2SEQ_WINDOW_TDNN":
        res["sub_span"] = sub_span
        res["sub_rvar"] = sub_rvar
        res["sub_up"] = sub_up
        res["sub_dn"] = sub_dn
    return res


# ---------------------------------------------------------------------------
# Baselines: HAR_LINEAR, TRAILING_BASERATE, EMPIRICAL_PERSISTENCE
# ---------------------------------------------------------------------------


def _fit_logistic_l2(x: np.ndarray, y: np.ndarray, pen: float = 0.03) -> np.ndarray:
    if y.mean() <= 1e-4 or y.mean() >= 1.0 - 1e-4:
        return np.r_[np.zeros(x.shape[1]), float(logit_np(np.clip(y.mean(), 1e-4, 1.0 - 1e-4)))]
    a = np.column_stack([x, np.ones(len(x))])
    reg = np.r_[np.full(x.shape[1], pen), 0.0]

    def obj(w: np.ndarray) -> tuple[float, np.ndarray]:
        z = np.clip(a @ w, -30.0, 30.0)
        q = expit_np(z)
        val = float(np.mean(np.logaddexp(0.0, z) - y * z) + 0.5 * np.sum(reg * w * w))
        grad = (a.T @ (q - y)) / len(y) + reg * w
        return val, grad

    w0 = np.r_[np.zeros(x.shape[1]), float(logit_np(y.mean()))]
    return optimize.minimize(obj, w0, jac=True, method="L-BFGS-B").x


def _fit_multinomial_l2(x: np.ndarray, y: np.ndarray, n_cls: int = 3, pen: float = 0.03) -> np.ndarray:
    a = np.column_stack([x, np.ones(len(x))])
    d = a.shape[1]
    reg = np.r_[np.full(x.shape[1], pen), 0.0][:, None]
    y_oh = np.eye(n_cls)[y]

    counts = np.bincount(y, minlength=n_cls).astype(float)
    p0 = np.clip(counts / max(1.0, counts.sum()), 1e-4, 1.0)
    w0 = np.zeros((d, n_cls))
    w0[-1] = np.log(p0)

    def obj(w_flat: np.ndarray) -> tuple[float, np.ndarray]:
        w = w_flat.reshape(d, n_cls)
        z = np.clip(a @ w, -30.0, 30.0)
        probs = softmax_np(z)
        lse = np.log(np.sum(np.exp(z - z.max(axis=1, keepdims=True)), axis=1)) + z.max(axis=1)
        nll = float(np.mean(lse - np.sum(y_oh * z, axis=1)) + 0.5 * np.sum(reg * w * w))
        grad = (a.T @ (probs - y_oh)) / len(y) + reg * w
        return nll, grad.ravel()

    res = optimize.minimize(obj, w0.ravel(), jac=True, method="L-BFGS-B")
    return res.x.reshape(d, n_cls)


def fit_har_linear(
    panels: list[dict[str, Any]],
    train_pairs: list[tuple[int, np.ndarray]],
    cfg: dict[str, Any],
) -> dict[str, Any]:
    """Fit published linear/HAR-style multi-horizon swing model across Q1, Q2, and Q3."""
    x_raw = np.concatenate([panels[p_i]["har"][idx] for p_i, idx in train_pairs], axis=0)
    y_bin = np.concatenate([panels[p_i]["y_bin"][idx] for p_i, idx in train_pairs], axis=0)
    y_span = np.concatenate([panels[p_i]["y_span"][idx] for p_i, idx in train_pairs], axis=0)
    y_rvar = np.concatenate([panels[p_i]["y_rvar"][idx] for p_i, idx in train_pairs], axis=0)
    y_dir3 = np.concatenate([panels[p_i]["y_dir3"][idx] for p_i, idx in train_pairs], axis=0)
    anc_sp = np.concatenate([panels[p_i]["anchor_span"][idx] for p_i, idx in train_pairs], axis=0)
    anc_rv = np.concatenate([panels[p_i]["anchor_rvar"][idx] for p_i, idx in train_pairs], axis=0)

    mu = x_raw.mean(axis=0)
    sd = x_raw.std(axis=0) + 1e-6
    xz = np.clip((x_raw - mu) / sd, -6.0, 6.0)
    # Unsigned HAR subset (cols 0..4 + 8..9) for unsigned Q1/Q2; full HAR+signed returns for Q3
    uns_cols = [0, 1, 2, 3, 4, 8, 9]
    xu = xz[:, uns_cols]

    ridge_p = float(cfg["har_ridge_penalty"])
    log_p = float(cfg["har_logistic_penalty"])
    a_u = np.column_stack([np.ones(len(xu)), xu])
    pen_mat = ridge_p * len(xu) * np.eye(a_u.shape[1])
    pen_mat[0, 0] = 0.0
    lhs = a_u.T @ a_u + pen_mat

    w_bin = np.zeros((3, 3, len(uns_cols) + 1))
    w_dir3 = np.zeros((3, xz.shape[1] + 1, 3))
    w_span = np.zeros((3, len(uns_cols) + 1))
    v_span = np.zeros(3)
    w_rvar = np.zeros((3, len(uns_cols) + 1))
    v_rvar = np.zeros(3)

    for hi in range(3):
        for th in range(3):
            w_bin[hi, th] = _fit_logistic_l2(xu, y_bin[:, hi, th], pen=log_p)
        w_dir3[hi] = _fit_multinomial_l2(xz, y_dir3[:, hi], n_cls=3, pen=log_p)

        ys = np.log(y_span[:, hi]) - anc_sp[:, hi]
        bs = np.linalg.solve(lhs, a_u.T @ ys)
        w_span[hi] = bs
        v_span[hi] = float(np.var(ys - a_u @ bs))

        yr = np.log(y_rvar[:, hi]) - anc_rv[:, hi]
        br = np.linalg.solve(lhs, a_u.T @ yr)
        w_rvar[hi] = br
        v_rvar[hi] = float(np.var(yr - a_u @ br))

    return {
        "mu": mu,
        "sd": sd,
        "uns_cols": uns_cols,
        "w_bin": w_bin,
        "w_dir3": w_dir3,
        "w_span": w_span,
        "v_span": v_span,
        "w_rvar": w_rvar,
        "v_rvar": v_rvar,
    }


def predict_har_linear(fit: dict[str, Any], panel: dict[str, Any], rows: np.ndarray) -> dict[str, np.ndarray]:
    xz = np.clip((panel["har"][rows] - fit["mu"]) / fit["sd"], -6.0, 6.0)
    xu = xz[:, fit["uns_cols"]]
    n = len(rows)
    au_1 = np.column_stack([xu, np.ones(n)])
    az_1 = np.column_stack([xz, np.ones(n)])
    au_ols = np.column_stack([np.ones(n), xu])

    p_bin = np.zeros((n, 3, 3), dtype=np.float64)
    p_dir3 = np.zeros((n, 3, 3), dtype=np.float64)
    log_span = np.zeros((n, 3), dtype=np.float64)
    span = np.zeros((n, 3), dtype=np.float64)
    log_rvar = np.zeros((n, 3), dtype=np.float64)
    rvar = np.zeros((n, 3), dtype=np.float64)

    for hi in range(3):
        for th in range(3):
            p_bin[:, hi, th] = expit_np(au_1 @ fit["w_bin"][hi, th])
        p_dir3[:, hi] = softmax_np(az_1 @ fit["w_dir3"][hi])
        ls = panel["anchor_span"][rows, hi] + np.clip(au_ols @ fit["w_span"][hi], -3.5, 3.5)
        log_span[:, hi] = ls
        span[:, hi] = np.exp(ls + 0.5 * fit["v_span"][hi])
        lv = panel["anchor_rvar"][rows, hi] + np.clip(au_ols @ fit["w_rvar"][hi], -4.5, 4.5)
        log_rvar[:, hi] = lv
        rvar[:, hi] = np.exp(lv + 0.5 * fit["v_rvar"][hi])

    return {
        "p_bin": np.clip(p_bin, 1e-5, 1.0 - 1e-5),
        "p_dir3": np.clip(p_dir3, 1e-5, 1.0 - 1e-5),
        "span": np.maximum(span, 1e-5),
        "log_span": log_span,
        "rvar": np.maximum(rvar, 1e-8),
        "log_rvar": log_rvar,
    }


def predict_simple_rules(
    panel: dict[str, Any],
    eval_rows: np.ndarray,
    prior_pool: dict[str, np.ndarray] | None = None,
    pers_window: int = 63,
) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Compute strictly causal TRAILING_BASERATE and EMPIRICAL_PERSISTENCE forecasts."""
    n_eval = len(eval_rows)
    tb_bin = np.zeros((n_eval, 3, 3), dtype=np.float64)
    tb_dir3 = np.zeros((n_eval, 3, 3), dtype=np.float64)
    tb_span = np.zeros((n_eval, 3), dtype=np.float64)
    tb_lspan = np.zeros((n_eval, 3), dtype=np.float64)
    tb_rvar = np.zeros((n_eval, 3), dtype=np.float64)
    tb_lrvar = np.zeros((n_eval, 3), dtype=np.float64)

    ep_bin = np.zeros((n_eval, 3, 3), dtype=np.float64)
    ep_dir3 = np.zeros((n_eval, 3, 3), dtype=np.float64)
    ep_span = np.zeros((n_eval, 3), dtype=np.float64)
    ep_lspan = np.zeros((n_eval, 3), dtype=np.float64)
    ep_rvar = np.zeros((n_eval, 3), dtype=np.float64)
    ep_lrvar = np.zeros((n_eval, 3), dtype=np.float64)

    days = panel["days"]
    kdays = panel["known_day"]
    y_bin = panel["y_bin"]
    y_dir3 = panel["y_dir3"]
    y_span = panel["y_span"]
    y_rvar = panel["y_rvar"]
    anc_sp = panel["anchor_span"]
    anc_rv = panel["anchor_rvar"]

    # Pre-calibrate anchor ratio on prior completed rows if available
    for idx_i, r in enumerate(eval_rows):
        d_now = days[r]
        for hi in range(3):
            done = np.flatnonzero((kdays[:r, hi] <= d_now) & np.isfinite(y_span[:r, hi]) & (y_dir3[:r, hi] >= 0))
            if len(done) >= 30:
                tb_bin[idx_i, hi] = np.clip(y_bin[done, hi].mean(axis=0), 1e-4, 1.0 - 1e-4)
                cnt = np.bincount(y_dir3[done, hi], minlength=3).astype(float)
                p3 = np.clip(cnt / cnt.sum(), 1e-4, 1.0 - 1e-4)
                tb_dir3[idx_i, hi] = p3 / p3.sum()

                # Trailing 30-day scale calibrated by historical completed ratio
                ratio_sp = float(np.mean(y_span[done, hi] / np.exp(anc_sp[done, hi])))
                l_diff_sp = float(np.mean(np.log(y_span[done, hi]) - anc_sp[done, hi]))
                tb_span[idx_i, hi] = np.exp(anc_sp[r, hi]) * max(ratio_sp, 0.1)
                tb_lspan[idx_i, hi] = anc_sp[r, hi] + l_diff_sp

                ratio_rv = float(np.mean(y_rvar[done, hi] / np.exp(anc_rv[done, hi])))
                l_diff_rv = float(np.mean(np.log(y_rvar[done, hi]) - anc_rv[done, hi]))
                tb_rvar[idx_i, hi] = np.exp(anc_rv[r, hi]) * max(ratio_rv, 0.1)
                tb_lrvar[idx_i, hi] = anc_rv[r, hi] + l_diff_rv

                recent = done[-pers_window:]
                # Shrink 63-day empirical frequency lightly (Laplace +2/+4) so log loss never blows up on 0s
                ep_bin[idx_i, hi] = np.clip((y_bin[recent, hi].sum(axis=0) + 1.0) / (len(recent) + 2.0), 1e-4, 1.0 - 1e-4)
                rcnt = np.bincount(y_dir3[recent, hi], minlength=3).astype(float) + 1.0
                ep_dir3[idx_i, hi] = rcnt / rcnt.sum()
                last_k = done[-1]
                ep_span[idx_i, hi] = float(y_span[last_k, hi])
                ep_lspan[idx_i, hi] = float(np.log(y_span[last_k, hi]))
                ep_rvar[idx_i, hi] = float(y_rvar[last_k, hi])
                ep_lrvar[idx_i, hi] = float(np.log(y_rvar[last_k, hi]))
            elif prior_pool is not None:
                tb_bin[idx_i, hi] = prior_pool["bin"][hi]
                tb_dir3[idx_i, hi] = prior_pool["dir3"][hi]
                tb_span[idx_i, hi] = np.exp(anc_sp[r, hi]) * prior_pool["span_mult"][hi]
                tb_lspan[idx_i, hi] = anc_sp[r, hi] + np.log(prior_pool["span_mult"][hi])
                tb_rvar[idx_i, hi] = np.exp(anc_rv[r, hi]) * prior_pool["rvar_mult"][hi]
                tb_lrvar[idx_i, hi] = anc_rv[r, hi] + np.log(prior_pool["rvar_mult"][hi])
                ep_bin[idx_i, hi] = tb_bin[idx_i, hi]
                ep_dir3[idx_i, hi] = tb_dir3[idx_i, hi]
                ep_span[idx_i, hi] = tb_span[idx_i, hi]
                ep_lspan[idx_i, hi] = tb_lspan[idx_i, hi]
                ep_rvar[idx_i, hi] = tb_rvar[idx_i, hi]
                ep_lrvar[idx_i, hi] = tb_lrvar[idx_i, hi]
            else:
                tb_bin[idx_i, hi] = 0.25
                tb_dir3[idx_i, hi] = np.array([0.70, 0.15, 0.15])
                tb_span[idx_i, hi] = np.exp(anc_sp[r, hi])
                tb_lspan[idx_i, hi] = anc_sp[r, hi]
                tb_rvar[idx_i, hi] = np.exp(anc_rv[r, hi])
                tb_lrvar[idx_i, hi] = anc_rv[r, hi]
                ep_bin[idx_i, hi] = tb_bin[idx_i, hi]
                ep_dir3[idx_i, hi] = tb_dir3[idx_i, hi]
                ep_span[idx_i, hi] = tb_span[idx_i, hi]
                ep_lspan[idx_i, hi] = tb_lspan[idx_i, hi]
                ep_rvar[idx_i, hi] = tb_rvar[idx_i, hi]
                ep_lrvar[idx_i, hi] = tb_lrvar[idx_i, hi]

    tb = {
        "p_bin": tb_bin,
        "p_dir3": tb_dir3,
        "span": np.maximum(tb_span, 1e-5),
        "log_span": tb_lspan,
        "rvar": np.maximum(tb_rvar, 1e-8),
        "log_rvar": tb_lrvar,
    }
    ep = {
        "p_bin": ep_bin,
        "p_dir3": ep_dir3,
        "span": np.maximum(ep_span, 1e-5),
        "log_span": ep_lspan,
        "rvar": np.maximum(ep_rvar, 1e-8),
        "log_rvar": ep_lrvar,
    }
    return tb, ep


# ---------------------------------------------------------------------------
# Statistical evaluation, block bootstrap, Newey-West, MCS, Holm-Bonferroni
# ---------------------------------------------------------------------------


def roc_auc(scores: np.ndarray, labels: np.ndarray) -> float:
    y = np.asarray(labels, dtype=np.float64)
    pos_tot = float(y.sum())
    neg_tot = float(len(y) - pos_tot)
    if pos_tot <= 0.0 or neg_tot <= 0.0:
        return 0.5
    _, inv = np.unique(np.asarray(scores, dtype=np.float64), return_inverse=True)
    pos = np.bincount(inv, weights=y)
    neg = np.bincount(inv, weights=1.0 - y)
    cum_neg = np.cumsum(neg) - 0.5 * neg
    return float(np.sum(pos * cum_neg) / (pos_tot * neg_tot))


def qlike_np(y: np.ndarray, f: np.ndarray) -> np.ndarray:
    r = np.maximum(y, 1e-10) / np.maximum(f, 1e-10)
    return r - np.log(r) - 1.0


def binary_nll(p: np.ndarray, y: np.ndarray) -> np.ndarray:
    q = np.clip(p, 1e-5, 1.0 - 1e-5)
    return -(y * np.log(q) + (1.0 - y) * np.log(1.0 - q))


def multiclass_nll(p: np.ndarray, y: np.ndarray) -> np.ndarray:
    q = np.clip(p, 1e-5, 1.0 - 1e-5)
    q = q / q.sum(axis=-1, keepdims=True)
    return -np.log(q[np.arange(len(y)), y])


def newey_west_p(diff: np.ndarray, horizon: int) -> tuple[float, float]:
    """One-sided Newey-West p-value testing E[diff] > 0 (positive gain over opponent)."""
    d = np.asarray(diff, dtype=np.float64)
    n = len(d)
    if n < 10:
        return 0.5, 0.0
    u = d - d.mean()
    lags = min(n - 2, max(2 * (horizon - 1), 7))
    var = float(u @ u) + 2.0 * sum(
        (1.0 - k / (lags + 1.0)) * float(u[k:] @ u[:-k]) for k in range(1, lags + 1)
    )
    se = math.sqrt(max(var, 1e-30)) / n
    hln = math.sqrt(max(0.1, (n + 1.0 - 2.0 * horizon + horizon * (horizon - 1.0) / n) / n))
    t_stat = (float(d.mean()) / se) * hln
    return float(stats.t.sf(t_stat, df=n - 1)), float(se)


def moving_block_indices(n: int, block: int = 28, draws: int = 2000, seed: int = 20261226) -> np.ndarray:
    rng = np.random.default_rng(seed)
    eff_b = min(block, max(2, n // 2))
    n_blocks = -(-n // eff_b)
    starts = rng.integers(0, max(1, n - eff_b + 1), size=(draws, n_blocks))
    return (starts[:, :, None] + np.arange(eff_b)).reshape(draws, -1)[:, :n].astype(np.int32)


def paired_gain_p(diff: np.ndarray, horizon: int, block: int = 28, draws: int = 2000, seed: int = 20261226) -> dict[str, float]:
    """Conservative one-sided p-value: max(Newey-West, moving-block bootstrap) for E[diff] > 0."""
    d = np.asarray(diff, dtype=np.float64)
    nw_p, se = newey_west_p(d, horizon)
    idx = moving_block_indices(len(d), block=block, draws=draws, seed=seed)
    boot_means = d[idx].mean(axis=1)
    centered = boot_means - float(d.mean())
    boot_p = float((1 + np.sum(centered >= float(d.mean()))) / (draws + 1))
    lo, hi = np.quantile(boot_means, [0.025, 0.975])
    return {
        "mean_gain": float(d.mean()),
        "se_nw": se,
        "p_nw": nw_p,
        "p_boot": boot_p,
        "p_one_sided": float(max(nw_p, boot_p)),
        "ci95_low": float(lo),
        "ci95_high": float(hi),
    }


def holm_bonferroni(p_values: list[float] | np.ndarray) -> list[float]:
    """Step-down Holm-Bonferroni familywise error adjustment."""
    p = np.asarray(p_values, dtype=np.float64)
    m = len(p)
    out = np.empty(m, dtype=np.float64)
    running = 0.0
    for rank, idx in enumerate(np.argsort(p)):
        running = max(running, (m - rank) * float(p[idx]))
        out[idx] = min(1.0, running)
    return out.tolist()


def model_confidence_set(loss_matrix: np.ndarray, names: list[str], block: int = 28, draws: int = 2000, seed: int = 20261226) -> dict[str, float]:
    """Hansen, Lunde & Nason (2011) T_max moving-block bootstrap MCS p-values."""
    n, m = loss_matrix.shape
    idx = moving_block_indices(n, block=block, draws=draws, seed=seed)
    boot = np.column_stack([loss_matrix[idx, j].mean(axis=1) for j in range(m)])
    means = loss_matrix.mean(axis=0)
    alive = list(range(m))
    p_of: dict[str, float] = {}
    running = 0.0
    while len(alive) > 1:
        d = means[alive] - means[alive].mean()
        bd = boot[:, alive] - boot[:, alive].mean(axis=1, keepdims=True) - d
        sd = np.sqrt((bd * bd).mean(axis=0)) + 1e-30
        t_obs = d / sd
        p_step = float(np.mean(np.max(bd / sd, axis=1) >= np.max(t_obs)))
        running = max(running, p_step)
        worst = alive[int(np.argmax(t_obs))]
        p_of[names[worst]] = running
        alive.remove(worst)
    p_of[names[alive[0]]] = 1.0
    return p_of


def quarter_block_auc_compare(
    scores_dict: dict[str, np.ndarray],
    labels: np.ndarray,
    quarters: np.ndarray,
    ref_name: str = "HAR_LINEAR",
    draws: int = 1500,
    seed: int = 20261226,
) -> dict[str, dict[str, float]]:
    """Fast binned quarter-block bootstrap ROC AUC comparison across large cross-asset panels."""
    y = np.asarray(labels, dtype=np.float64)
    names = list(scores_dict.keys())
    m = len(names)
    bins = 1000
    q_codes = np.column_stack(
        [
            pd.qcut(pd.Series(scores_dict[nm]), bins, labels=False, duplicates="drop").fillna(0).to_numpy(dtype=int)
            for nm in names
        ]
    )
    max_b = int(q_codes.max()) + 1
    uniq_q, q_inv = np.unique(quarters, return_inverse=True)
    k_blocks = len(uniq_q)
    pos_tab = np.zeros((m, k_blocks, max_b), dtype=np.float64)
    neg_tab = np.zeros((m, k_blocks, max_b), dtype=np.float64)
    for j in range(m):
        np.add.at(pos_tab[j], (q_inv, q_codes[:, j]), y)
        np.add.at(neg_tab[j], (q_inv, q_codes[:, j]), 1.0 - y)

    def _auc_weighted(w: np.ndarray) -> np.ndarray:
        a = np.einsum("k,mkb->mb", w, pos_tab)
        b = np.einsum("k,mkb->mb", w, neg_tab)
        denom = np.maximum(a.sum(axis=1) * b.sum(axis=1), 1e-12)
        return np.sum(a * (np.cumsum(b, axis=1) - 0.5 * b), axis=1) / denom

    exact = {nm: roc_auc(scores_dict[nm], y) for nm in names}
    rng = np.random.default_rng(seed)
    boot = np.array(
        [_auc_weighted(np.bincount(rng.integers(0, k_blocks, size=k_blocks), minlength=k_blocks).astype(float)) for _ in range(draws)]
    )
    ref_j = names.index(ref_name) if ref_name in names else 0
    out: dict[str, dict[str, float]] = {}
    for j, nm in enumerate(names):
        diff_boot = boot[:, j] - boot[:, ref_j]
        out[nm] = {
            "auc": float(exact[nm]),
            "ci95_low": float(np.quantile(boot[:, j], 0.025)),
            "ci95_high": float(np.quantile(boot[:, j], 0.975)),
            "gain_vs_har": float(exact[nm] - exact[names[ref_j]]),
            "p_vs_har_one_sided": float((1 + np.sum(diff_boot <= 0.0)) / (draws + 1)) if j != ref_j else 0.5,
            "p_vs_chance": float((1 + np.sum(boot[:, j] <= 0.5)) / (draws + 1)),
        }
    return out


# ---------------------------------------------------------------------------
# Full Q1, Q2, Q3 scoring of one prediction set on aligned target rows
# ---------------------------------------------------------------------------


def score_predictions(
    preds: dict[str, dict[str, np.ndarray]],
    panel: dict[str, Any],
    rows: np.ndarray,
    cfg: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate all models across Q1, Q2, and Q3 on exact aligned rows."""
    horizons = panel["horizons"]
    heff = panel["horizon_eff"]
    model_names = list(preds.keys())
    ln2 = math.log(2.0)

    # Mask per horizon for completed windows inside panel
    valid_h = [
        np.flatnonzero(
            np.isfinite(panel["y_span"][rows, hi])
            & np.isfinite(panel["y_rvar"][rows, hi])
            & (panel["y_dir3"][rows, hi] >= 0)
        )
        for hi in range(len(horizons))
    ]

    q1: dict[str, Any] = {}
    q2: dict[str, Any] = {}
    q3: dict[str, Any] = {}

    thresh_labels = ("1p5_sigma", "fixed_15pct", "fixed_20pct")
    for hi, h_val in enumerate(horizons):
        vh = valid_h[hi]
        r_h = rows[vh]
        h_key = f"H{h_val}"
        q1[h_key] = {}

        # Q1: Large swing occurrence across 3 thresholds
        for th_i, th_name in enumerate(thresh_labels):
            y_b = panel["y_bin"][r_h, hi, th_i].astype(np.float64)
            ref_tb_nll = binary_nll(preds["TRAILING_BASERATE"]["p_bin"][vh, hi, th_i], y_b)
            ref_tb_bs = (preds["TRAILING_BASERATE"]["p_bin"][vh, hi, th_i] - y_b) ** 2
            ref_har_nll = binary_nll(preds["HAR_LINEAR"]["p_bin"][vh, hi, th_i], y_b)

            th_res: dict[str, Any] = {"cases": int(len(r_h)), "event_rate": float(y_b.mean()), "models": {}}
            for m_name in model_names:
                pm = preds[m_name]["p_bin"][vh, hi, th_i]
                nll_m = binary_nll(pm, y_b)
                bs_m = (pm - y_b) ** 2
                bits_vs_tb = (ref_tb_nll - nll_m) / ln2
                bits_vs_har = (ref_har_nll - nll_m) / ln2
                p_har = (
                    paired_gain_p(
                        bits_vs_har,
                        horizon=int(h_val),
                        block=int(cfg["bootstrap_block"]),
                        draws=int(cfg["bootstrap_draws"]),
                        seed=int(cfg["seed"]) + hi * 10 + th_i,
                    )
                    if m_name != "HAR_LINEAR"
                    else {"p_one_sided": 0.5, "ci95_low": 0.0, "ci95_high": 0.0}
                )
                th_res["models"][m_name] = {
                    "auc": roc_auc(pm, y_b),
                    "brier": float(bs_m.mean()),
                    "bss_vs_baserate": float(1.0 - bs_m.mean() / max(float(ref_tb_bs.mean()), 1e-12)),
                    "bits_vs_baserate": float(bits_vs_tb.mean()),
                    "bits_vs_har": float(bits_vs_har.mean()),
                    "p_bits_vs_har": float(p_har["p_one_sided"]),
                    "bits_vs_har_ci95": [float(p_har["ci95_low"]), float(p_har["ci95_high"])],
                }
            q1[h_key][th_name] = th_res

        # Q2: Future segment excursion (peak-to-trough log span) and realized volatility
        y_sp = panel["y_span"][r_h, hi].astype(np.float64)
        y_rv = panel["y_rvar"][r_h, hi].astype(np.float64)
        y_rvol = np.sqrt(float(heff[hi]) * y_rv)

        q2[h_key] = {}
        for tgt_name, y_pos, y_vol_level, key_pos, key_log in (
            ("peak_to_trough_log_span", y_sp, y_sp, "span", "log_span"),
            ("realized_volatility", y_rv, y_rvol, "rvar", "log_rvar"),
        ):
            ql_har = qlike_np(y_pos, preds["HAR_LINEAR"][key_pos][vh, hi])
            ql_tb = qlike_np(y_pos, preds["TRAILING_BASERATE"][key_pos][vh, hi])
            lrmse_har = float(np.sqrt(np.mean((np.log(y_pos) - preds["HAR_LINEAR"][key_log][vh, hi]) ** 2)))
            lrmse_tb = float(np.sqrt(np.mean((np.log(y_pos) - preds["TRAILING_BASERATE"][key_log][vh, hi]) ** 2)))
            if tgt_name == "realized_volatility":
                v_har = np.sqrt(float(heff[hi]) * preds["HAR_LINEAR"][key_pos][vh, hi])
                v_tb = np.sqrt(float(heff[hi]) * preds["TRAILING_BASERATE"][key_pos][vh, hi])
            else:
                v_har = preds["HAR_LINEAR"][key_pos][vh, hi]
                v_tb = preds["TRAILING_BASERATE"][key_pos][vh, hi]
            rmse_har = float(np.sqrt(np.mean((y_vol_level - v_har) ** 2)))
            rmse_tb = float(np.sqrt(np.mean((y_vol_level - v_tb) ** 2)))

            ql_mat = np.column_stack([qlike_np(y_pos, preds[m][key_pos][vh, hi]) for m in model_names])
            mcs_p = model_confidence_set(
                ql_mat,
                model_names,
                block=int(cfg["bootstrap_block"]),
                draws=int(cfg["bootstrap_draws"]),
                seed=int(cfg["seed"]) + 100 + hi,
            )

            t_models: dict[str, Any] = {}
            for m_i, m_name in enumerate(model_names):
                ql_m = ql_mat[:, m_i]
                l_m = preds[m_name][key_log][vh, hi]
                v_m = (
                    np.sqrt(float(heff[hi]) * preds[m_name][key_pos][vh, hi])
                    if tgt_name == "realized_volatility"
                    else preds[m_name][key_pos][vh, hi]
                )
                lrmse_m = float(np.sqrt(np.mean((np.log(y_pos) - l_m) ** 2)))
                rmse_m = float(np.sqrt(np.mean((y_vol_level - v_m) ** 2)))
                p_ql = (
                    paired_gain_p(
                        ql_har - ql_m,
                        horizon=int(h_val),
                        block=int(cfg["bootstrap_block"]),
                        draws=int(cfg["bootstrap_draws"]),
                        seed=int(cfg["seed"]) + 200 + hi * 5,
                    )
                    if m_name != "HAR_LINEAR"
                    else {"p_one_sided": 0.5}
                )
                t_models[m_name] = {
                    "qlike": float(ql_m.mean()),
                    "qlike_red_vs_har_pct": float(100.0 * (1.0 - ql_m.mean() / max(float(ql_har.mean()), 1e-12))),
                    "qlike_red_vs_baserate_pct": float(100.0 * (1.0 - ql_m.mean() / max(float(ql_tb.mean()), 1e-12))),
                    "log_rmse": lrmse_m,
                    "log_rmse_red_vs_har_pct": float(100.0 * (1.0 - lrmse_m / max(lrmse_har, 1e-12))),
                    "log_rmse_red_vs_baserate_pct": float(100.0 * (1.0 - lrmse_m / max(lrmse_tb, 1e-12))),
                    "level_rmse": rmse_m,
                    "level_rmse_red_vs_har_pct": float(100.0 * (1.0 - rmse_m / max(rmse_har, 1e-12))),
                    "level_rmse_red_vs_baserate_pct": float(100.0 * (1.0 - rmse_m / max(rmse_tb, 1e-12))),
                    "p_qlike_vs_har": float(p_ql["p_one_sided"]),
                    "mcs_p": float(mcs_p[m_name]),
                }
            q2[h_key][tgt_name] = {"cases": int(len(r_h)), "models": t_models}

        # Q3: 3-outcome directional asymmetry & exact Magnitude vs Direction bits decomposition
        y3 = panel["y_dir3"][r_h, hi].astype(np.int64)
        y_sw = (y3 != 0).astype(np.float64)
        sw_mask = y3 != 0
        y_up_cond = (y3[sw_mask] == 1).astype(np.float64)
        whip_rate = float(np.nanmean(panel["y_whipsaw"][r_h, hi]))

        tb_p3 = preds["TRAILING_BASERATE"]["p_dir3"][vh, hi]
        har_p3 = preds["HAR_LINEAR"]["p_dir3"][vh, hi]
        nll3_tb = multiclass_nll(tb_p3, y3)
        nll3_har = multiclass_nll(har_p3, y3)
        mag_nll_tb = binary_nll(tb_p3[:, 1] + tb_p3[:, 2], y_sw)
        tb_cond_up = np.clip(tb_p3[sw_mask, 1] / np.maximum(tb_p3[sw_mask, 1] + tb_p3[sw_mask, 2], 1e-6), 1e-5, 1.0 - 1e-5)
        cond_nll_tb = binary_nll(tb_cond_up, y_up_cond)
        y3_oh = np.eye(3)[y3]
        bs3_tb = float(np.mean(np.sum((tb_p3 - y3_oh) ** 2, axis=1)))

        m3_res: dict[str, Any] = {}
        for m_name in model_names:
            p3 = preds[m_name]["p_dir3"][vh, hi]
            nll3 = multiclass_nll(p3, y3)
            p_sw_imp = np.clip(p3[:, 1] + p3[:, 2], 1e-5, 1.0 - 1e-5)
            mag_nll = binary_nll(p_sw_imp, y_sw)
            p_up_cond = np.clip(p3[sw_mask, 1] / np.maximum(p3[sw_mask, 1] + p3[sw_mask, 2], 1e-6), 1e-5, 1.0 - 1e-5)
            cond_nll = binary_nll(p_up_cond, y_up_cond)

            total_bits = float(np.mean(nll3_tb - nll3) / ln2)
            mag_bits = float(np.mean(mag_nll_tb - mag_nll) / ln2)
            cond_dir_bits_on_swings = float(np.mean(cond_nll_tb - cond_nll) / ln2) if len(y_up_cond) > 0 else 0.0
            dir_bits_contrib = float(y_sw.mean()) * cond_dir_bits_on_swings

            p_cond = (
                paired_gain_p(
                    (cond_nll_tb - cond_nll) / ln2,
                    horizon=max(3, int(h_val // 2)),
                    block=min(14, max(4, len(y_up_cond) // 10)),
                    draws=int(cfg["bootstrap_draws"]),
                    seed=int(cfg["seed"]) + 300 + hi,
                )
                if len(y_up_cond) >= 20 and m_name != "TRAILING_BASERATE"
                else {"p_one_sided": 0.5}
            )
            p_tot_har = (
                paired_gain_p(
                    (nll3_har - nll3) / ln2,
                    horizon=int(h_val),
                    block=int(cfg["bootstrap_block"]),
                    draws=int(cfg["bootstrap_draws"]),
                    seed=int(cfg["seed"]) + 350 + hi,
                )
                if m_name != "HAR_LINEAR"
                else {"p_one_sided": 0.5}
            )
            bs3_m = float(np.mean(np.sum((p3 - y3_oh) ** 2, axis=1)))
            m3_res[m_name] = {
                "bits_3class_vs_baserate": total_bits,
                "bits_3class_vs_har": float(np.mean(nll3_har - nll3) / ln2),
                "p_3class_vs_har": float(p_tot_har["p_one_sided"]),
                "bits_unsigned_magnitude": mag_bits,
                "bits_direction_given_swing": cond_dir_bits_on_swings,
                "bits_direction_total_contrib": dir_bits_contrib,
                "magnitude_share_of_positive_skill": float(
                    max(mag_bits, 0.0) / max(max(mag_bits, 0.0) + max(dir_bits_contrib, 0.0), 1e-9)
                ),
                "p_direction_given_swing_positive": float(p_cond["p_one_sided"]),
                "bss_3class": float(1.0 - bs3_m / max(bs3_tb, 1e-12)),
                "auc_up_vs_rest": roc_auc(p3[:, 1], (y3 == 1).astype(float)),
                "auc_down_vs_rest": roc_auc(p3[:, 2], (y3 == 2).astype(float)),
                "auc_up_vs_down_given_swing": roc_auc(p_up_cond, y_up_cond) if len(y_up_cond) > 5 else 0.5,
            }

        q3[h_key] = {
            "cases": int(len(r_h)),
            "class_rates": {
                "bounded": float(np.mean(y3 == 0)),
                "up_breakout": float(np.mean(y3 == 1)),
                "down_drop": float(np.mean(y3 == 2)),
            },
            "whipsaw_both_hit_rate": whip_rate,
            "models": m3_res,
        }

    return {"q1": q1, "q2": q2, "q3": q3}


def validation_composite_score(scored: dict[str, Any], model_name: str) -> float:
    """Pre-registered validation composite S_val across H in {7, 14, 30}."""
    h_keys = list(scored["q1"].keys())
    q1_bits = float(np.mean([scored["q1"][hk]["1p5_sigma"]["models"][model_name]["bits_vs_baserate"] for hk in h_keys]))
    q2_frac = float(
        np.mean(
            [
                0.5
                * (
                    scored["q2"][hk]["peak_to_trough_log_span"]["models"][model_name]["qlike_red_vs_baserate_pct"]
                    + scored["q2"][hk]["realized_volatility"]["models"][model_name]["qlike_red_vs_baserate_pct"]
                )
                / 100.0
                for hk in h_keys
            ]
        )
    )
    q3_bits = float(np.mean([scored["q3"][hk]["models"][model_name]["bits_3class_vs_baserate"] for hk in h_keys]))
    return (q1_bits + q2_frac + q3_bits) / 3.0


# ---------------------------------------------------------------------------
# Buy / Sell / Hold Strategy Utility Engine (Q4)
# ---------------------------------------------------------------------------


def banded_share(target_ratio: np.ndarray, band: float = 0.20) -> np.ndarray:
    """Clipped exposure in [0, 1] moving only when target differs by >= band."""
    out = np.empty(len(target_ratio), dtype=np.float64)
    cur = 1.0
    for i, x in enumerate(target_ratio):
        if np.isfinite(x):
            tgt = float(np.clip(x, 0.0, 1.0))
            if i == 0 or abs(tgt - cur) >= band - 1e-9:
                cur = round(tgt / band) * band if band > 0 else tgt
                cur = float(np.clip(cur, 0.0, 1.0))
        out[i] = cur
    return out


def strategy_signals_from_preds(
    p_dir3_h30: np.ndarray,
    base_dir3_h30: np.ndarray,
    mode: str,
    band: float = 0.20,
) -> np.ndarray:
    """Map causal H=30 3-outcome forecast to target risky asset share in [0, 1]."""
    p_up = np.clip(p_dir3_h30[:, 1], 1e-4, 1.0)
    p_dn = np.clip(p_dir3_h30[:, 2], 1e-4, 1.0)
    b_up = np.clip(base_dir3_h30[:, 1], 1e-4, 1.0)
    b_dn = np.clip(base_dir3_h30[:, 2], 1e-4, 1.0)

    if mode == "RISK_GATE":
        ratio = b_dn / p_dn
    elif mode == "ASYM_SIZING":
        tilt = np.sqrt(np.clip(p_up / b_up, 0.5, 2.0))
        ratio = (b_dn / p_dn) * tilt
    else:
        raise ValueError(f"Unknown strategy mode: {mode}")
    return banded_share(ratio, band=band)


def evaluate_portfolio_path(
    weights: np.ndarray,
    ret_risky: np.ndarray,
    ret_safe: np.ndarray,
    cost_risky: float,
    cost_safe: float,
    capital: float = 100000.0,
    shift_guard: int = 21,
) -> dict[str, Any]:
    """Evaluate daily log growth, terminal wealth, max drawdown, constant-share benchmark, and circular-shift p-values."""
    w = np.asarray(weights, dtype=np.float64)
    m = len(w)

    def _run_one(w_path: np.ndarray, charge_trades: bool = True) -> tuple[np.ndarray, float, float, float, float]:
        if charge_trades:
            dw = np.abs(np.diff(w_path, prepend=w_path[0]))
            fee = dw * (cost_risky + cost_safe)
            fee[0] = w_path[0] * cost_risky + (1.0 - w_path[0]) * cost_safe
        else:
            fee = np.zeros(m, dtype=np.float64)
            fee[0] = w_path[0] * cost_risky + (1.0 - w_path[0]) * cost_safe
        g = np.log1p(np.maximum(w_path * ret_risky + (1.0 - w_path) * ret_safe, -0.99)) - fee
        cum = np.r_[0.0, np.cumsum(g)]
        dd = cum - np.maximum.accumulate(cum)
        max_fall = float(np.expm1(dd.min()))
        mean_depth = float(np.expm1(dd[1:].mean()))
        end_val = float(capital * np.exp(cum[-1]))
        return g, end_val, max_fall, mean_depth, float(cum[-1])

    _, end_own, fall_own, depth_own, logg_own = _run_one(w, True)
    w_const = np.full(m, float(w.mean()))
    _, end_const, fall_const, depth_const, logg_const = _run_one(w_const, False)
    _, end_hold, fall_hold, depth_hold, logg_hold = _run_one(np.ones(m), False)

    offsets = range(shift_guard, max(shift_guard + 1, m - shift_guard + 1))
    shifts = np.array([_run_one(np.roll(w, off), True)[1:] for off in offsets])
    # shifts cols: 0=end, 1=max_fall (less negative is better -> >=), 2=mean_depth, 3=logg
    p_end = float((1 + np.sum(shifts[:, 0] >= end_own - 1e-9)) / (1 + len(shifts)))
    p_fall = float((1 + np.sum(shifts[:, 1] >= fall_own - 1e-12)) / (1 + len(shifts)))
    p_logg = float((1 + np.sum(shifts[:, 3] >= logg_own - 1e-12)) / (1 + len(shifts)))

    years = max(m / 252.0, 1e-6)
    return {
        "days": int(m),
        "mean_share": float(w.mean()),
        "rebalances": int(np.sum(np.abs(np.diff(w)) > 1e-9)),
        "terminal_usd": end_own,
        "cagr": float((end_own / capital) ** (1.0 / years) - 1.0),
        "log_growth": logg_own,
        "max_drawdown": fall_own,
        "mean_drawdown": depth_own,
        "constant_share_terminal_usd": end_const,
        "constant_share_log_growth": logg_const,
        "constant_share_max_drawdown": fall_const,
        "buy_and_hold_terminal_usd": end_hold,
        "buy_and_hold_log_growth": logg_hold,
        "buy_and_hold_max_drawdown": fall_hold,
        "shifted_median_terminal_usd": float(np.median(shifts[:, 0])),
        "shifted_median_max_drawdown": float(np.median(shifts[:, 1])),
        "p_shift_terminal": p_end,
        "p_shift_max_drawdown": p_fall,
        "p_shift_log_growth": p_logg,
        "beats_constant_share_growth": bool(logg_own >= logg_const - 1e-12),
    }


def _fit_btc_neural_job(job: tuple[Any, ...]) -> tuple[str, int, dict[str, np.ndarray], dict[str, Any], dict[str, torch.Tensor] | None, dict[str, np.ndarray] | None]:
    """Isolated deterministic worker for one (year, model_label) annual refit."""
    torch.set_num_threads(1)
    btc_panel, yr, label, arch_name, w_len, max_w, cfg, seed, shuffle_targets, keep_models = job
    cutoff = f"{yr}-01-01"
    eval_rows = eligible_rows(
        btc_panel,
        window=max_w,
        start_day=f"{yr}-01-01",
        end_day=f"{yr}-12-31",
        require_targets=False,
    )
    eval_rows = eval_rows[np.isfinite(btc_panel["y_span"][eval_rows, 0])]

    store = MultiPanelTensorStore([btc_panel])
    tr_base = eligible_rows(btc_panel, window=max_w, cutoff_day=cutoff, require_targets=True)
    local_store = store
    if shuffle_targets:
        rng_s = np.random.default_rng(int(cfg["seed"]) + 9000 + yr)
        perm = tr_base[rng_s.permutation(len(tr_base))]
        local_store = copy.deepcopy(store)
        local_store.y_bin[tr_base] = store.y_bin[perm]
        local_store.y_dir3[tr_base] = store.y_dir3[perm]
        sp_res = torch.log(store.y_span[perm]) - store.anchor_span[perm]
        rv_res = torch.log(store.y_rvar[perm]) - store.anchor_rvar[perm]
        local_store.y_span[tr_base] = torch.exp((store.anchor_span[tr_base] + sp_res).clamp(-10.0, 5.0))
        local_store.y_rvar[tr_base] = torch.exp((store.anchor_rvar[tr_base] + rv_res).clamp(-16.0, 2.0))
        local_store.y_sub_span[tr_base] = store.y_sub_span[perm]
        local_store.y_sub_rvar[tr_base] = store.y_sub_rvar[perm]
        local_store.y_sub_up[tr_base] = store.y_sub_up[perm]
        local_store.y_sub_dn[tr_base] = store.y_sub_dn[perm]
        tr_arch = tr_base
    else:
        tr_arch = (
            tr_base
            if arch_name == "DENSE_SUMMARY"
            else eligible_rows(btc_panel, window=w_len, cutoff_day=cutoff, require_targets=True)
        )

    model, info = fit_neural_model(
        arch=arch_name,
        window=w_len,
        store=local_store,
        train_rows=tr_arch,
        cfg=cfg,
        seed=seed,
    )
    info["year"] = yr
    preds = predict_neural_model(model, store, eval_rows)
    if keep_models:
        sd_cpu = {k: v.detach().cpu() for k, v in model.state_dict().items()}
        bstats = compute_base_stats(local_store, tr_arch)
        if arch_name == "PLASTIC_REWIRING_TDNN":
            bstats["_rewired_count"] = np.array(model.rewired_count)
            bstats["_replaced_units"] = np.array(model.replaced_units)
        return label, yr, preds, info, sd_cpu, bstats
    return label, yr, preds, info, None, None


def run_annual_walkforward_bitcoin(
    btc_panel: dict[str, Any],
    years: list[int],
    arch_windows: dict[str, int],
    cfg: dict[str, Any],
    shuffle_targets: bool = False,
    keep_models: bool = False,
    workers: int | None = None,
) -> tuple[dict[str, dict[str, np.ndarray]], np.ndarray, dict[str, Any]]:
    """Run strictly causal annual refits for specified years and stitch out-of-sample predictions."""
    max_w = max(list(arch_windows.values()) + [63])
    eval_slices: list[np.ndarray] = []
    active_years: list[int] = []
    per_year_map: dict[tuple[str, int], dict[str, np.ndarray]] = {}
    fit_logs: dict[str, list[dict[str, Any]]] = {m: [] for m in [*arch_windows.keys(), "DENSE_SUMMARY"]}
    saved_models: dict[tuple[str, int], Any] = {}

    neural_jobs: list[tuple[int, tuple[Any, ...]]] = []

    for yr in years:
        cutoff = f"{yr}-01-01"
        eval_rows = eligible_rows(
            btc_panel,
            window=max_w,
            start_day=f"{yr}-01-01",
            end_day=f"{yr}-12-31",
            require_targets=False,
        )
        eval_rows = eval_rows[np.isfinite(btc_panel["y_span"][eval_rows, 0])]
        if len(eval_rows) == 0:
            continue
        active_years.append(yr)
        eval_slices.append(eval_rows)

        for arch_idx, (label, w_len) in enumerate(arch_windows.items()):
            arch_name = label.split("@")[0]
            seed = int(cfg["seed"]) + yr * 100 + arch_idx * 7 + int(w_len)
            cost_est = int(w_len) * (3 if arch_name in ("CLASSIC_TDNN", "DILATED_MULTISCALE_TDNN") else 1)
            neural_jobs.append(
                (
                    cost_est,
                    (btc_panel, yr, label, arch_name, int(w_len), max_w, cfg, seed, shuffle_targets, keep_models),
                )
            )

        seed_dense = int(cfg["seed"]) + yr * 100 + 91
        neural_jobs.append(
            (
                10,
                (btc_panel, yr, "DENSE_SUMMARY", "DENSE_SUMMARY", 21, max_w, cfg, seed_dense, shuffle_targets, keep_models),
            )
        )

        # Fast analytical baselines (HAR_LINEAR and simple persistence rules)
        tr_base = eligible_rows(btc_panel, window=max_w, cutoff_day=cutoff, require_targets=True)
        local_panel = btc_panel
        if shuffle_targets:
            rng_s = np.random.default_rng(int(cfg["seed"]) + 9000 + yr)
            perm = tr_base[rng_s.permutation(len(tr_base))]
            local_panel = copy.copy(btc_panel)
            local_panel["y_bin"] = btc_panel["y_bin"].copy()
            local_panel["y_dir3"] = btc_panel["y_dir3"].copy()
            local_panel["y_span"] = btc_panel["y_span"].copy()
            local_panel["y_rvar"] = btc_panel["y_rvar"].copy()
            local_panel["y_bin"][tr_base] = btc_panel["y_bin"][perm]
            local_panel["y_dir3"][tr_base] = btc_panel["y_dir3"][perm]
            sp_res = np.log(btc_panel["y_span"][perm]) - btc_panel["anchor_span"][perm]
            rv_res = np.log(btc_panel["y_rvar"][perm]) - btc_panel["anchor_rvar"][perm]
            local_panel["y_span"][tr_base] = np.exp(np.clip(btc_panel["anchor_span"][tr_base] + sp_res, -10.0, 5.0))
            local_panel["y_rvar"][tr_base] = np.exp(np.clip(btc_panel["anchor_rvar"][tr_base] + rv_res, -16.0, 2.0))

        har_fit = fit_har_linear([local_panel], [(0, tr_base)], cfg)
        per_year_map[("HAR_LINEAR", yr)] = predict_har_linear(har_fit, btc_panel, eval_rows)
        if keep_models:
            saved_models[("HAR_LINEAR", yr)] = har_fit

        tb_p, ep_p = predict_simple_rules(btc_panel, eval_rows, pers_window=int(cfg["persistence_window"]))
        per_year_map[("TRAILING_BASERATE", yr)] = tb_p
        per_year_map[("EMPIRICAL_PERSISTENCE", yr)] = ep_p

    # Sort neural jobs LPT (heaviest W=126 first) for balanced parallel execution
    neural_jobs.sort(key=lambda item: item[0], reverse=True)
    raw_jobs = [item[1] for item in neural_jobs]
    n_workers = min(len(raw_jobs), int(workers if workers is not None else min(12, os.cpu_count() or 4)))

    if n_workers <= 1:
        job_outputs = [_fit_btc_neural_job(j) for j in raw_jobs]
    else:
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            job_outputs = list(pool.map(_fit_btc_neural_job, raw_jobs))

    for label, yr, preds, info, sd_cpu, bstats in job_outputs:
        per_year_map[(label, yr)] = preds
        fit_logs[label].append(info)
        if keep_models and sd_cpu is not None and bstats is not None:
            arch_name = label.split("@")[0]
            w_len = 21 if label == "DENSE_SUMMARY" else int(arch_windows[label])
            clean_bs = {k: v for k, v in bstats.items() if not k.startswith("_")}
            rebuilt = TDNNForecaster(
                arch=arch_name,
                window=w_len,
                in_channels=btc_panel["seq"].shape[1],
                summary_dim=btc_panel["summary"].shape[1],
                cfg=cfg,
                base_stats=clean_bs,
                seed=int(cfg["seed"]),
            )
            rebuilt.load_state_dict(sd_cpu)
            if arch_name == "PLASTIC_REWIRING_TDNN":
                rebuilt.rewired_count = int(bstats["_rewired_count"])
                rebuilt.replaced_units = int(bstats["_replaced_units"])
            rebuilt.eval()
            saved_models[(label, yr)] = rebuilt

    for m_k in fit_logs:
        fit_logs[m_k].sort(key=lambda r: r["year"])

    all_rows = np.concatenate(eval_slices, axis=0)
    all_model_names = [*arch_windows.keys(), "DENSE_SUMMARY", "HAR_LINEAR", "TRAILING_BASERATE", "EMPIRICAL_PERSISTENCE"]
    stitched: dict[str, dict[str, np.ndarray]] = {}
    for m_name in all_model_names:
        plist = [per_year_map[(m_name, yr)] for yr in active_years]
        keys = plist[0].keys()
        stitched[m_name] = {k: np.concatenate([p[k] for p in plist], axis=0) for k in keys}

    return stitched, all_rows, {"fit_logs": fit_logs, "saved_models": saved_models}


if __name__ == "__main__":
    import argparse
    import data16

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--synthetic-selfcheck", action="store_true", help="Run synthetic smoke test without disk data")
    ap.add_argument("--data-dir", default=None, help="External dataset root (or POWSEC_DATA_DIR)")
    args = ap.parse_args()
    if args.synthetic_selfcheck:
        sim = data16.simulate_panel(950, seed=16)
        cfg_fast = dict(DEFAULT_CONFIG, train_steps=80, bootstrap_draws=200)
        preds, rows, meta = run_annual_walkforward_bitcoin(
            sim,
            years=[2017],
            arch_windows={a: 21 for a in TDNN_ARCHS},
            cfg=cfg_fast,
        )
        sc = score_predictions(preds, sim, rows, cfg_fast)
        print("Synthetic check ok:", len(rows), {a: round(validation_composite_score(sc, a), 4) for a in TDNN_ARCHS})
    else:
        btc = data16.load_bitcoin(args.data_dir)
        print("Loaded BTC for tdnn16:", len(btc["days"]))
