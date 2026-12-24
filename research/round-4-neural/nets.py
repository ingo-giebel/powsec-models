"""Networks and training. Ten members are trained side by side in one batched model
(grouped layers); they share no weight and see different batches and dropout."""

import os
import time

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

import core

HEADS = ("S1", "S7", "Q05", "Q95", "F7", "M1", "M7")
LOSSES = ("S1", "S7", "Q1", "F7", "M1", "M7")
MEMBERS = 10
STEPS = 25  # optimizer steps per epoch
BATCH = 256
MAX_EPOCHS = 80
PATIENCE = 10
RATE = 1e-3
TAU = (0.05, 0.95)
STOP_ON = os.environ.get("NEURAL_STOP", "member")


class Grouped(nn.Module):
    """One independent convolution per member."""

    def __init__(self, members, n_in, n_out, kernel=1, dilation=1, zero=False):
        super().__init__()
        self.conv = nn.Conv1d(
            members * n_in, members * n_out, kernel, dilation=dilation, groups=members
        )
        if zero:
            nn.init.zeros_(self.conv.weight)
            nn.init.zeros_(self.conv.bias)

    def forward(self, x):
        return self.conv(x)


class Network(nn.Module):
    """Corrections to the published forecasts; all zero when untrained.

    kind "mlp": two hidden layers on the static inputs. kind "tcn": dilated causal
    convolutions over the daily sequence, whose last state joins the static inputs.
    """

    def __init__(self, kind, n_static, width, dropout, channels=0, linear=False,
                 dilations=(1, 2, 4, 8, 16), members=MEMBERS):
        super().__init__()
        self.kind, self.members, self.channels = kind, members, channels
        self.act = nn.Identity() if linear else nn.SiLU()
        self.drop = nn.Dropout(dropout)
        self.dilations = dilations
        n_head = n_static
        if kind == "tcn":
            self.first = Grouped(members, core.N_SEQ, channels)
            self.convs = nn.ModuleList(
                [Grouped(members, channels, channels, 3, d) for d in dilations]
            )
            n_head += channels
        self.hidden = Grouped(members, n_head, width)
        if kind == "mlp":
            self.hidden2 = Grouped(members, width, width)
        self.out = Grouped(members, width, len(HEADS), zero=True)

    def forward(self, static, seq=None):
        """static [B, M, S]; seq [B, M, C, L]; returns [B, M, heads]."""
        b, m = static.shape[:2]
        z = static
        if self.kind == "tcn":
            h = self.first(seq.reshape(b, m * seq.shape[2], seq.shape[3]))
            for d, conv in zip(self.dilations, self.convs, strict=True):
                h = h + self.drop(self.act(conv(F.pad(h, (2 * d, 0)))))
            z = torch.cat([h[:, :, -1].reshape(b, m, self.channels), static], dim=2)
        z = self.drop(self.act(self.hidden(z.reshape(b, -1, 1))))
        if self.kind == "mlp":
            z = self.drop(self.act(self.hidden2(z)))
        return 3 * torch.tanh(self.out(z).reshape(b, m, len(HEADS)) / 3)

    def size(self):
        return sum(p.numel() for p in self.parameters()) // self.members


def apply(delta, base):
    """Forecasts from corrections. base: S1, S7, q05, q95, pF, median 1, median 7."""
    sd = torch.sqrt(base[..., 0])
    p = base[..., 4].clamp(1e-4, 1 - 1e-4)
    return {
        "S1": base[..., 0] * torch.exp(delta[..., 0]),
        "S7": base[..., 1] * torch.exp(delta[..., 1]),
        "Q05": base[..., 2] + delta[..., 2] * sd,
        "Q95": base[..., 3] + delta[..., 3] * sd,
        "F7": torch.sigmoid(torch.log(p / (1 - p)) + delta[..., 4]),
        "M1": base[..., 5] * torch.exp(delta[..., 5]),
        "M7": base[..., 6] * torch.exp(delta[..., 6]),
    }


