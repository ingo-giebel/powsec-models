"""Round 5, lane N5: networks and training.

E members are trained side by side in one batched model. They share no weight and
see their own batches and dropout. Tensors are [E, B, ...].

Every model returns the LOG of the variance forecast for four heads
(Garman-Klass 1 and 7 days, realized variance 1 and 7 days). All except the gate are
  log forecast = anchor + linear part + body,
where the anchor is the log of the 30-day mean of the outcome series, the linear part
is set by least squares on the training rows before the first step, and the last layer
of the body starts at zero. An untrained model therefore IS a linear log regression.
"""
import math
import time

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

HOR = (1, 7, 1, 7)
NH = 4
L_SEQ = 64
SEQ_COEF = np.r_[1.0, 0.0, 1.0, 0.5, 0.0, np.full(24, 0.5), 0.0]  # how much of the level each daily value carries


class ELinear(nn.Module):
    def __init__(self, E, i, o, zero=False):
        super().__init__()
        w = torch.zeros(E, i, o) if zero else torch.empty(E, i, o).uniform_(-1, 1) / math.sqrt(i)
        self.w = nn.Parameter(w)
        self.b = nn.Parameter(torch.zeros(E, 1, o))

    def forward(self, x):
        s = x.shape
        return torch.baddbmm(self.b, x.reshape(s[0], -1, s[-1]), self.w).reshape(*s[:-1], -1)


def norm(x):
    return F.layer_norm(x, x.shape[-1:])


class GRUBody(nn.Module):
    def __init__(self, E, n_in, hidden, layers):
        super().__init__()
        self.h = hidden
        self.xi = nn.ModuleList([ELinear(E, n_in if k == 0 else hidden, 3 * hidden) for k in range(layers)])
        self.hh = nn.ModuleList([ELinear(E, hidden, 3 * hidden) for k in range(layers)])
        self.n_out = hidden

    def forward(self, x):  # [E, B, L, C]
        for xi, hh in zip(self.xi, self.hh):
            gi = xi(x)
            h = torch.zeros(*x.shape[:2], self.h, device=x.device)
            out = []
            for t in range(x.shape[2]):
                a, b = gi[:, :, t], hh(h)
                r = torch.sigmoid(a[..., : self.h] + b[..., : self.h])
                z = torch.sigmoid(a[..., self.h: 2 * self.h] + b[..., self.h: 2 * self.h])
                n = torch.tanh(a[..., 2 * self.h:] + r * b[..., 2 * self.h:])
                h = (1 - z) * n + z * h
                out.append(h)
            x = torch.stack(out, 2)
        return h


class NativeGRU(nn.Module):
    """One library GRU per member (used for the large network, where the hand-written cell is too slow)."""

    def __init__(self, E, n_in, hidden, layers, drop):
        super().__init__()
        self.g = nn.ModuleList([nn.GRU(n_in, hidden, layers, batch_first=True, dropout=drop if layers > 1 else 0.0) for _ in range(E)])
        self.n_out = hidden

    def forward(self, x):  # [E, B, L, C]
        return torch.stack([g(x[e])[0][:, -1] for e, g in enumerate(self.g)])


class PatchBody(nn.Module):
    """Attention over 6-hour patches of hourly returns."""

    def __init__(self, E, tokens, d, layers, heads, drop):
        super().__init__()
        self.d, self.heads, self.drop = d, heads, drop
        self.embed = ELinear(E, 12, d)
        self.pos = nn.Parameter(torch.randn(E, 1, tokens, d) * 0.02)
        self.qkv = nn.ModuleList([ELinear(E, d, 3 * d) for _ in range(layers)])
        self.proj = nn.ModuleList([ELinear(E, d, d) for _ in range(layers)])
        self.f1 = nn.ModuleList([ELinear(E, d, 2 * d) for _ in range(layers)])
        self.f2 = nn.ModuleList([ELinear(E, 2 * d, d) for _ in range(layers)])
        self.n_out = 2 * d

    def forward(self, x):  # [E, B, T, 12]
        E, B, T, _ = x.shape
        z = self.embed(x) + self.pos
        for qkv, proj, f1, f2 in zip(self.qkv, self.proj, self.f1, self.f2):
            q, k, v = qkv(norm(z)).reshape(E, B, T, 3, self.heads, -1).permute(3, 0, 1, 4, 2, 5)
            a = F.scaled_dot_product_attention(q, k, v, dropout_p=self.drop if self.training else 0.0)
            z = z + proj(a.transpose(2, 3).reshape(E, B, T, self.d))
            z = z + F.dropout(f2(F.gelu(f1(norm(z)))), self.drop, self.training)
        z = norm(z)
        return torch.cat([z.mean(2), z[:, :, -1]], -1)


