"""Part B without networks: ridge groups, RELIABLE, trees, rhythm. Usage: run7.py <inputs.pkl> <out.pkl>"""
import os, sys
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, m7, m6, models as M5, engine as e, run6 as r
from concurrent.futures import ProcessPoolExecutor
from sklearn.ensemble import HistGradientBoostingRegressor
FIRST = "2015-07-01"
def target(p, drift, days=30): y, known = M5.outcomes(p, days); sg = m6.swing(p) * (days / 30) ** .5; return np.clip((y[:, 0] - drift * days / 30) / sg[:, 0], -3, 3), known, sg
def cols(E, g): return [c for c in E if c.split(".")[0] == g]
def ridge(p, E, drift, g):
    V, known, _ = target(p, drift); n = len(p); o = np.zeros(n); X = E[cols(E, g)].values
    for t in range(r.ix(p, FIRST), n, 21):
        k = np.flatnonzero((known <= t) & np.isfinite(V)); z = np.arange(t, min(t + 21, n))
        if len(k) < 500: continue
        A, B, u = m6.scale(X, k, z)
        if u.any(): o[z] = B @ np.linalg.solve(A.T @ A + .3 * len(A) * np.eye(A.shape[1]), A.T @ V[k])
    return o
def reliable(p, E, drift, parts=4, need=3):
    V, known, _ = target(p, drift); n = len(p); o = np.zeros(n); C = [c for g in m7.ALL7 for c in cols(E, g)]; X = E[C].values; kept = {}
    for t in range(r.ix(p, FIRST), n, 21):
        k = np.flatnonzero((known <= t) & np.isfinite(V)); z = np.arange(t, min(t + 21, n))
        if len(k) < 500: continue
        A, B, u = m6.scale(X, k, z); raw = np.isfinite(X[k][:, u]); S = np.full((parts, A.shape[1]), np.nan)
        for i, q in enumerate(np.array_split(np.arange(len(k)), parts)):
            v = V[k][q] - V[k][q].mean(); a = np.where(raw[q], A[q], np.nan); cnt = raw[q].sum(0); a = a - np.nanmean(a, 0); S[i] = np.where(cnt >= 60, np.nansum(a * v[:, None], 0), np.nan)
        have = np.isfinite(S).sum(0); s = np.sign(np.nansum(np.sign(S), 0)); ok = (have >= need) & np.where(np.isfinite(S), np.sign(S) == s, True).all(0)
        if not ok.any(): continue
        a, b = (A[:, ok] * s[ok]).mean(1), (B[:, ok] * s[ok]).mean(1); sd = a.std() + 1e-9; o[z] = b / sd * max(0, (a / sd) @ V[k] / (1.3 * len(k))); kept[str(p.index[t].date())] = [("+" if x > 0 else "-") + C[j] for j, x in zip(np.flatnonzero(u)[ok], s[ok])]
    return o, kept
def periods(p, drift):
    V, known, _ = target(p, drift); day = (p.index - p.index[0]).days.values / 365.25; w = lambda T: np.c_[np.sin(2 * np.pi * day / T), np.cos(2 * np.pi * day / T)]; out = {}
    for yy in range(2015, p.index[-1].year + 1):
        k = np.flatnonzero((known <= int(np.searchsorted(p.index.values, np.datetime64(f"{yy}-01-01")))) & np.isfinite(V))
        if len(k) < 500: out[yy] = None; continue
        f = lambda T: 1 - ((V[k] - w(T)[k] @ np.linalg.solve(w(T)[k].T @ w(T)[k] + .15 * len(k) * np.eye(2), w(T)[k].T @ V[k])) ** 2).sum() / (V[k] ** 2).sum(); out[yy] = float(max(np.arange(1.5, 8.01, .25), key=f))
    return out, w
