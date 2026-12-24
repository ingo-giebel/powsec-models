"""Part B, networks trained once until 2019 and kept in training by fixed rules. Usage: net7.py <inputs.pkl> <out.pkl>"""
import os, sys
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "2"
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, torch, m7, m6, models as M5, engine as e, run6 as r
from concurrent.futures import ProcessPoolExecutor
START, SEED = "2019-12-31", 20261224; HZ = (30, 60, 90)
def table(D, coins):
    """stacked rows of the coins: inputs, six targets, day on which each is known, day, economic columns"""
    X, Y, K, T, C, R = [], [], [], [], [], []; names = [c for g in m7.ALL7 + ["MSCI"] for c in D["btc"][1] if c.split(".")[0] == g]
    for i, c in enumerate(coins):
        p, E, drift = D[c]; n = len(p); y, k = np.full((n, 6), np.nan), np.full((n, 6), 10 ** 9); base = np.full(n, np.nan)
        y30, k30 = M5.outcomes(p)
        for t in range(300, n): base[t] = y30[k30 <= t, 1].mean()
        for j, h in enumerate(HZ):
            o, kn = M5.outcomes(p, h); sg = m6.swing(p) * (h / 30) ** .5; y[:, j] = np.clip((o[:, 0] - drift * h / 30) / sg[:, 0], -3, 3); y[:, 3 + j] = np.clip((o[:, 1] - base * h / 30) / sg[:, 1], -3, 3); k[:, j] = k[:, 3 + j] = kn
        ret = p[["BTC", "MSCI", "TBILL"]].pct_change().shift(-2).values                                                       # decision at t, trade at the close of t+1, return of the day after
        X.append(E[names].values); Y.append(y); K.append(k); T.append(np.arange(n)); C.append(np.full(n, i)); R.append(ret)
    return names, *(np.concatenate(q) for q in (X, Y, K, T, C, R))
class Net(torch.nn.Module):
    """E members side by side; shapes: mlp (hidden sizes) or gru"""
    def __init__(s, E, nin, hid, nout, seed, gru=False):
        super().__init__(); g = torch.Generator().manual_seed(seed); s.gru, s.hid = gru, hid; P = lambda *a, sd: torch.nn.Parameter(torch.randn(E, *a, generator=g) * sd)
        if gru: h = hid[0]; s.Wx, s.Wh, s.b = P(nin, 3 * h, sd=.5 / nin ** .5), P(h, 3 * h, sd=.5 / h ** .5), P(1, 3 * h, sd=0.); s.O, s.o = P(h, nout, sd=.1 / h ** .5), P(1, nout, sd=0.)
        else:
            z = [nin, *hid]; s.W = torch.nn.ParameterList([P(a, b, sd=1 / a ** .5) for a, b in zip(z, z[1:])]); s.B = torch.nn.ParameterList([P(1, b, sd=.1) for b in hid]); s.O, s.o = P(z[-1], nout, sd=.1 / z[-1] ** .5), P(1, nout, sd=0.)
    def forward(s, x, drop=0., g=None):                              # x: E x B x in, or E x B x weeks x in
        if drop: m = (torch.rand(x.shape[0], x.shape[1], *([1] if s.gru else []), x.shape[-1], generator=g) > drop) / (1 - drop); x = x * m
        if s.gru:
            h = torch.zeros(x.shape[0], x.shape[1], s.hid[0]); H = s.hid[0]
            for w in range(x.shape[2]):
                a = x[:, :, w] @ s.Wx + s.b; q = h @ s.Wh; z, u = torch.sigmoid(a[..., :H] + q[..., :H]), torch.sigmoid(a[..., H:2 * H] + q[..., H:2 * H]); c = torch.tanh(a[..., 2 * H:] + (u * h) @ s.Wh[:, :, 2 * H:]); h = (1 - z) * h + z * c
        else:
            h = x
            for W, B in zip(s.W, s.B): h = torch.tanh(h @ W + B)
        return h @ s.O + s.o
def scaler(X, rows): 
    n = np.isfinite(X[rows]).sum(0); m, s = np.nanmean(X[rows], 0), np.nanstd(X[rows], 0) + 1e-9; use = n >= 500; return lambda q: np.where(use, np.nan_to_num(np.clip((q - m) / s, -4, 4)), 0.).astype("float32"), use