class ImageBody(nn.Module):
    """Convolutions over a picture of 30 days by 144 ten-minute slots, 2 channels. The first
    layer reads 80 minutes at a step of 40 minutes, so that the rest works on 30 x 36."""

    def __init__(self, E, chans):
        super().__init__()
        self.E = E
        c1, c2, c3 = chans
        self.c1 = nn.Conv2d(2 * E, c1 * E, (3, 8), stride=(1, 4), padding=(1, 2), groups=E)
        self.c2 = nn.Conv2d(c1 * E, c2 * E, 3, padding=1, groups=E)
        self.c3 = nn.Conv2d(c2 * E, c3 * E, 3, padding=1, groups=E)
        self.n_out = 2 * c3

    def forward(self, x):  # [E, B, 2, 30, 144]
        E, B = x.shape[:2]
        z = x.permute(1, 0, 2, 3, 4).reshape(B, E * 2, 30, 144)
        z = F.silu(self.c1(z))  # [B, E*c1, 30, 36]
        z = F.max_pool2d(F.silu(self.c2(z)), 2)  # 15 x 18
        z = F.max_pool2d(F.silu(self.c3(z)), (1, 2))  # 15 x 9
        z = z.reshape(B, E, -1, z.shape[-2] * z.shape[-1])
        return torch.cat([z.mean(-1), z.amax(-1)], -1).permute(1, 0, 2)


