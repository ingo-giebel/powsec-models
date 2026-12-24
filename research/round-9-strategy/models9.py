"""Round 9, part B: a network that learns on 90 markets how rises end, and pools of experts whose weights are the information they gave. Read ../PLAN.md first.
Usage: models9.py            -> models9.pkl (nine runs)
       models9.py cut        -> models9cut.pkl (all files end on 2022-12-30, first run only)"""
import os, sys, json
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; PSM = HERE.parent; sys.path[:0] = [str(PSM / "round8/code"), str(PSM / "round7/code")]
import numpy as np, pandas as pd, torch, nets8, m7, m6, models as M5, run6 as r, run7 as q7
from scipy.special import ndtr
from concurrent.futures import ProcessPoolExecutor
nets8.MEMBERS = 5; H7 = m7.HERE; EDGES = np.array([-2., -1., -.3, .3, 1., 2.]); K = 7; HID = (24, 12); SEED = 20261224; YEARS = range(2016, 2027)
FEATURES = ["return over 1 week", "over 1 month", "over 3 months", "over 6 months", "over 1 year", "over 2 years", "distance from the 1-year high", "distance from the 2-year high", "distance from the 2-year low", "swing of 1 month against 1 year", "swing of 3 months against 2 years", "days since the 1-year high", "distance from the 200-day average", "return over 3 months minus return over 1 year"]
EXPERTS = ["Usual growth", "Learned rhythm", "Market stress", "Interest rates", "Central bank money", "Dollar", "Bitcoin's own price", "Inputs that kept their sign", "Bubble network"]
def features(s):
    """s: log price on trading days -> 14 inputs in units of the market's own swing"""
    d = s.diff(); v = lambda k, m=None: d.rolling(k, min_periods=m or k // 2).std() + 1e-9; y = v(252, 126); u = lambda k: (s - s.shift(k)) / (y * k ** .5); hi = s.rolling(252, min_periods=126).max(); hi2, lo2 = s.rolling(504, min_periods=252).max(), s.rolling(504, min_periods=252).min()
    since = s.rolling(252, min_periods=126).apply(lambda a: len(a) - 1 - a.argmax(), raw=True) / 252
    f = [u(5), u(21), u(63), u(126), u(252), (s - s.shift(504)).fillna(s - s.shift(252)) / (y * 504 ** .5), (s - hi) / (y * 252 ** .5), (s - hi2) / (y * 504 ** .5), (s - lo2) / (y * 504 ** .5), np.log(v(21) / y), np.log(v(63) / v(504, 252)), since, (s - s.rolling(200, min_periods=100).mean()) / (y * 200 ** .5), u(63) - u(252)]
    return np.clip(np.column_stack([a.values for a in f]), -5, 5)
def markets():
    """rows of all markets: inputs, class of the surprise over the next 21 trading days, surprise, day on which it is known"""
    X, V, D = [], [], []
    for f in sorted((HERE / "data").glob("*.json")):
        q = json.load(open(f))["chart"]["result"][0]; c = q["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["indicators"]["quote"][0]["close"]; s = pd.Series(c, pd.to_datetime(q["timestamp"], unit="s").normalize(), dtype=float).dropna(); s = s[s > 0]; s = s[~s.index.duplicated(keep="last")]
        if len(s) < 1500: continue
        l = np.log(s).diff().clip(-.3, .3).fillna(0).cumsum(); d = l.diff(); sg = (d.pow(2).ewm(halflife=30, min_periods=60).mean() * 21) ** .5; mu = d.expanding(504).mean() * 21; v = ((l.shift(-21) - l - mu) / (sg + 1e-9)).clip(-3, 3); known = pd.Series(l.index, l.index).shift(-21); x = features(l); ok = np.isfinite(x).all(1) & np.isfinite(v.values) & (sg.values > 1e-4); k = np.flatnonzero(ok)[::5]; X.append(x[k]); V.append(v.values[k]); D.append(known.values[k])
    return np.concatenate(X).astype("float32"), np.concatenate(V), np.concatenate(D)
def bubble(s, pre, x, V, known, idx, others=None, keep=None):
    """class probabilities for every day from 2016 on; refit each January; pre=False: Bitcoin only. others: {coin: inputs} gets forecasts of the same networks; keep: dict that receives the weights"""
    torch.set_num_threads(1); n = len(x); P = np.full((n, K), np.nan); others_out = {c: np.full((n, K), np.nan) for c in others or {}}; MX, MV, MD = pd.read_pickle(HERE / "markets.pkl"); mc = np.digitize(MV, EDGES); bc = np.digitize(np.nan_to_num(V), EDGES); good = np.isfinite(x).all(1); jan = [int(np.searchsorted(idx.values, np.datetime64(f"{y}-01-01"))) for y in YEARS]; vals = {}
    for y, a, b in zip(YEARS, jan, [*jan[1:], n]):
        if a >= n: break
        seed = SEED + 1000 * s + y; k = np.flatnonzero((known <= a) & np.isfinite(V) & good); L = torch.from_numpy(bc.astype("int64")); ce = lambda o, l: torch.nn.functional.cross_entropy(o.reshape(-1, K), l.reshape(-1)) * nets8.MEMBERS
        if pre:
            m = np.flatnonzero(MD < np.datetime64(f"{y}-01-01")); mu, sd = MX[m].mean(0), MX[m].std(0) + 1e-6; q = lambda z: ((z - mu) / sd).astype("float32"); S = q(MX[m]); T = torch.from_numpy(mc[m].astype("int64")); net = nets8.Net(14, HID, K, seed); rng = np.random.default_rng(seed); opt = torch.optim.Adam(net.parameters(), .003)
            for i in range(1500):
                if i == 1000: opt.param_groups[0]["lr"] = .001
                j = rng.integers(0, len(S), (nets8.MEMBERS, 512)); l = ce(net(torch.from_numpy(S[j])), T[j]) + 1e-4 * sum((w ** 2).sum() for w in net.parameters()); opt.zero_grad(); l.backward(); opt.step()
            O0, o0 = net.O.detach().clone(), net.o.detach().clone(); opt = torch.optim.Adam([net.O, net.o], .003); B = q(np.nan_to_num(x)); Bk = B[k]; Lk = L[k]
            for i in range(200):
                j = rng.integers(0, len(k), (nets8.MEMBERS, 256)); l = ce(net(torch.from_numpy(Bk[j]), .1, torch.Generator().manual_seed(seed + i)), Lk[j]) + .05 * (((net.O - O0) ** 2).sum() + ((net.o - o0) ** 2).sum()); opt.zero_grad(); l.backward(); opt.step()
            vals[y] = np.array([MV[m][mc[m] == c].mean() for c in range(K)])
        else:
            mu, sd = x[k].mean(0), x[k].std(0) + 1e-6; q = lambda z: ((z - mu) / sd).astype("float32"); B = q(np.nan_to_num(x)); Bk = B[k]; Lk = L[k]; net = nets8.fit(Bk, lambda o, i: ce(o, Lk[i]), 14, HID, K, seed)
        for c, xo in (others or {}).items():
            with torch.no_grad(): Q = torch.softmax(nets8.out(net, q(np.nan_to_num(xo[a:b]))), -1).mean(0).numpy()
            others_out[c][a:b] = np.where(np.isfinite(xo[a:b]).all(1)[:, None], Q, np.nan)
        if keep is not None and y >= 2020: keep[y] = dict(mean=mu, sd=sd, W=[w.detach().numpy() for w in net.W], B=[w.detach().numpy() for w in net.B], O=net.O.detach().numpy(), o=net.o.detach().numpy(), values=vals.get(y))
        with torch.no_grad(): P[a:b] = torch.softmax(nets8.out(net, B[a:b]), -1).mean(0).numpy()
    return (P, vals, others_out) if others else (P, vals)
def spread(z, V, known, t0):
    """expert with one number z: its class probabilities, from the centered past errors (kernel of 0.3)"""
    n = len(z); P = np.full((n, K), np.nan); e = np.r_[-np.inf, EDGES, np.inf]
    for t in range(t0, n, 21):
        k = np.flatnonzero((known <= t) & np.isfinite(V)); u = V[k] - z[k]; u = u - u.mean(); q = np.arange(t, min(t + 21, n)); c = ndtr((e[None, None] - z[q][:, None, None] - u[None, :, None]) / .3).mean(1); P[q] = np.diff(c, axis=1)
    return P
def pool(E, V, known, t0, months=24.):
    """linear pool; weights from the bits given on finished outcomes, new every 21 trading days"""
    n, M = len(V), len(E); W = np.full((n, M), 1. / M); c = np.digitize(np.nan_to_num(V), EDGES); hit = np.stack([p[np.arange(n), c] for p in E], 1); prior = months / M
    for t in range(t0, n, 21):
        k = np.flatnonzero((known <= t) & np.isfinite(V) & np.isfinite(hit).all(1)); w = np.full(M, 1. / M)
        for _ in range(60 if len(k) else 0): g = w * hit[k]; g /= g.sum(1, keepdims=True); w = g.sum(0) / 21 + prior; w /= w.sum()
        W[t:t + 21] = w
    return np.einsum("tm,mtk->tk", W, np.nan_to_num(E)), W
def prepare(cut=False):
    fin, fz, fb = ("cut7.pkl", "z7cut.pkl", "wavebcut.pkl") if cut else ("full7.pkl", "z7.pkl", "waveb.pkl"); D = pd.read_pickle(H7 / fin)["A"]; p, E, drift = D["btc"]; Z = pd.read_pickle(H7 / fz)["Z"]["btc"]; dol = next(v for a, v in pd.read_pickle(H7 / fb) if a[1] == "dollar" and a[2] == "btc"); V, known, sg = q7.target(p, drift); n = len(p)
    return D, p, drift, V, known, sg, {"Usual growth": np.zeros(n), "Learned rhythm": Z["RHYTHM"], "Market stress": Z["RISK"], "Interest rates": Z["RATES"], "Central bank money": Z["LIQ"], "Dollar": dol, "Bitcoin's own price": Z["PRICE"], "Inputs that kept their sign": Z["RELIABLE"]}
def job(a):
    s, pre, cut = a; D, p, drift, V, known, sg, Z = prepare(cut); return a, bubble(s, pre, features(np.log(p.BTC)), V, known, p.index)
if __name__ == "__main__":
    cut = len(sys.argv) > 1
    if not (HERE / "markets.pkl").exists(): m = markets(); pd.to_pickle(m, HERE / "markets.pkl"); print("market rows", len(m[0]), "from", str(m[2].min())[:10])
    J = [(s, pre, cut) for pre in (True, False) for s in range(1 if cut else 9)]
    with ProcessPoolExecutor(12) as ex: N = {a[:2]: v for a, v in ex.map(job, J)}
    D, p, drift, V, known, sg, Z = prepare(cut); t0 = r.ix(p, "2016-01-04"); S = {k: spread(z, V, known, t0) for k, z in Z.items()}
    pd.to_pickle(dict(nets=N, experts=S), HERE / ("models9cut.pkl" if cut else "models9.pkl")); print("done", len(N), "weights", nets8.size(14, HID, K))