def run(D, coin, mode, hid=(16,), gru=False, pooled=False, money=False, E=20, wd=.02, seed=SEED, off=0):
    coins = ["btc", "eth", "ltc"] if pooled else [coin]; names, X, Y, K, T, C, R = table(D, coins); me = np.flatnonzero(C == coins.index(coin)); n = len(me); p = D[coin][0]; t0 = r.ix(p, START, "right"); E = 10 if gru else E
    eco = np.array([c.split(".")[0] in m7.ECO7 for c in names]); out = np.full((n, 3 if money else 6), np.nan); cost = torch.tensor(e.COST, dtype=torch.float32); Yt, Kt = torch.tensor(np.nan_to_num(Y), dtype=torch.float32), K; fin = np.isfinite(Y); Rt = torch.tensor(np.nan_to_num(R), dtype=torch.float32); torch.set_num_threads(2)
    lag = np.arange(25, -1, -1) * 5; first = {c: np.flatnonzero(C == c)[0] for c in set(C)}
    def rows_in(S, idx): return S[idx] if not gru else S[np.maximum(idx[..., None] - lag, np.array([first[c] for c in range(len(coins))])[C[idx]][..., None])]
    def ready(t): return np.flatnonzero((K[:, 0] <= t) & fin[:, 0]) if not money else np.flatnonzero((T + 2 <= t) & np.isfinite(R).all(1) & (T >= 260))
    def fit(net, S, t, steps, lr, draw, anchor=None):
        rng = np.random.default_rng([seed, t]); g = torch.Generator().manual_seed(seed + t); opt = torch.optim.Adam(net.parameters(), lr)
        for _ in range(steps):
            idx = draw(rng); x = torch.from_numpy(rows_in(S, idx)); o = net(x, .2, g)
            if money:
                w = torch.softmax(o, -1); gr = 1 + (w * Rt[idx]).sum(-1); d = (w[:, 1:] - w[:, :-1]).abs() @ cost; same = torch.from_numpy((np.diff(T[idx], axis=1) == 1).astype("float32")); loss = (-torch.log(gr).mean(1) * 252 + (d * same).mean(1) * 252).sum()
            else: m = torch.from_numpy((fin[idx] & (K[idx] <= t)).astype("float32")); loss = (((o - Yt[idx]) ** 2 * m).sum((1, 2)) / m.sum((1, 2)).clamp(min=1)).sum()
            loss = loss + wd * sum((q ** 2).sum() for k, q in net.named_parameters() if q.shape[1] > 1)
            if anchor is not None: loss = loss + .01 * sum(((q - a) ** 2).sum() for q, a in zip(net.parameters(), anchor))
            opt.zero_grad(); loss.backward(); opt.step()
    def draws(kind, t, S):
        k = ready(t)
        if money:
            L = 252; last = k[T[k] >= T[k].max() - L + 1]; early = k[(T[k] <= T[k].max() - 2 * L + 1)]
            if kind == "all": return lambda rng: np.stack([np.concatenate([s + np.arange(L) for s in rng.choice(early, 2)]) for _ in range(E)])
            return lambda rng: np.stack([np.concatenate([rng.choice(early) + np.arange(L), last[:L]]) for _ in range(E)])
        if kind == "all": return lambda rng: rng.choice(k, (E, 256))
        if kind == "recent": m = np.sort(np.unique(T[k]))[-252:][0]; a, b = k[T[k] >= m], k[T[k] < m]; return lambda rng: np.c_[rng.choice(a, (E, 128)), rng.choice(b, (E, 128))]
        now = S[np.flatnonzero((T > t - 21) & (T <= t))][:, eco].mean(0); d = ((S[k][:, eco] - now) ** 2).sum(1); near = k[np.argsort(d, kind="stable")[:max(100, len(k) // 10)]]; return lambda rng: rng.choice(near, (E, 256))
    def start(t):
        sc, use = scaler(X, T <= t); S = sc(X); net = Net(E, X.shape[1], hid, 3 if money else 6, seed, gru); first_w = net.Wx if gru else net.W[0]
        with torch.no_grad(): first_w[:, torch.from_numpy(~use)] = 0
        fit(net, S, t, 300, .003, draws("all", t, S)); return net, S
    net, S = start(t0); anchor = [q.detach().clone() for q in net.parameters()]
    days = [t0, *range(t0 + (off or 21), n, 21)]; before = dict(zip(days[1:], days))
    for t in days:
        if t > t0:
            if mode == "scratch":
                if p.index[t].year != p.index[before[t]].year: net, S = start(t)
            elif mode != "frozen": S = scaler(X, T <= t)[0](X); fit(net, S, t, 20, .0005, draws("recent" if mode == "keeps" else "similar", t, S), anchor)
        z = np.arange(t, min([d for d in days if d > t] or [n]))
        with torch.no_grad(): o = net(torch.from_numpy(rows_in(S, np.broadcast_to(me[z], (E, len(z))))))
        out[z] = (torch.softmax(o, -1) if money else o).mean(0).numpy()
    return out
JOBS = [("NET frozen", dict(mode="frozen")), ("NET keeps learning", dict(mode="keeps")), ("NET similar times", dict(mode="similar")), ("NET from scratch", dict(mode="scratch")), ("NET 64+32", dict(mode="keeps", hid=(64, 32))), ("NET 4 units", dict(mode="keeps", hid=(4,))), ("NET recurrent", dict(mode="keeps", gru=True)), ("NET three coins", dict(mode="keeps", pooled=True)), ("MONEY NET", dict(mode="keeps", money=True))]
def job(a): f, c, n, k = a; return (c, n), run(pd.read_pickle(f)["A"], c, **k)
if __name__ == "__main__":
    J = [(str(m7.HERE / sys.argv[1]), c, n, k) for n, k in JOBS[::-1] for c in ("btc", "eth", "ltc")]
    with ProcessPoolExecutor(7) as ex: O = dict(ex.map(job, J))
    pd.to_pickle(O, m7.HERE / sys.argv[2]); print("done", len(O), "nan", {k: int(np.isnan(v[:, 0]).sum()) for k, v in O.items() if k[0] == "btc"})