class Net(nn.Module):
    def __init__(self, cfg, E, n_static, scale, n_extra=0, n_stat=0):
        super().__init__()
        self.cfg, self.E, self.kind = cfg, E, cfg["kind"]
        k = self.kind
        self.drop = cfg.get("drop", 0.1)
        for name, v in scale.items():
            self.register_buffer(name, torch.tensor(np.asarray(v, "f")))
        S = n_static
        self.need = set()
        self.n_skip = S
        body_in = 0
        if k in ("gru", "flatseq", "ms", "flatms"):
            self.need.add("seq")
        if k == "gru":
            if cfg.get("native"):
                self.body = NativeGRU(E, 30, cfg["hidden"], cfg.get("layers", 1), self.drop)
            else:
                self.body = GRUBody(E, 30, cfg["hidden"], cfg.get("layers", 1))
            body_in = self.body.n_out + S
        elif k == "flatseq":
            body_in = L_SEQ * 30
        elif k in ("ms", "flatms"):
            body_in = 24 * 30 + S
        elif k in ("patch", "flathour"):
            self.need.add("hour")
            self.days = cfg["days"]
            if k == "patch":
                self.body = PatchBody(E, self.days * 4, cfg["d"], cfg["layers"], cfg.get("heads", 4), self.drop)
                body_in = self.body.n_out + S
            else:
                body_in = self.days * 4 * 12
        elif k == "harconv":
            self.need.add("ten")
            C = cfg["C"]
            self.C = C
            th = torch.randn(E, C, 144) * 0.5
            th[:, 0] = 0
            self.theta = nn.Parameter(th)  # weights of the 144 slots of a day, exp(theta); channel 0 starts as the plain sum
            self.u7 = nn.Parameter(torch.zeros(E, C, 7))  # softmax -> starts as the 7-day mean
            self.u30 = nn.Parameter(torch.zeros(E, C, 30))  # softmax -> starts as the 30-day mean
            self.n_skip = 3 + 5
            body_in = 3 * C + S
        elif k == "image":
            self.need.add("ten")
            self.body = ImageBody(E, cfg["chans"])
            body_in = self.body.n_out + S
        elif k == "flatimg":
            self.need.add("ten")
            body_in = 2 * 30 * 24
        elif k == "level":
            self.need.add("extra")
            self.n_skip = S + n_extra
            body_in = S + n_extra
        elif k == "gate":
            self.need.add("stat")
            self.K = n_stat
            body_in = S
        if k != "gate":
            self.skip = ELinear(E, self.n_skip, NH, zero=True)
        width = cfg.get("width", 0)
        n_out = NH * n_stat if k == "gate" else NH
        if k.startswith("flat") or width == 0:
            self.head = None if (k in ("level", "none") or (k == "harconv" and width == 0) or k == "gate") else ELinear(E, body_in, n_out, zero=True)
            if k == "gate":
                self.const = nn.Parameter(torch.zeros(E, 1, n_out))
        else:
            self.inp = ELinear(E, body_in, width)
            self.blocks = nn.ModuleList([nn.ModuleList([ELinear(E, width, width), ELinear(E, width, width)]) for _ in range(cfg.get("blocks", 0))])
            self.head = ELinear(E, width, n_out, zero=True)

    # ---- inputs ----
    def seq(self, b):
        a = b["a"][..., None, None]
        w = b["seq"] - a * self.seq_coef
        w = torch.cat([w[..., :1], w[..., 1:2] * torch.exp(-a / 2), w[..., 2:]], -1)
        return torch.nan_to_num((w - self.seq_m) / self.seq_s, 0.0, 0.0, 0.0).clamp(-8, 8)

    def static(self, b):
        return ((b["static"] - self.st_m) / self.st_s).clamp(-8, 8)

    def ten_sq(self, b):
        return torch.nan_to_num(144 * b["ten"] ** 2 * torch.exp(-b["a"])[..., None, None], 0.0, 0.0, 0.0)

    def har_feats(self, b):
        sq = self.ten_sq(b)  # [E, B, 30, 144]
        z = torch.einsum("ebdk,eck->ebcd", sq, torch.exp(self.theta)) / 144  # [E, B, C, 30]
        f1 = z[..., -1]
        f7 = (z[..., -7:] * torch.softmax(self.u7, -1)[:, None]).sum(-1)
        f30 = (z * torch.softmax(self.u30, -1)[:, None]).sum(-1)
        return torch.log(torch.stack([f1, f7, f30], -1) + 1e-4)  # [E, B, C, 3]

    def skip_in(self, b):
        st = self.static(b)
        if self.kind == "harconv":
            return torch.cat([self.har_feats(b)[:, :, 0], st[..., 4:9]], -1), st
        if self.kind == "level":
            ex = ((b["extra"] - self.ex_m) / self.ex_s).clamp(-8, 8)
            return torch.cat([st, ex], -1), st
        return st, st

    def forward(self, b):
        k = self.kind
        if k == "gate":
            st = self.static(b)
            if self.head is None:
                logit = self.const.expand(-1, st.shape[1], -1)
            else:
                logit = self.head(F.dropout(F.silu(self.inp(st)), self.drop, self.training))
            w = torch.softmax(logit.reshape(*st.shape[:2], NH, self.K), -1)
            self.last_w = w
            return (w * b["stat"]).sum(-1)
        x, st = self.skip_in(b)
        out = self.skip(x)
        if k in ("gru", "flatseq", "ms", "flatms"):
            s = self.seq(b)
            if k == "gru":
                z = torch.cat([self.body(s), st], -1)
            elif k == "flatseq":
                z = s.flatten(2)
            else:
                E, B = s.shape[:2]
                z = torch.cat([s[:, :, -8:].flatten(2), s[:, :, -32:].reshape(E, B, 8, 4, 30).mean(3).flatten(2),
                               s.reshape(E, B, 8, 8, 30).mean(3).flatten(2), st], -1)
        elif k in ("patch", "flathour"):
            h = b["hour"] * (torch.exp(-b["a"] / 2) * math.sqrt(24))[..., None, None]
            x2 = torch.stack([h.clamp(-8, 8) / 2, torch.log(h.abs() + 0.02) + 1.0], -1)  # [E, B, D, 24, 2]
            x2 = torch.nan_to_num(x2, 0.0, 0.0, 0.0).reshape(*h.shape[:2], self.days * 4, 12)
            z = torch.cat([self.body(x2), st], -1) if k == "patch" else x2.flatten(2)
        elif k == "harconv":
            z = None if self.head is None else torch.cat([self.har_feats(b).flatten(2), st], -1)
        elif k in ("image", "flatimg"):
            t = b["ten"]
            img = torch.stack([torch.log(self.ten_sq(b) + 0.05) / 2 + 0.5, (t * torch.exp(-b["a"] / 2)[..., None, None] * 12).clamp(-5, 5) / 2], 2)
            img = torch.nan_to_num(img, 0.0, 0.0, 0.0)
            z = torch.cat([self.body(img), st], -1) if k == "image" else img.reshape(*t.shape[:2], 2, 30, 24, 6).mean(-1).flatten(2)
        elif k == "level":
            z = x
        else:
            z = None
        if self.head is not None:
            if hasattr(self, "inp"):
                z = F.dropout(F.silu(self.inp(z)), self.drop, self.training)
                for l1, l2 in self.blocks:
                    z = z + F.dropout(l2(F.silu(l1(norm(z)))), self.drop, self.training)
            out = out + self.head(z)
        return b["anchor"] + 5 * torch.tanh(out / 5)

    def size(self):
        return sum(p.numel() for p in self.parameters()) // self.E