def losses(delta, base, y, training):
    """Loss per case and target [.., 6]. y: variance 1 d, variance 7 d, return, fall.

    The scoring version is the loss of the verdict. The training version divides the
    range and median losses by the published swing forecast, so that wild months do
    not dominate, and uses the log loss for the fall.
    """
    f = apply(delta, base)
    sd = torch.sqrt(base[..., 0])
    out = []
    for k, col in (("S1", 0), ("S7", 1)):
        ratio = y[..., col] / f[k]
        out.append(ratio - torch.log(ratio) - 1)
    pin = 0
    for k, tau in zip(("Q05", "Q95"), TAU, strict=True):
        d = y[..., 2] - f[k]
        pin = pin + torch.maximum(tau * d, (tau - 1) * d) / 2
    out.append(pin / sd if training else pin)
    if training:
        p = f["F7"].clamp(1e-6, 1 - 1e-6)
        out.append(-(y[..., 3] * torch.log(p) + (1 - y[..., 3]) * torch.log(1 - p)))
    else:
        out.append((f["F7"] - y[..., 3]) ** 2)
    for k, col, scale in (("M1", 0, sd), ("M7", 1, torch.sqrt(base[..., 1]))):
        miss = torch.abs(torch.sqrt(y[..., col]) - f[k])
        out.append(miss / scale if training else miss)
    return torch.stack(out, dim=-1)


def masked_mean(values, mask):
    """Mean over the cases (dim 0) of each target, ignoring unknown outcomes."""
    return (values * mask).sum(dim=0) / mask.sum(dim=0).clamp(min=1)


class Tensors:
    """One set of cases on the device. Unknown outcomes are masked."""

    def __init__(self, rows, device, scale=None):
        static, seq, base, y = rows
        self.n = len(static)
        known = np.isfinite(y)
        mask = np.column_stack(
            [known[:, 0], known[:, 1], known[:, 2], known[:, 3], known[:, 0], known[:, 1]]
        )
        self.scale = scale or {
            "static": (static.mean(0), static.std(0) + 1e-6),
            "seq": None
            if seq is None
            else (seq.mean((0, 2), keepdims=True)[0], seq.std((0, 2), keepdims=True)[0] + 1e-6),
        }
        tensor = lambda a: torch.tensor(np.asarray(a, "f"), device=device)  # noqa: E731
        m, s = self.scale["static"]
        self.static = tensor((static - m) / s)
        self.seq = None
        if seq is not None:
            m, s = self.scale["seq"]
            self.seq = tensor((seq - m) / s)
        self.base = tensor(base)
        self.y = tensor(np.where(known, y, 1.0))
        self.mask = tensor(mask)

    def batch(self, index):
        """Cases for every member: index [B, M] or None for all cases, same for all."""
        if index is None:
            def spread(a):
                return a.unsqueeze(1).expand(-1, MEMBERS, *a.shape[1:])
        else:
            def spread(a):
                return a[index]
        seq = None if self.seq is None else spread(self.seq)
        return spread(self.static), seq, spread(self.base), spread(self.y), spread(self.mask)


def evaluate(model, data, chunk=1024):
    """Corrections [N, M, heads] and scoring loss per member and target [M, 6]."""
    model.eval()
    parts, total, count = [], 0, 0
    with torch.no_grad():
        for a in range(0, data.n, chunk):
            index = torch.arange(a, min(a + chunk, data.n), device=data.static.device)
            index = index[:, None].expand(-1, MEMBERS)
            static, seq, base, y, mask = data.batch(index)
            delta = model(static, seq)
            parts.append(delta)
            total = total + (losses(delta, base, y, False) * mask).sum(dim=0)
            count = count + mask.sum(dim=0)
    return torch.cat(parts), total / count.clamp(min=1)


LOSS_OF_HEAD = (0, 1, 2, 2, 3, 4, 5)  # which target each of the seven outputs serves


