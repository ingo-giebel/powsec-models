"""CPU learners. The only inter-observation state at inference is the Oja trace."""

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

torch.set_num_threads(1)
torch.use_deterministic_algorithms(True)
BASIS = ["linear", "tanh", "relu", "sin", "gaussian"]


class Net(nn.Module):
    penalty = 0.0

    def monitor(self, y):
        pass

    def cycle(self):
        pass

    def details(self):
        return {}

    def describe(self):
        w = self.edges.detach().abs()
        hub = w.sum(0).argsort(descending=True)[:6]
        edges = []
        for i in hub:
            for j in w[:, i].argsort(descending=True)[:4]:
                if w[j, i] > 0:
                    edges.append([int(i), int(j), float(self.edges[j, i])])
        return dict(
            allocated_parameters=sum(p.numel() for p in self.parameters()),
            input_edges=int((w != 0).sum()),
            hidden=w.shape[0],
            hub_graph=edges,
            **self.details(),
        )


class Hyper(Net):
    def __init__(self):
        super().__init__()
        self.base = nn.Linear(27, 16)
        self.gen = nn.Sequential(nn.Linear(4, 8), nn.Tanh(), nn.Linear(8, 43))
        self.head = nn.Linear(16, 1)

    def forward(self, x):
        a, b = self.gen(x[:, [0, 7, 8, 23]]).split([27, 16], 1)
        self.edges = self.base.weight + 0.1 * b[0, :, None] * a[0]
        self.delta = 0.1 * b.norm(dim=1) * a.norm(dim=1)
        h = self.base(x) + 0.1 * (a * x).sum(1, keepdim=True) * b
        return self.head(h.tanh()).flatten()

    def details(self):
        return dict(delta_norm=float(self.delta.mean()), rank=1)


class Fast(Net):
    def __init__(self):
        super().__init__()
        self.base = nn.Linear(27, 12)
        self.head = nn.Linear(12, 1)
        self.alpha = nn.Parameter(torch.full((12, 27), 0.05))
        self.beta = nn.Parameter(torch.full((12,), 0.05))

    def forward(self, seq):
        a = b = 0.0
        for x in seq.unbind(1):
            self.edges = self.base.weight + self.alpha * (
                a[0] if torch.is_tensor(a) else a
            )
            h = (self.base(x) + (self.alpha * a * x[:, None, :]).sum(2)).tanh()
            z = self.head(h).flatten() + (self.beta * b * h).sum(1)
            y = z.tanh()[:, None]
            a = 0.85 * a + 0.08 * h[:, :, None] * (x[:, None, :] - h[:, :, None] * a)
            b = 0.85 * b + 0.08 * y * (h - y * b)
        self.trace = (a.square().sum((1, 2)) + b.square().sum(1)).sqrt()
        return z

    def details(self):
        return dict(
            trace_norm=float(self.trace.mean()),
            alpha_norm=float(
                (self.alpha.square().sum() + self.beta.square().sum()).sqrt()
            ),
        )


class Surgery(Net):
    def __init__(self):
        super().__init__()
        self.base = nn.Linear(27, 24)
        self.head = nn.Linear(24, 1)
        self.live = torch.arange(24) < 8
        self.mask = torch.ones(24, 27, dtype=torch.bool)
        self.grads = []
        self.util = []
        self.events = []

    def forward(self, x):
        self.edges = self.base.weight * self.mask * self.live[:, None]
        h = F.linear(x, self.edges, self.base.bias).tanh() * self.live
        self.activity = h.detach().abs().mean(0)
        return self.head(h).flatten()

    def monitor(self, y):
        self.grads.append(self.base.weight.grad.clone())
        self.util.append(self.activity * self.head.weight.detach()[0].abs())

    @torch.no_grad()
    def cycle(self):
        g = torch.stack(self.grads)
        u = torch.stack(self.util).mean(0)
        self.grads = []
        self.util = []
        var = g.var(0).sum(1)
        w = self.base.weight
        v = self.head.weight[0]
        # Drop bottom utility tail and weak synapses; renew the near-dead survivors.
        low = u[self.live].median()
        cut = self.live & (u < 0.15 * low)
        cut[u.argsort()[-6:]] = False
        self.live[cut] = False
        importance = (w * g.abs().mean(0)).abs()
        present = self.mask & self.live[:, None]
        self.mask[
            present & (importance < torch.quantile(importance[present], 0.10))
        ] = False
        dead = self.live & ((u < 0.35 * low) | (self.mask.sum(1) < 4))
        w[dead] = torch.randn(int(dead.sum()), 27) / 27**0.5
        self.mask[dead] = True
        self.base.bias[dead] = 0
        v[dead] = 0
        high = self.live & ~dead & (var > 1.5 * var[self.live].median())
        count = 0
        for i, j in zip(
            var.masked_fill(~high, -1).argsort(descending=True)[
                : min(2, int(high.sum()))
            ],
            torch.where(~self.live)[0],
        ):
            self.live[j] = True
            self.mask[j] = self.mask[i]
            w[j] = w[i] + 0.02 * torch.randn(27)
            self.base.bias[j] = self.base.bias[i]
            v[i] *= 0.5
            v[j] = v[i]
            count += 1
        self.events.append(
            dict(
                width=int(self.live.sum()),
                split=count,
                pruned=int(cut.sum()),
                reset=int(dead.sum()),
                edges_cut=int((present & ~self.mask).sum()),
            )
        )

    def details(self):
        return dict(
            width=int(self.live.sum()),
            history=self.events,
            active_parameters=int(self.mask[self.live].sum() + 2 * self.live.sum() + 1),
        )