class Pack:
    """Rows of one or several coins on a device, with windows over earlier days."""

    def __init__(self, coins, device, extra=None, stat=None):
        cat = lambda k: np.concatenate([c[k] for c in coins])  # noqa: E731
        self.device = device
        self.n = sum(len(c["days"]) for c in coins)
        first = np.concatenate([np.full(len(c["days"]), o) for c, o in zip(coins, np.cumsum([0] + [len(c["days"]) for c in coins[:-1]]))])
        self.first = first
        self.coin = np.concatenate([np.full(len(c["days"]), i) for i, c in enumerate(coins)])
        self.day = np.concatenate([np.array(c["days"]) for c in coins])
        self.ord = np.array([np.datetime64(d) for d in self.day]).astype("datetime64[D]").astype(np.int64)
        self.np = {k: cat(k) for k in ("static", "a", "y", "anchor", "seq", "hour")}
        if all("ten" in c for c in coins):
            self.np["ten"] = cat("ten")
        if extra is not None:
            self.np["extra"] = extra
        if stat is not None:
            self.np["stat"] = stat
        t = lambda a: torch.tensor(np.asarray(a, "f"), device=device)  # noqa: E731
        self.t = {k: t(v) for k, v in self.np.items()}
        self.t["yk"] = t(np.where(np.isfinite(self.np["y"]), self.np["y"], 1.0))
        self.t["ord"] = torch.tensor(self.ord, device=device)
        self.hor = torch.tensor(HOR, device=device)

    def valid(self, need, days=0):
        """Rows with all inputs: finite static, level, and full windows inside the coin."""
        p = self.np
        pos = np.arange(self.n) - self.first
        ok = np.isfinite(p["static"]).all(1) & np.isfinite(p["a"]) & np.isfinite(p["anchor"]).all(1)
        def back(k, col):
            j = np.maximum(np.arange(self.n) - k + 1, 0)
            return (pos >= k - 1) & np.isfinite(col[j]) & np.isfinite(col)
        if "seq" in need:
            ok &= back(L_SEQ, p["seq"][:, 2])
        if "hour" in need:
            ok &= back(days, p["hour"][:, 0])
        if "ten" in need:
            ok &= back(30, p["ten"][:, 0])
        if "extra" in need:
            ok &= np.isfinite(p["extra"]).all(1)
        if "stat" in need:
            ok &= np.isfinite(p["stat"]).all((1, 2))
        return ok

    def batch(self, idx, need, cutoff, days=0):
        """idx [E, B] global rows. Outcomes that are not complete by `cutoff` are masked."""
        T = self.t
        b = {k: T[k][idx] for k in ("static", "a", "anchor")}
        y = T["y"][idx]
        b["mask"] = (torch.isfinite(y) & (T["ord"][idx][..., None] + self.hor <= cutoff)).float()
        b["y"] = T["yk"][idx]
        if "seq" in need:
            b["seq"] = T["seq"][idx[..., None] - torch.arange(L_SEQ - 1, -1, -1, device=self.device)]
        if "hour" in need:
            b["hour"] = T["hour"][idx[..., None] - torch.arange(days - 1, -1, -1, device=self.device)]
        if "ten" in need:
            b["ten"] = T["ten"][idx[..., None] - torch.arange(29, -1, -1, device=self.device)]
        if "extra" in need:
            b["extra"] = T["extra"][idx]
        if "stat" in need:
            b["stat"] = T["stat"][idx].transpose(-1, -2)  # [E, B, heads, K]
        return b


