"""Round 8, part C: networks joined with statistical models. Writes nets8.pkl: direction z of Bitcoin (or class probabilities) per design and seed. Read ../PLAN.md first."""
import os, sys
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(HERE.parent / "round7/code")]
import numpy as np, pandas as pd, torch, m7, m6, models as M5, engine as e, run6 as r, run7 as q7
from concurrent.futures import ProcessPoolExecutor
H7 = m7.HERE; SEED = 20261224; MEMBERS = 10
STATE = ["RISK.stress", "RISK.stress21", "RISK.credit", "RISK.term", "RATES.dollar", "RATES.two", "RATES.slope", "LIQ.net", "LIQ.global60", "PRICE.b_vol", "PRICE.b_high", "MSCI.m_d200"]
EXPERTS = ["RHYTHM", "RISK", "RATES", "LIQ", "DOLLAR", "PRICE", "NO CHANGE"]
def called(b, m, thr=.5):
    """class of the rule for returns b, m: 0 Bitcoin, 1 shares, 2 bills, -1 no call"""
    d = b - m; need = thr * np.abs(m); c = np.where((d >= need) & (d > 0), 0, np.where((-d >= need) & (d < 0), 1, -1)); c = np.where((b < 0) & (m < 0), 2, c); return np.where(np.isfinite(b + m), c, -1)
class Net(torch.nn.Module):
    """MEMBERS networks side by side: inputs -> tanh layers -> linear"""
    def __init__(s, nin, hid, nout, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed); P = lambda *a, sd: torch.nn.Parameter(torch.randn(MEMBERS, *a, generator=g) * sd); z = [nin, *hid]
        s.W = torch.nn.ParameterList([P(a, b, sd=1 / a ** .5) for a, b in zip(z, z[1:])]); s.B = torch.nn.ParameterList([P(1, b, sd=.1) for b in hid]); s.O, s.o = P(z[-1], nout, sd=.1 / z[-1] ** .5), P(1, nout, sd=0.)
    def features(s, x):
        for W, B in zip(s.W, s.B): x = torch.tanh(x @ W + B)
        return x
    def forward(s, x, drop=0., g=None):
        if drop: x = x * (torch.rand(x.shape, generator=g) > drop) / (1 - drop)
        return s.features(x) @ s.O + s.o
def size(nin, hid, nout): z = [nin, *hid, nout]; return sum(a * b + b for a, b in zip(z, z[1:]))
def fit(X, loss, nin, hid, nout, seed, steps=300, lr=.003, wd=.02, equal=False):
    """X: rows x inputs (float32); loss(output, row numbers) -> scalar per member, summed"""
    net = Net(nin, hid, nout, seed); rng = np.random.default_rng(seed); g = torch.Generator().manual_seed(seed + 1); opt = torch.optim.Adam(net.parameters(), lr)
    if equal:
        with torch.no_grad(): net.O[:] = 0
    for _ in range(steps):
        i = rng.choice(len(X), (MEMBERS, 256)); l = loss(net(torch.from_numpy(X[i]), .2, g), i) + wd * sum((q ** 2).sum() for q in net.parameters() if q.shape[1] > 1); opt.zero_grad(); l.backward(); opt.step()
    return net
def out(net, X): 
    with torch.no_grad(): return net(torch.from_numpy(np.broadcast_to(X, (MEMBERS, *X.shape)).copy()))
def scaler(X):
    n = np.isfinite(X).sum(0); m, s = np.nanmean(X, 0), np.nanstd(X, 0) + 1e-9; use = n >= 500; return lambda q: np.where(use, np.nan_to_num(np.clip((q - m) / s, -4, 4)), 0.).astype("float32")