def rhythm(p, drift, Ts=None):
    V, known, _ = target(p, drift); own, w = periods(p, drift); Ts = Ts or own; n = len(p); o = np.zeros(n); yr = p.index.year.values
    for T in {x for x in Ts.values() if x}:
        q = np.zeros(n)
        for t in range(r.ix(p, FIRST), n, 21):
            k = np.flatnonzero((known <= t) & np.isfinite(V)); z = np.arange(t, min(t + 21, n))
            if len(k) >= 500: A, B, _ = m6.scale(w(T), k, z); q[z] = B @ np.linalg.solve(A.T @ A + .3 * len(A) * np.eye(2), A.T @ V[k])
        for y in Ts:
            if Ts[y] == T: o[yr == y] = q[yr == y]
    return o, Ts
def trees(p, E, drift, k0, Ts):
    V, known, _ = target(p, drift); n = len(p); o = np.zeros(n); X = E[[c for g in m7.ALL7 for c in cols(E, g)]].values; w = periods(p, drift)[1] if Ts else None
    for t in range(r.ix(p, str((pd.Timestamp(FIRST) + pd.Timedelta(days=9 * k0)).date())), n, 63):
        k = np.flatnonzero((known <= t) & np.isfinite(V)); z = np.arange(t, min(t + 63, n)); T = Ts and Ts[p.index[t].year]; Q = np.c_[X, w(T)] if T else X
        if len(k) >= 500: A, B, _ = m6.scale(Q, k, z); o[z] = HistGradientBoostingRegressor(learning_rate=.03, max_iter=150, max_leaf_nodes=7, min_samples_leaf=100, l2_regularization=10, early_stopping=False, random_state=m6.SEED + 100 * k0).fit(A, V[k]).predict(B)
    return o
def job(a):
    f, c, kind, x = a; D = pd.read_pickle(f)["A"]; p, E, drift = D[c]
    if kind == "ridge": return a, ridge(p, E, drift, x)
    if kind == "reliable": return a, reliable(p, E, drift)
    if kind == "rhythm": return a, rhythm(p, drift, x and periods(D["btc"][0], drift)[0])
    k0, src = x; return a, trees(p, E, drift, k0, None if src is None else periods(D[src][0], drift)[0])
if __name__ == "__main__":
    f = str(m7.HERE / sys.argv[1]); J = []
    for c in ("btc", "eth", "ltc"):
        J += [(f, c, "ridge", g) for g in m7.ALL7] + [(f, c, "reliable", None), (f, c, "rhythm", False)] + ([(f, c, "rhythm", True)] if c != "btc" else []) + [(f, c, "trees", (k, s)) for k in range(9) for s in ([None, "btc"] if c == "btc" else [None, c, "btc"])]
    with ProcessPoolExecutor(13) as ex: R = list(ex.map(job, J))
    Z = {}; info = {}
    for (_, c, kind, x), v in R:
        z = Z.setdefault(c, {})
        if kind == "ridge": z[x] = v
        elif kind == "reliable": z["RELIABLE"], info[c, "kept"] = v
        elif kind == "rhythm": n = "RHYTHM of Bitcoin" if x else "RHYTHM"; z[n], info[c, n] = v
        else: z.setdefault("TREES no calendar" if x[1] is None else "TREES rhythm" if x[1] == c else "TREES rhythm of Bitcoin", []).append(v)
    for c, z in Z.items():
        for k in list(z):
            if k.startswith("TREES"): z[k] = np.mean(z[k], 0)
        z["ECONOMY 7"] = np.mean([z[g] for g in m7.ECO7], 0); z["OWN 7"] = np.mean([z[g] for g in m7.OWN7], 0); z["BOTH"] = (z["ECONOMY 7"] + z["OWN 7"]) / 2
    pd.to_pickle(dict(Z=Z, info=info), m7.HERE / sys.argv[2]); print("done", {c: len(z) for c, z in Z.items()}); [print(k, v) for k, v in info.items() if k[1] != "kept"]
