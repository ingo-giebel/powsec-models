"""Round 12: ten ways to learn. Every function gets cases (weekly rows of X, outcomes y, decade of each case) and returns a function that maps inputs to log odds. Memory models get windows of 52 weeks."""
from data12 import *
import torch
from scipy.optimize import minimize
torch.set_num_threads(1); WEEKS, M = 52, 4; SEED = 20261225
expit = lambda x: 1 / (1 + np.exp(-np.clip(x, -30, 30))); logit = lambda q: np.log(np.clip(q, 1e-5, 1 - 1e-5) / (1 - np.clip(q, 1e-5, 1 - 1e-5))); T_ = lambda a: torch.from_numpy(np.asarray(a, "float32")); bce = torch.nn.functional.binary_cross_entropy_with_logits
def logistic(A, y, pen=.01):
    A = np.c_[A, np.ones(len(A))]; w = np.r_[np.full(A.shape[1] - 1, pen), 0]
    def f(b): z = A @ b; return float((np.logaddexp(0, z) - y * z).mean() + .5 * (w * b * b).sum()), A.T @ (expit(z) - y) / len(y) + w * b
    return minimize(f, np.zeros(A.shape[1]), jac=True, method="L-BFGS-B").x
def params(sizes, g):
    """M networks side by side"""
    return [[(torch.randn(M, a, b, generator=g) / a ** .5 * (1 if b > 1 else .1)).requires_grad_(), torch.zeros(M, 1, b).requires_grad_()] for a, b in zip(sizes, sizes[1:])]
def run(P, x, masks=None):
    for i, (W, b) in enumerate(P):
        x = x @ (W if masks is None else W * masks[i]) + b
        if i < len(P) - 1: x = torch.tanh(x)
    return x[..., 0]