def fit(make, train, epochs, generator, watch=None, predict=None, weight_decay=1e-2,
        per_target=False):
    """Train all members for up to `epochs` epochs.

    With `watch`, the score on those later cases is recorded after every epoch and
    training stops when no member has improved for PATIENCE epochs. With `predict`
    and a list of epochs per member, the corrections of each member are taken at the
    end of its own epoch; a member with zero epochs keeps the published forecast.
    """
    device = train.static.device
    model = make().to(device)
    optimizer = torch.optim.AdamW(model.parameters(), RATE, weight_decay=weight_decay)
    with torch.no_grad():
        zero = torch.zeros(train.n, 1, len(HEADS), device=device)
        start = masked_mean(
            losses(zero, train.base[:, None], train.y[:, None], True),
            train.mask[:, None],
        )
    weight = 1 / start.clamp(min=1e-12)
    curve = []
    taken = None
    if predict is not None:
        taken = torch.zeros(predict.n, MEMBERS, len(HEADS), device=device)
    if watch is not None:
        _, reference = evaluate(model, watch)
        shape = (MEMBERS, len(LOSSES)) if per_target else (MEMBERS,)
        best = torch.ones(shape, device=device)
        best_epoch = torch.zeros(shape, dtype=torch.long, device=device)
    last = int(np.max(epochs)) if predict is not None else epochs
    for epoch in range(1, last + 1):
        model.train()
        for _ in range(STEPS):
            index = torch.randint(
                train.n, (BATCH, MEMBERS), generator=generator, device="cpu"
            ).to(device)
            static, seq, base, y, mask = train.batch(index)
            per_case = losses(model(static, seq), base, y, True)
            loss = (masked_mean(per_case, mask) * weight).sum()
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        if watch is not None:
            delta, score = evaluate(model, watch)
            relative = (score / reference).mean(dim=1)
            if STOP_ON == "ensemble":
                # Score of the forecast made from the mean correction of all members.
                joint = masked_mean(
                    losses(delta.mean(dim=1), watch.base, watch.y, False), watch.mask
                )
                relative = (joint / reference[0]).mean().expand(MEMBERS)
            curve.append(relative.cpu().numpy())
            if per_target:
                # Diagnostic added after the deciding run: every target stops alone.
                relative = score / reference
            better = relative < best - 1e-4
            best = torch.where(better, relative, best)
            best_epoch = torch.where(better, epoch, best_epoch)
            if epoch - int(best_epoch.max()) >= PATIENCE:
                break
        if predict is not None:
            delta, _ = evaluate(model, predict)
            now = np.asarray(epochs) == epoch
            now = now[:, LOSS_OF_HEAD] if now.ndim == 2 else now[:, None]
            taken = torch.where(torch.tensor(now, device=device)[None], delta, taken)
    out = {"parameters": model.size()}
    if watch is not None:
        out |= {
            "epochs": best_epoch.cpu().numpy(),
            "watch_score": best.cpu().numpy(),
            "curve": np.array(curve),
        }
    if predict is not None:
        out["delta"] = taken.cpu().numpy()
    return out


def two_stage(make, early, late, full, predict, seed, weight_decay, per_target=False):
    """Early stopping on the last 15% of the training time, then a fit on all of it."""
    generator = torch.Generator().manual_seed(seed)
    torch.manual_seed(seed)
    t0 = time.time()
    first = fit(make, early, MAX_EPOCHS, generator, watch=late, weight_decay=weight_decay,
                per_target=per_target)
    torch.manual_seed(seed + 1)
    second = fit(
        make, full, first["epochs"], generator, predict=predict, weight_decay=weight_decay
    )
    return {
        "delta": second["delta"],
        "epochs": first["epochs"],
        "watch_score": first["watch_score"],
        "curve": first["curve"],
        "parameters": first["parameters"],
        "seconds": time.time() - t0,
    }
