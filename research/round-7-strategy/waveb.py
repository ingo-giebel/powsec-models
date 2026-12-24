import os, sys, json
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, m7, m6, models as M5, engine as e, run6 as r, run7 as q7, net7, ind7
from concurrent.futures import ProcessPoolExecutor
from sklearn.ensemble import HistGradientBoostingRegressor
H = m7.HERE; CO = ("btc", "eth", "ltc")
def reliable_all(D, c):
    p, E, drift = D[c]; n = len(p); C = [x for g in m7.ALL7 for x in q7.cols(E, g)]; X = E[C].values; V, known, _ = q7.target(p, drift); O = [(D[x][1][C].values, q7.target(D[x][0], drift)[0]) for x in CO if x != c]; o = np.zeros(n); kept = {}
    for t in range(r.ix(p, q7.FIRST), n, 21):
        k = np.flatnonzero((known <= t) & np.isfinite(V)); z = np.arange(t, min(t + 21, n))
        if len(k) < 500: continue
        A, B, u = m6.scale(X, k, z); raw = np.isfinite(X[k][:, u]); S = np.full((4, A.shape[1]), np.nan)
        for i, q in enumerate(np.array_split(np.arange(len(k)), 4)):
            v = V[k][q] - V[k][q].mean(); a = np.where(raw[q], A[q], np.nan); cnt = raw[q].sum(0); a = a - np.nanmean(a, 0); S[i] = np.where(cnt >= 60, np.nansum(a * v[:, None], 0), np.nan)
        have = np.isfinite(S).sum(0); s = np.sign(np.nansum(np.sign(S), 0)); ok = (have >= 3) & np.where(np.isfinite(S), np.sign(S) == s, True).all(0)
        for X2, V2 in O:
            j = np.flatnonzero((known <= t) & np.isfinite(V2))
            if len(j) >= 500: A2, _, u2 = m6.scale(X2, j, j[:1]); g = np.zeros(len(C)); g[u2] = (A2 * (V2[j] - V2[j].mean())[:, None]).sum(0); ok &= (np.sign(g[u]) == s) | (g[u] == 0)
        if not ok.any(): continue
        a, b = (A[:, ok] * s[ok]).mean(1), (B[:, ok] * s[ok]).mean(1); sd = a.std() + 1e-9; o[z] = b / sd * max(0, (a / sd) @ V[k] / (1.3 * len(k))); kept[str(p.index[t].date())] = [("+" if x > 0 else "-") + C[j] for j, x in zip(np.flatnonzero(u)[ok], s[ok])]
    return o, kept
def pooled(D, k0):
    drift = D["btc"][2]; p = D["btc"][0]; n = len(p); C = [x for g in m7.ALL7 for x in q7.cols(D["btc"][1], g)]; Ts, w = q7.periods(p, drift); T_ = {c: q7.target(D[c][0], drift) for c in CO}; o = {c: np.zeros(n) for c in CO}
    for t in range(r.ix(p, str((pd.Timestamp(q7.FIRST) + pd.Timedelta(days=9 * k0)).date())), n, 63):
        z = np.arange(t, min(t + 63, n)); W = w(Ts[p.index[t].year]); A, V, B = [], [], {}
        for c in CO:
            k = np.flatnonzero((T_[c][1] <= t) & np.isfinite(T_[c][0])); X = np.c_[D[c][1][C].values, W]; m, s = np.nanmean(X[k], 0) if len(k) >= 500 else 0, np.nanstd(X[k], 0) + 1e-9 if len(k) >= 500 else 1; f = lambda q: np.where(np.isfinite(X[k]).sum(0) >= 500, np.nan_to_num(np.clip((q - m) / s, -4, 4)), 0)
            if len(k) >= 500: A.append(f(X[k])); V.append(T_[c][0][k]); B[c] = f(X[z])
        if A:
            g = HistGradientBoostingRegressor(learning_rate=.03, max_iter=150, max_leaf_nodes=7, min_samples_leaf=300, l2_regularization=10, early_stopping=False, random_state=m6.SEED + 100 * k0).fit(np.concatenate(A), np.concatenate(V))
            for c in B: o[c][z] = g.predict(B[c])
    return o
def job(a):
    f, kind, x = a; D = pd.read_pickle(f)["A"]
    if kind == "rel": return a, reliable_all(D, x)
    if kind == "pool": return a, pooled(D, x)
    if kind == "dollar": p, E, drift = D[x]; return a, q7.ridge(p, E[["RATES.dollar", "RATES.two", "CARRY.gap63"]].set_axis(["USD.a", "USD.b", "USD.c"], axis=1), drift, "USD")
    if kind == "net": c, n, mode, k = x; return a, net7.run(D, c, mode, seed=net7.SEED + 1000 * (k + 1), off=2 * k + 3)
if __name__ == "__main__":
    f = str(H / sys.argv[1]); J = [(f, "rel", c) for c in CO] + [(f, "dollar", c) for c in CO] + [(f, "pool", k) for k in range(9)] + ([(f, "net", (c, n, m, k)) for k in range(8) for c in CO for n, m in (("NET frozen", "frozen"), ("NET keeps learning", "keeps"), ("NET similar times", "similar"), ("NET from scratch", "scratch"))] if len(sys.argv) > 3 else [])
    with ProcessPoolExecutor(9) as ex: R = list(ex.map(job, J))
    pd.to_pickle(R, H / sys.argv[2]); print("done", len(R))