def qlike(logf, b):
    r = b["y"] * torch.exp(-logf)
    return r - torch.log(r) - 1


def forward_rows(model, pack, rows, cutoff, chunk=512):
    """Log forecasts [n, E, 4] and mean loss [E, 4] for the same rows in every member."""
    model.eval()
    outs, tot, cnt = [], 0, 0
    rows_t = torch.tensor(rows, device=pack.device)
    with torch.no_grad():
        for s in range(0, len(rows), chunk):
            idx = rows_t[s: s + chunk][None].expand(model.E, -1)
            b = pack.batch(idx, model.need, cutoff, getattr(model, "days", 0))
            f = model(b)
            outs.append(f.transpose(0, 1))
            tot = tot + (qlike(f, b) * b["mask"]).sum(1)
            cnt = cnt + b["mask"].sum(1)
    return torch.cat(outs), tot / cnt.clamp(min=1)


def scales(pack, rows, cfg):
    p = pack.np
    sc = {"st_m": p["static"][rows].mean(0), "st_s": p["static"][rows].std(0) + 1e-6, "seq_coef": SEQ_COEF}
    a = p["a"][rows][:, None]
    w = p["seq"][rows] - a * SEQ_COEF
    w[:, 1] *= np.exp(-a[:, 0] / 2)
    sc["seq_m"], sc["seq_s"] = np.nanmean(w, 0), np.nanstd(w, 0) + 1e-6
    if "extra" in p:
        sc["ex_m"], sc["ex_s"] = p["extra"][rows].mean(0), p["extra"][rows].std(0) + 1e-6
    return sc


def ols_init(model, pack, rows, cutoff, weight=None):
    """Least squares of log(outcome) - anchor on the inputs of the linear part."""
    if model.kind == "gate":
        return
    model.eval()
    X, rows_t = [], torch.tensor(rows, device=pack.device)
    with torch.no_grad():
        for s in range(0, len(rows), 1024):
            b = pack.batch(rows_t[s: s + 1024][None].expand(model.E, -1), model.need, cutoff, getattr(model, "days", 0))
            X.append(model.skip_in(b)[0][0].cpu().numpy().astype(float))
    X = np.column_stack([np.ones(len(rows)), np.concatenate(X)])
    y = np.log(pack.np["y"][rows]) - pack.np["anchor"][rows]
    known = np.isfinite(y) & (pack.ord[rows][:, None] + np.array(HOR) <= cutoff)
    W = np.zeros((model.n_skip, NH))
    c = np.zeros(NH)
    for h in range(NH):
        k = known[:, h]
        w = np.ones(k.sum()) if weight is None else weight[k]
        A = X[k] * w[:, None]
        beta = np.linalg.solve(A.T @ X[k] + 1e-4 * np.eye(X.shape[1]), A.T @ y[k, h])
        e = y[k, h] - X[k] @ beta
        c[h] = beta[0] + np.average(e**2, weights=w) / 2
        W[:, h] = beta[1:]
    with torch.no_grad():
        model.skip.w.copy_(torch.tensor(W, dtype=torch.float32)[None].expand(model.E, -1, -1))
        model.skip.b.copy_(torch.tensor(c, dtype=torch.float32)[None, None].expand(model.E, 1, -1))