def ridge(A, v, pen=.3): return np.linalg.solve(A.T @ A + pen * len(A) * np.eye(A.shape[1]), A.T @ v)
def run(kind, s, f="full7.pkl", fz="z7.pkl", fb="waveb.pkl"):
    torch.set_num_threads(1); D = pd.read_pickle(H7 / f)["A"]; p, E, drift = D["btc"]; n = len(p); t0 = r.ix(p, "2019-12-31", "right"); names = [c for g in m7.ALL7 + ["MSCI"] for c in q7.cols(E, g)]; X = E[names].values; V, known, sg = q7.target(p, drift); seed = SEED + 1000 * s
    y, kn = M5.outcomes(p); cls = called(np.expm1(y[:, 0]), np.expm1(y[:, 1])); Ts, w = q7.periods(p, drift); jan = [r.ix(p, f"{a}-01-01") for a in range(2021, 2027)]; days = [t0, *[t + 7 * s for t in jan if t + 7 * s < n]]; nxt = dict(zip(days, [*days[1:], n])); o = np.full((n, 3) if kind == "CLASSIFIER" else n, np.nan); T3 = lambda a: torch.from_numpy(np.asarray(a, "float32"))
    for t in days:
        k = np.flatnonzero((known <= t) & np.isfinite(V)); z = np.arange(t, nxt[t]); W = w(Ts[p.index[t].year])
        if kind == "RESIDUAL":
            A, _, _ = m6.scale(W, k, k[:1]); fitted = A @ ridge(A, V[k]); q = scaler(X[k]); S, U = q(X[k]), T3(V[k] - fitted); net = fit(S, lambda a, i: ((a[..., 0] - U[i]) ** 2).mean(1).sum(), X.shape[1], (16,), 1, seed + t); o[z] = out(net, q(X[z])).mean(0)[:, 0].numpy()
        elif kind == "GATE":
            Z = pd.read_pickle(H7 / fz)["Z"]["btc"]; dol = next(v for a, v in pd.read_pickle(H7 / fb) if a[1] == "dollar" and a[2] == "btc"); G = np.c_[Z["RHYTHM"], Z["RISK"], Z["RATES"], Z["LIQ"], dol, Z["PRICE"], np.zeros(n)]; k = k[k >= r.ix(p, "2015-10-01")]; Q = E[STATE].values; q = scaler(Q[k]); S, U, g = q(Q[k]), T3(V[k]), T3(G[k])
            net = fit(S, lambda a, i: (((torch.softmax(a, -1) * g[i]).sum(-1) - U[i]) ** 2).mean(1).sum(), len(STATE), (8,), 7, seed + t, equal=True); wt = torch.softmax(out(net, q(Q[z])), -1).mean(0).numpy(); o[z] = (wt * G[z]).sum(1)
        elif kind == "THREE COINS":
            rows, tar, B = [], [], None
            for c in ("btc", "eth", "ltc"):
                pc, Ec, _ = D[c]; Y = np.stack([q7.target(pc, drift, h)[0] for h in (30, 60, 90)], 1); K = np.stack([q7.target(pc, drift, h)[1] for h in (30, 60, 90)], 1); j = np.flatnonzero((K[:, 0] <= t) & np.isfinite(Y[:, 0])); rows.append(np.c_[Ec[names].values, W][j]); tar.append(np.where(K[j] <= t, Y[j], np.nan))
            A, Y = np.concatenate(rows), np.concatenate(tar); q = scaler(A); S = q(A); ok = T3(np.isfinite(Y)); U = T3(np.nan_to_num(Y)); net = fit(S, lambda a, i: ((a - U[i]) ** 2 * ok[i]).sum((1, 2)).div(ok[i].sum((1, 2)).clamp(min=1)).sum(), A.shape[1], (32, 16), 3, seed + t); o[z] = out(net, q(np.c_[X, W][z])).mean(0)[:, 0].numpy()
        elif kind == "CLASSIFIER":
            A = np.c_[X, W]; k = k[cls[k] >= 0]; q = scaler(A[k]); S = q(A[k]); L = torch.from_numpy(cls[k].astype("int64")); net = fit(S, lambda a, i: torch.nn.functional.cross_entropy(a.reshape(-1, 3), L[i].reshape(-1)) * MEMBERS, A.shape[1], (16,), 3, seed + t); o[z] = torch.softmax(out(net, q(A[z])), -1).mean(0).numpy()
        elif kind == "FEATURES":
            if t != t0: continue
            q = scaler(X[k]); S, U = q(X[k]), T3(V[k]); net = fit(S, lambda a, i: ((a[..., 0] - U[i]) ** 2).mean(1).sum(), X.shape[1], (16,), 1, seed + t)
            with torch.no_grad(): Fe = net.features(torch.from_numpy(np.broadcast_to(q(X), (MEMBERS, *X.shape)).copy())).numpy()
            for u in range(t0, n, 21):
                kk = np.flatnonzero((known <= u) & np.isfinite(V)); zz = np.arange(u, min(u + 21, n)); Wu = w(Ts[p.index[u].year]); a = []
                for m in range(MEMBERS): A, B, _ = m6.scale(np.c_[Fe[m], Wu], kk, zz); a.append(B @ ridge(A, V[kk]))
                o[zz] = np.mean(a, 0)
    return o
SIZES = {"RESIDUAL": (88, (16,), 1), "GATE": (12, (8,), 7), "THREE COINS": (90, (32, 16), 3), "CLASSIFIER": (90, (16,), 3), "FEATURES": (88, (16,), 1)}
def job(a): return a, run(*a[0], **a[1])
if __name__ == "__main__":
    kw = dict(f=sys.argv[1], fz=sys.argv[2], fb=sys.argv[3]) if len(sys.argv) > 3 else {}; dest = sys.argv[4] if len(sys.argv) > 4 else "nets8.pkl"
    J = [((k, s), kw) for k in SIZES for s in range(9)]
    with ProcessPoolExecutor(12) as ex: O = {a[0]: v for a, v in ex.map(job, J)}
    pd.to_pickle(O, HERE / dest); print("done", len(O), {k: size(*v) for k, v in SIZES.items()}, "nan after start", {k: int(np.isnan(O[k, 0][2110:]).sum()) for k in SIZES})