SPLIT = {}
def split(year, week, r_):
    """for each of the four members other blocks of two years to stop on; cases whose outcome window touches the border are left out"""
    b = year // 2; SPLIT["parts"] = []
    for a in range(M): k = (r_ * M + a) % 6; h = b % 6 == k; near = (np.interp(week + 13, *SPLIT["clock"]) // 2).astype(int) % 6 == k; SPLIT["parts"].append((np.flatnonzero(~h & ~near), np.flatnonzero(h & near)))
def draw(rng, n, size=512): return np.stack([a[rng.integers(0, len(a), size)] for a, _ in SPLIT["parts"]])
def stop_set(rng, size=6000): return np.stack([b[rng.integers(0, len(b), size)] for _, b in SPLIT["parts"]])
class Best:
    """keeps for every member the weights with the lowest error on its own held-out blocks"""
    def __init__(s, P): s.P, s.low, s.keep, s.at = P, np.full(M, 9.), [q.detach().clone() for q in P], np.zeros(M, int)
    def look(s, e, i):
        for a in range(M):
            if e[a] < s.low[a] - 1e-5: s.low[a], s.at[a] = e[a], i; [k[a].copy_(q.detach()[a]) for k, q in zip(s.keep, s.P)]
    def back(s):
        with torch.no_grad(): [q.copy_(k) for q, k in zip(s.P, s.keep)]
def freeze(P, masks=None): return [(W.detach().numpy() * (1 if masks is None else masks[i].numpy()), b.detach().numpy()) for i, (W, b) in enumerate(P)]
def predict(P):
    def f(x):
        h = np.broadcast_to(x, (M, *x.shape))
        for i, (W, b) in enumerate(P): h = h @ W + b; h = np.tanh(h) if i < len(P) - 1 else h
        return logit(expit(h[..., 0]).mean(0))
    return f
def dense(X, y, dec, seed, start=None, dro=False, steps=2000, sizes=(27, 24, 12, 1), lr=.002):
    rng, g = np.random.default_rng(seed), torch.Generator().manual_seed(seed); P = params(sizes, g) if start is None else [[T_(W).requires_grad_(), T_(b).requires_grad_()] for W, b in start]; Xt, yt = T_(X), T_(y); begin(P, y, start is None); opt = torch.optim.Adam([q for l in P for q in l], lr); best = Best([q for l in P for q in l]); hs = stop_set(rng); D_, di = np.unique(dec, return_inverse=True); q = np.ones(len(D_)) / len(D_); dt = torch.from_numpy(di)
    for i in range(steps):
        if i == int(.7 * steps): opt.param_groups[0]["lr"] = lr / 3
        j = draw(rng, len(X)); l = bce(run(P, Xt[j]), yt[j], reduction="none")
        if dro:          # exponentiated weights on the decades with the highest loss compared with a constant forecast
            with torch.no_grad(): e = np.array([float(l[dt[j] == k].mean()) - H0[k] if (dt[j] == k).any() else 0. for k in range(len(D_))]); q = q * np.exp(.05 * e); q /= q.sum()
            share = np.bincount(di, minlength=len(D_)) / len(di); l = l * T_(q / share)[dt[j]]
        loss = l.mean() * M + 1e-4 * sum((W ** 2).sum() for W, _ in P); opt.zero_grad(); loss.backward(); opt.step()
        if i % 50 == 49:
            with torch.no_grad(): best.look(bce(run(P, Xt[hs]), yt[hs], reduction="none").mean(1).numpy(), i)
    best.back(); dense.info = dict(stopped=best.at.tolist()); return freeze(P)
def begin(P, y, new=True):
    """start at the usual frequency"""
    if new:
        with torch.no_grad(): P[-1][1].fill_(float(logit(np.mean(y)))); P[-1][0].mul_(.3)
H0 = {}
def worst_decade(X, y, dec, seed):
    for k, d in enumerate(np.unique(dec)): m = np.clip(y[dec == d].mean(), .01, .99); H0[k] = float(-(m * np.log(m) + (1 - m) * np.log(1 - m)))
    return dense(X, y, dec, seed, dro=True)
def rewiring(X, y, dec, seed, sizes=(27, 96, 48, 1), density=.1, steps=3000, lr=.003):
    """dynamic sparse training: cut the weakest connections, grow new ones where the gradient is largest"""
    rng, g = np.random.default_rng(seed), torch.Generator().manual_seed(seed); P = params(sizes, g); masks = [(torch.rand(W.shape, generator=g) < (density if W.shape[-1] > 1 else .5)).float() for W, _ in P]
    with torch.no_grad():
        for (W, _), m in zip(P, masks): W.mul_((1 / m.mean()) ** .5)
    Xt, yt = T_(X), T_(y); begin(P, y); hs = stop_set(rng); opt = torch.optim.Adam([q for l in P for q in l], lr); best = Best([*[q for l in P for q in l], *masks]); log = [int(sum(m.sum() for m in masks) / M)]; first = [m.clone() for m in masks]; moved = 0
    for i in range(steps):
        if i == int(.75 * steps): opt.param_groups[0]["lr"] = lr / 3
        j = draw(rng, len(X)); full = [[(W * m).detach().requires_grad_(), b] for (W, b), m in zip(P, masks)] if i % 100 == 99 and i < .75 * steps else None
        if full:
            bce(run(full, Xt[j]), yt[j]).backward()
            with torch.no_grad():
                for (W, b), (F, _), m, st in zip(P, full, masks, range(len(P))):
                    for a in range(M):
                        on = m[a].bool(); k = int(.3 * (1 - i / steps) * on.sum())
                        if not k: continue
                        cut = torch.where(on, W[a].abs(), torch.inf).flatten().topk(k, largest=False).indices; m[a].view(-1)[cut] = 0; grow = torch.where(m[a].bool(), -torch.inf, F.grad[a].abs()).flatten().topk(k).indices; m[a].view(-1)[grow] = 1; W[a].view(-1)[grow] = 0.; moved += k / M
            opt.zero_grad()
        loss = bce(run(P, Xt[j], masks), yt[j]) * M + 1e-4 * sum(((W * m) ** 2).sum() for (W, _), m in zip(P, masks)); opt.zero_grad(); loss.backward(); opt.step()
        if i % 50 == 49:
            with torch.no_grad(): best.look(bce(run(P, Xt[hs], masks), yt[hs], reduction="none").mean(1).numpy(), i)
    best.back(); rewiring.info = dict(stopped=best.at.tolist(), connections=log[0], possible=int(sum(m[0].numel() for m in masks)), rewired=round(moved), kept=float(np.mean([(a * b).sum() / a.sum() for a, b in zip(first, masks)])), before=[m[0].numpy().astype("int8").tolist() for m in first], after=[m[0].numpy().astype("int8").tolist() for m in masks], inputs=[float((masks[0][0][i].sum())) for i in range(sizes[0])])
    return freeze(P, masks)
def growing(X, y, dec, seed, most=24, lr=.004):
    """one hidden layer that starts with 2 units; a new unit takes over the direction in which the error falls fastest; units without use are removed. Stops on the held-out blocks"""
    out, hist, Xall, yall = [], [], T_(X), T_(y)
    for a in range(M):
        rng, g = np.random.default_rng(seed + a), torch.Generator().manual_seed(seed + a); ia, ib = SPLIT["parts"][a]; Xa, ya, Xb, yb = Xall[ia], yall[ia], Xall[ib], yall[ib]; W, V, b, c = torch.randn(27, 2, generator=g) / 27 ** .5, torch.randn(2, generator=g) * .1, torch.zeros(2), torch.full((1,), float(logit(np.mean(y)))); best, stay, keep, sizes = 9., 0, None, []
        while W.shape[1] <= most and stay < 3:
            Q = [q.clone().requires_grad_() for q in (W, V, b, c)]; opt = torch.optim.Adam(Q, lr); f = lambda x: torch.tanh(x @ Q[0] + Q[2]) @ Q[1] + Q[3]
            for _ in range(250): j = rng.integers(0, len(Xa), 1024); l = bce(f(Xa[j]), ya[j]) + 1e-4 * (Q[0] ** 2).sum(); opt.zero_grad(); l.backward(); opt.step()
            W, V, b, c = (q.detach() for q in Q)
            with torch.no_grad():
                h = torch.tanh(Xa[::7] @ W + b); use = h.std(0) * V.abs(); ok = use > .02 * use.max()
                if ok.sum() >= 2: W, V, b = W[:, ok], V[ok], b[ok]
                v = float(bce(torch.tanh(Xb @ W + b) @ V + c, yb)); sizes.append(int(W.shape[1]))
                if v < best - 2e-4: best, stay, keep = v, 0, [q.clone() for q in (W, V, b, c)]
                else: stay += 1
                j = rng.integers(0, len(Xa), 8192); rest = ya[j] - torch.sigmoid(torch.tanh(Xa[j] @ W + b) @ V + c); cand = torch.randn(27, 200, generator=g) / 27 ** .5 * 1.5; cb = torch.randn(200, generator=g) * .5; hc = torch.tanh(Xa[j] @ cand + cb); s = ((hc - hc.mean(0)) * rest[:, None]).mean(0) / (hc.std(0) + 1e-6); k = int(s.abs().argmax()); W, V, b = torch.cat([W, cand[:, k:k + 1]], 1), torch.cat([V, torch.zeros(1)]), torch.cat([b, cb[k:k + 1]])
        out.append([q.numpy() for q in keep]); hist.append(sizes)
    growing.info = dict(sizes=hist, final=[o[0].shape[1] for o in out]); return out
def growing_predict(P): return lambda x: logit(np.mean([expit(np.tanh(x @ W + b) @ V + c) for W, V, b, c in P], 0))
class Memory(torch.nn.Module):
    def __init__(s, seed, hid=16): torch.manual_seed(seed); super().__init__(); s.g = torch.nn.GRU(27, hid, batch_first=True); s.o = torch.nn.Linear(hid, 1)
    def forward(s, x): return s.o(torch.tanh(s.g(x)[0][:, -1]))[:, 0]
def memory(windows, n, y, dec, seed, steps=1200):
    out = []
    for a in range(M):
        net = Memory(seed + a); rng = np.random.default_rng(seed + a); ia, ib = SPLIT["parts"][a]; hs = ib[rng.integers(0, len(ib), 3000)]; wh, yh = T_(windows(hs)), T_(y[hs]); low, keep = 9., None; torch.nn.init.constant_(net.o.bias, float(logit(np.mean(y)))); opt = torch.optim.Adam(net.parameters(), .003)
        for i in range(steps):
            if i == 850: opt.param_groups[0]["lr"] = .001
            j = ia[rng.integers(0, len(ia), 256)]; l = bce(net(T_(windows(j))), T_(y[j])) + 1e-4 * sum((q ** 2).sum() for q in net.parameters()); opt.zero_grad(); l.backward(); opt.step()
            if i % 50 == 49:
                with torch.no_grad(): v = float(bce(net(wh), yh))
                if v < low: low, keep = v, {k: q.clone() for k, q in net.state_dict().items()}
                elif i > 400 and v > low + .05: break
        net.load_state_dict(keep); out.append(net)
    return out
def memory_predict(P):
    @torch.no_grad()
    def f(w): return logit(np.mean([torch.sigmoid(net(T_(w))).numpy() for net in P], 0))
    return f
class Reservoir:
    """300 leaky units with random fixed connections; reads the whole history of a series week by week"""
    def __init__(s, seed, n=300, leak=.15, radius=.9): g = np.random.default_rng(seed); s.A = g.normal(0, 1, (n, n)) * (g.random((n, n)) < .05); s.A *= radius / np.abs(np.linalg.eigvals(s.A)).max(); s.B = g.uniform(-.5, .5, (27, n)); s.c = g.uniform(-.3, .3, n); s.leak = leak
    def states(s, X):
        """X: series x weeks x 27 -> series x weeks x n"""
        h = np.zeros((len(X), len(s.A)), "float32"); out = np.empty((*X.shape[:2], len(s.A)), "float32")
        for t in range(X.shape[1]): h = (1 - s.leak) * h + s.leak * np.tanh(h @ s.A.T + X[:, t] @ s.B + s.c); out[:, t] = h
        return out

# ---------------------------------------------------------------- networks that are bred, that never stop learning, that follow the graph of the market
HMAX = 16; S_ = 27 + 1 + HMAX + 1
def play(W, X):
    """W: genomes x S x (H+1), X: series x weeks x 27 -> log odds, genomes x series x weeks. Two passes a week, so that an input reaches the output in the same week; loops carry memory"""
    G, N, L = len(W), X.shape[0], X.shape[1]; h = torch.zeros(G, N, HMAX + 1); out = torch.empty(G, N, L); one = torch.ones(G, N, 1)
    for t in range(L):
        x = X[:, t].expand(G, N, 27)
        for _ in range(2): z = torch.cat([x, one, h], -1) @ W; h = torch.cat([torch.tanh(z[..., :HMAX]), torch.tanh(z[..., HMAX:] / 4)], -1)
        out[..., t] = z[..., HMAX]
    return out
def evolution(X, y, dec, seed, pop=120, gens=60, price=.0004):
    """X: series x weeks x 27, y: series x weeks (nan: unknown), dec: decade of each week"""
    rng = np.random.default_rng(seed); W, K = np.zeros((pop, S_, HMAX + 1), "float32"), np.zeros((pop, S_, HMAX + 1), bool)
    for a in range(pop):
        for i in rng.choice(27, 4, replace=False): K[a, i, HMAX] = True; W[a, i, HMAX] = rng.normal(0, .5)
        K[a, 27, HMAX] = True; W[a, 27, HMAX] = logit(np.nanmean(y))
    Xt = T_(np.nan_to_num(X)); ok = np.isfinite(y); D_ = [d for d in np.unique(dec) if ok[:, dec == d].any()]; hist = []; best = None
    def fitness(W, K, ser):
        with torch.no_grad(): z = play(T_(W * K), Xt[ser])
        yy, m = T_(np.nan_to_num(y[ser])), T_(ok[ser]); l = bce(z, yy.expand_as(z), reduction="none") * m; f = np.mean([(l[:, :, dec == d].sum((1, 2)) / m[:, dec == d].sum().clamp(min=1)).numpy() for d in D_], 0); return f + price * K.sum((1, 2))
    for g in range(gens):
        ser = np.r_[0, rng.choice(np.arange(1, len(X)), 11, replace=False)]; f = np.nan_to_num(fitness(W, K, ser), nan=9.); o = np.argsort(f); hist.append((float(f[o[0]]), int(K[o[0]].sum()), int(K[o[0]][:, :HMAX].any(0).sum())))
        if g == gens - 1: W, K = W[o[:12]], K[o[:12]]; break
        nW, nK = [W[a].copy() for a in o[:10]], [K[a].copy() for a in o[:10]]
        while len(nW) < pop:
            a, b = (o[min(rng.integers(0, pop // 2, 3))] for _ in range(2)); w, k = W[a].copy(), K[a].copy()
            if rng.random() < .5: c = (rng.random(k.shape) < .3) & K[b] & k; w[c] = W[b][c]
            if rng.random() < .85: c = k & (rng.random(k.shape) < .5); w[c] += rng.normal(0, .25, c.sum())
            live = [h for h in range(HMAX) if k[:, h].any()]
            if rng.random() < .35: j = rng.choice([*live, HMAX]); i = rng.choice([*range(28), *[28 + h for h in live]]); k[i, j] = True; w[i, j] = rng.normal(0, .5)
            if rng.random() < .2 and k.sum() > 3: i, j = (lambda q: q[rng.integers(len(q))])(np.argwhere(k)); k[i, j] = (i, j) == (27, HMAX)
            if rng.random() < .2 and len(live) < HMAX: h = next(q for q in range(HMAX) if q not in live); i, j = (lambda q: q[rng.integers(len(q))])(np.argwhere(k)); k[i, h] = k[28 + h, j] = True; w[i, h], w[28 + h, j] = 1., w[i, j]; k[i, j] = (i, j) == (27, HMAX)
            if rng.random() < .05 and live: h = rng.choice(live); k[:, h] = False; k[28 + h, :] = False
            nW.append(w); nK.append(k)
        W, K = np.stack(nW), np.stack(nK)
    f = fitness(W, K, np.arange(len(X))); o = np.argsort(f)[:M]; W, K = W[o] * K[o], K[o]
    with torch.no_grad(): z = play(T_(W), Xt).numpy()
    m = ok; cal = [logistic(z[a][m][:, None], y[m], .0) for a in range(M)]; evolution.info = dict(history=hist, connections=[int(k.sum()) for k in K], neurons=[int(k[:, :HMAX].any(0).sum()) for k in K], loops=[int(k[28:28 + HMAX, :HMAX].sum()) for k in K], best=[[int(i), int(j), round(float(W[0][i, j]), 3)] for i, j in np.argwhere(K[0])]); return W, cal
def evolution_predict(P):
    W, cal = P
    def f(X):
        with torch.no_grad(): z = play(T_(W), T_(np.nan_to_num(X))).numpy()
        return logit(np.mean([expit(cal[a][0] * z[a] + cal[a][1]) for a in range(M)], 0))
    return f
def plastic(X, y, wait, first, seed, all_series, steps=4, rate=.002, lr=.001):
    """one long life: X: series x weeks x 27; from week `first` on a forecast every week, then learning from outcomes that are `wait` weeks old. The least useful units are replaced"""
    rng, g = np.random.default_rng(seed), torch.Generator().manual_seed(seed); P = params((27, 48, 24, 1), g); opt = torch.optim.Adam([q for l in P for q in l], lr); N, L = y.shape; Xt, yt = T_(np.nan_to_num(X)), T_(np.nan_to_num(y)); good = np.isfinite(y) & np.isfinite(X).all(-1); good[~all_series] = False; out = np.full((N, L), np.nan); use = [torch.zeros(M, 48), torch.zeros(M, 24)]; age = [torch.zeros(M, 48), torch.zeros(M, 24)]; owed = [0., 0.]; born = 0; cum = np.concatenate([np.argwhere(good[:, t]) .ravel() * 0 + t for t in range(L)]); ser = np.concatenate([np.argwhere(good[:, t]).ravel() for t in range(L)]); start = np.r_[0, np.cumsum(good.sum(0))]
    for t in range(L):
        if t >= first:
            with torch.no_grad(): out[:, t] = logit(torch.sigmoid(run(P, Xt[:, t].expand(M, N, 27))).mean(0).numpy())
        k = t - wait
        if k < 52 or start[k + 1] < 500: continue
        for _ in range(steps):
            a = np.concatenate([rng.integers(start[max(0, k - 52)], start[k + 1], (M, 96)), rng.integers(0, start[k + 1], (M, 160))], 1); x, h = Xt[ser[a], cum[a]], []; z = x
            for i, (W, b) in enumerate(P):
                z = z @ W + b
                if i < 2: z = torch.tanh(z); h.append(z.detach())
            loss = bce(z[..., 0], yt[ser[a], cum[a]]) * M + 1e-4 * sum((W ** 2).sum() for W, _ in P); opt.zero_grad(); loss.backward(); opt.step()
            with torch.no_grad():
                for l in (0, 1):
                    use[l] = .99 * use[l] + .01 * h[l].abs().mean(1) * P[l + 1][0].abs().sum(-1); age[l] += 1; owed[l] += rate * use[l].shape[1]
                    if owed[l] >= 1:
                        owed[l] -= 1; u = torch.where(age[l] > 400, use[l], torch.inf); q = u.argmin(1)
                        for a_ in range(M):
                            if torch.isfinite(u[a_, q[a_]]): c = int(q[a_]); P[l][0][a_, :, c] = torch.randn(P[l][0].shape[1], generator=g) / P[l][0].shape[1] ** .5; P[l][1][a_, 0, c] = 0; P[l + 1][0][a_, c] = 0; use[l][a_, c] = use[l][a_].median(); age[l][a_, c] = 0; born += 1
                                
    plastic.info = dict(replaced=born / M, units=72); return out
def neighbours(R, t, k=8):
    """connections of the week: the k strongest correlations of the last 252 sessions with the industries"""
    a = R[:, t - 251:t + 1]; ok = np.isfinite(a).all(1); a = np.nan_to_num(a); a = a - a.mean(1, keepdims=True); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-12; c = a @ a[:50].T; c[:, ~ok[:50]] = -9; c[np.arange(50), np.arange(50)] = -9; i = np.argsort(-c, 1)[:, :k]; A = np.zeros_like(c); w = np.exp(4 * np.take_along_axis(c, i, 1)); np.put_along_axis(A, i, w / w.sum(1, keepdims=True), 1); A[~ok] = 0; return A.astype("float32")
def graph_run(P, x, A):
    W1, V1, b1, W2, V2, b2, o, c = P; n = lambda h: A @ h[..., :50, :]; h = torch.tanh(x @ W1 + n(x) @ V1 + b1); h = torch.tanh(h @ W2 + n(h) @ V2 + b2); return (h @ o + c)[..., 0]
def graph(X, A, y, seed, steps=2500):
    """X: weeks x 50 x 27, A: weeks x 50 x 50"""
    rng, g = np.random.default_rng(seed), torch.Generator().manual_seed(seed); r_ = lambda a, b, s=1.: (torch.randn(M, 1, a, b, generator=g) / a ** .5 * s).requires_grad_(); z_ = lambda b: torch.zeros(M, 1, 1, b).requires_grad_(); P = [r_(27, 24), r_(27, 24), z_(24), r_(24, 12), r_(24, 12), z_(12), r_(12, 1, .1), z_(1)]; Xt, At, ok = T_(np.nan_to_num(X)), T_(A), T_(np.isfinite(y) & np.isfinite(X).all(-1)); yt = T_(np.nan_to_num(y)); hs = stop_set(rng, 150); best = Best(P); opt = torch.optim.Adam(P, .002)
    with torch.no_grad(): P[-1].fill_(float(logit(np.nanmean(y)))); P[-2].mul_(.3)
    for i in range(steps):
        if i == 1750: opt.param_groups[0]["lr"] = .0007
        j = draw(rng, len(X), 12); l = bce(graph_run(P, Xt[j], At[j]), yt[j], reduction="none") * ok[j]; loss = l.sum() / ok[j].sum() * M + 1e-4 * sum((q ** 2).sum() for q in P); opt.zero_grad(); loss.backward(); opt.step()
        if i % 50 == 49:
            with torch.no_grad(): e = bce(graph_run(P, Xt[hs], At[hs]), yt[hs], reduction="none") * ok[hs]; best.look((e.sum((1, 2)) / ok[hs].sum((1, 2))).numpy(), i)
    best.back(); graph.info = dict(stopped=best.at.tolist()); return [q.detach() for q in P]
def graph_predict(P):
    @torch.no_grad()
    def f(X, A): return logit(torch.sigmoid(graph_run(P, T_(np.nan_to_num(X)), T_(A))).mean(0).numpy())
    return f