class Morph(Net):
    def __init__(self):
        super().__init__()
        self.base = nn.Linear(27, 16)
        self.head = nn.Linear(16, 1)
        self.gate = nn.Parameter(torch.randn(16, 27) * 0.1)
        self.mix = nn.Parameter(torch.randn(16, 5) * 0.05)

    def forward(self, x):
        soft = torch.sigmoid(6 * self.gate)
        hard = (soft > 0.5).float()
        gate = hard + (soft - soft.detach())
        self.penalty = 0.01 * soft.mean()
        self.edges = self.base.weight * gate
        z = F.linear(x, self.edges, self.base.bias)
        f = torch.stack([z, z.tanh(), z.relu(), z.sin(), (-z.square()).exp()], 2)
        self.weights = (5 * self.mix).softmax(1)
        return self.head((f * self.weights).sum(2)).flatten()

    def details(self):
        return dict(
            basis=BASIS,
            mixtures=self.weights.tolist(),
            dominant=[BASIS[i] for i in self.weights.argmax(1).tolist()],
        )


class Modular(Net):
    def __init__(self):
        super().__init__()
        self.base = nn.Linear(27, 36)
        self.out = nn.Parameter(torch.randn(6, 6) * 0.1)
        self.router = nn.Linear(27, 6)
        self.live = torch.arange(6) < 2
        self.mass = []
        self.err = []
        self.history = []

    def forward(self, x):
        self.edges = self.base.weight * self.live.repeat_interleave(6)[:, None]
        self.route = self.router(x).masked_fill(~self.live, -torch.inf).softmax(1)
        self.logits = self.offset + (self.base(x).view(-1, 6, 6).tanh() * self.out).sum(
            2
        )
        return (self.route * self.logits).sum(1)

    @torch.no_grad()
    def monitor(self, y):
        self.mass.append(self.route.sum(0))
        self.err.append(
            (
                self.route
                * F.binary_cross_entropy_with_logits(
                    self.logits, y[:, None].expand_as(self.route), reduction="none"
                )
            ).sum(0)
        )

    @torch.no_grad()
    def cycle(self):
        mass = torch.stack(self.mass).sum(0)
        loss = torch.stack(self.err).sum(0) / mass.clamp(min=1)
        self.mass = []
        self.err = []
        mass /= mass.sum()
        drop = self.live & (mass < 0.10)
        drop[mass.argsort()[-2:]] = False
        self.live[drop] = False
        src = int(loss.masked_fill(~self.live, -1).argmax())
        dst = None
        if (~self.live).any() and loss[src] > loss[self.live].mean():
            dst = int(torch.where(~self.live)[0][0])
            self.live[dst] = True
            for param in (
                self.base.weight.view(6, -1),
                self.base.bias.view(6, -1),
                self.out,
                self.router.weight,
            ):
                param[dst] = param[src] + 0.04 * torch.randn_like(param[src])
            self.router.bias[src] -= np.log(2)
            self.router.bias[dst] = self.router.bias[src]
        self.history.append(
            dict(
                modules=int(self.live.sum()),
                source=src,
                destination=dst,
                pruned=int(drop.sum()),
            )
        )

    def details(self):
        return dict(
            width=int(self.live.sum()) * 6,
            modules=int(self.live.sum()),
            traffic=self.route.mean(0).tolist(),
            history=self.history,
        )


NEW = {
    "HYPERNET": Hyper,
    "FASTWEIGHT": Fast,
    "SELFSURGERY": Surgery,
    "MORPHACT": Morph,
    "MODULAR_SPLIT": Modular,
}


def ensemble(name, year, X, train, y, test):
    """Flat rows refer to a series-major panel; missing history is zero after scaling."""
    N, T, _ = X.shape
    X = torch.from_numpy(np.nan_to_num(X).reshape(-1, 27))
    y = torch.from_numpy(y)

    def batch(ids):
        if name != "FASTWEIGHT":
            return X[ids]
        t = ids[:, None] % T + torch.arange(-5, 1)
        return X[(ids[:, None] // T) * T + t.clamp_min(0)] * (t >= 0)[:, :, None]

    models = []
    train = torch.from_numpy(train)
    test = torch.from_numpy(test)
    bias = float(torch.logit(y.mean()))
    for i in range(12):
        torch.manual_seed(15000 + year + 100 * i)
        net = NEW[name]()
        net.offset = bias if name == "MODULAR_SPLIT" else 0.0
        opt = torch.optim.Adam(net.parameters(), lr=0.003)
        for step in range(160):
            ix = torch.randint(len(y), (128,))
            z = net(batch(train[ix])) + bias - net.offset
            loss = F.binary_cross_entropy_with_logits(z, y[ix]) + net.penalty
            opt.zero_grad()
            loss.backward()
            net.monitor(y[ix])
            opt.step()
            if step % 20 == 19:
                net.cycle()
        models.append(net.eval())
    result = []
    with torch.no_grad():
        for j in range(0, len(test), 1024):
            ids = test[j : j + 1024]
            x = batch(F.pad(ids, (0, 1024 - len(ids))))
            p = (
                torch.stack(
                    [(m(x) + bias - m.offset).sigmoid()[: len(ids)] for m in models]
                )
                .double()
                .view(3, 4, -1)
                .mean(1)
            )
            result.append(torch.logit(p, eps=1e-6).mean(0).numpy())
            if not j:
                info = [m.describe() for m in models]
    return np.concatenate(result), info