def fit(cfg, pack, rows, cutoff, seed, E, epochs, watch=None, pred=None, weight=None, state=None, n_extra=0, n_stat=0, watch_cutoff=None):
    """Train up to `epochs` epochs (an int, or per member and head [E, 4] with `pred`).
    With `watch`: relative loss on those later rows after every epoch, per member and
    head; stop when nothing improved for `patience` epochs. With `pred`: forecasts of
    every member and head at its own epoch; zero epochs means the untrained model."""
    dev = pack.device
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    model = Net(cfg, E, pack.np["static"].shape[1], scales(pack, rows, cfg), n_extra, n_stat).to(dev)
    ols_init(model, pack, rows, cutoff, weight)
    if state is not None:
        model.load_state_dict(state)
    days = getattr(model, "days", 0)
    steps, B = cfg.get("steps", 20), cfg.get("batch", 256)
    opt = torch.optim.AdamW(model.parameters(), cfg.get("lr", 5e-4), weight_decay=cfg.get("wd", 0.02))
    _, start = forward_rows(model, pack, rows, cutoff)
    wgt = 1 / start.mean(0).clamp(min=1e-9)
    prob = None if weight is None else torch.tensor(weight / weight.sum(), dtype=torch.float64)
    rows_t = torch.tensor(rows, device=dev)
    out = {"parameters": model.size(), "train_rows": len(rows)}
    if watch is not None:
        cutoff_watch = watch_cutoff
        _, ref = forward_rows(model, pack, watch, cutoff_watch)
        best = torch.ones(E, NH, device=dev)
        best_epoch = torch.zeros(E, NH, dtype=torch.long, device=dev)
        curve = []
    last = epochs if watch is not None else int(np.max(epochs))
    if pred is not None:
        taken, _ = forward_rows(model, pack, pred, 10**9)
        when = torch.tensor(np.asarray(epochs), device=dev)
    lam = cfg.get("penalty", 0.0)
    for epoch in range(1, last + 1):
        model.train()
        for _ in range(steps):
            if prob is None:
                pick = torch.randint(len(rows), (E, B), generator=gen)
            else:
                pick = torch.multinomial(prob, E * B, True, generator=gen).reshape(E, B)
            b = pack.batch(rows_t[pick.to(dev)], model.need, cutoff, days)
            f = model(b)
            per = (qlike(f, b) * b["mask"]).sum(1) / b["mask"].sum(1).clamp(min=1)
            loss = (per * wgt).sum()
            if lam:
                loss = loss + lam * E * NH * (-torch.log(model.last_w * model.K + 1e-9).mean())
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.0 * E)
            opt.step()
        if watch is not None:
            _, score = forward_rows(model, pack, watch, cutoff_watch)
            rel = score / ref
            curve.append(rel.mean(0).cpu().numpy())
            better = rel < best - 1e-4
            best = torch.where(better, rel, best)
            best_epoch = torch.where(better, epoch, best_epoch)
            if epoch - int(best_epoch.max()) >= cfg.get("patience", 8):
                break
        if pred is not None:
            now, _ = forward_rows(model, pack, pred, 10**9)
            taken = torch.where((when == epoch)[None], now, taken)
    if watch is not None:
        out |= {"epochs": best_epoch.cpu().numpy(), "watch": best.cpu().numpy(), "curve": np.array(curve)}
    if pred is not None:
        out["logf"] = taken.cpu().numpy()
    out["model"] = model
    return out


def two_stage(cfg, pack, rows, watch, pred, cutoff, seed, E, weight=None, n_extra=0, n_stat=0):
    """Early stopping on the last 15% of the training time, then a new fit on all of it
    for the number of epochs found, per member and head."""
    t0 = time.time()
    if cfg.get("untrained"):
        ep = np.zeros((E, NH), int)
        first = {"watch": np.ones((E, NH)), "curve": np.zeros((0, NH))}
    else:
        early_cut = int(pack.ord[watch].min()) - 1
        early = rows[pack.ord[rows] < early_cut]
        w1 = None if weight is None else weight[pack.ord[rows] < early_cut]
        first = fit(cfg, pack, early, early_cut, seed, E, cfg.get("max_epochs", 50), watch=watch, weight=w1, n_extra=n_extra, n_stat=n_stat, watch_cutoff=cutoff)
        ep = first["epochs"]
    second = fit(cfg, pack, rows, cutoff, seed + 1, E, ep, pred=pred, weight=weight, n_extra=n_extra, n_stat=n_stat)
    return {"logf": second["logf"], "epochs": ep, "watch": first["watch"], "curve": first["curve"],
            "parameters": second["parameters"], "train_rows": len(rows), "seconds": time.time() - t0, "model": second["model"]}
