import os
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import json, numpy as np, pandas as pd, m6, engine as e, run6 as r, models as M5
from sklearn.ensemble import HistGradientBoostingRegressor
from concurrent.futures import ProcessPoolExecutor
def job(a):
    k0, off, drop = a; d = pd.read_pickle(m6.HERE / "full.pkl"); p, F, drift = d["p"], d["F"], d["drift"]; y, known = M5.outcomes(p); n = len(p); day = (p.index - p.index[0]).days.values / 365.25; sg = m6.swing(p)[:, 0]; V = np.clip((y[:, 0] - drift) / sg, -3, 3)
    X = F[[c for g in m6.NOCAL if g not in drop for c in F if c.startswith(g + ".")]].values; t0 = r.ix(p, str((pd.Timestamp("2015-07-01") + pd.Timedelta(days=9 * k0 + off)).date())); o = np.zeros(n); Ts = {}
    w = lambda T: np.c_[np.sin(2 * np.pi * day / T), np.cos(2 * np.pi * day / T)]
    for t in range(t0, n, 63):
        yy = p.index[t].year
        if yy not in Ts:
            j = np.flatnonzero((known <= max(t0, int(np.searchsorted(p.index.values, np.datetime64(f"{yy}-01-01"))))) & np.isfinite(V)); f = lambda T: 1 - ((V[j] - w(T)[j] @ np.linalg.solve(w(T)[j].T @ w(T)[j] + .15 * len(j) * np.eye(2), w(T)[j].T @ V[j])) ** 2).sum() / (V[j] ** 2).sum(); Ts[yy] = max(np.arange(1.5, 8.01, .25), key=f)
        k = np.flatnonzero((known <= t) & np.isfinite(V)); z = np.arange(t, min(t + 63, n)); A, B, _ = m6.scale(np.c_[X, w(Ts[yy])], k, z)
        o[z] = HistGradientBoostingRegressor(learning_rate=.03, max_iter=150, max_leaf_nodes=7, min_samples_leaf=100, l2_regularization=10, early_stopping=False, random_state=m6.SEED + 100 * k0 + 7919 * off).fit(A, V[k]).predict(B)
    return a, np.expm1(drift + sg * o), Ts
if __name__ == "__main__":
    J = [(k, off, ()) for off in (0, 3) for k in range(9)] + [(k, 0, tuple(m6.NOCAL)) for k in range(9)]
    with ProcessPoolExecutor(12) as ex: out = list(ex.map(job, J))
    d = pd.read_pickle(m6.HERE / "full.pkl"); w2 = pd.read_pickle(m6.HERE / "wave2.pkl"); p, a0, i1 = d["p"], d["a0"], d["i1"]; i0 = r.ix(p, "2020-01-02"); o = i0 - a0; R = e.returns(p, i0, i1); ms = w2["avg"]["RISK"][:, 1]; print("period per year", {k: float(v) for k, v in out[0][2].items()}); keep = {}
    for nm, off, dr in (("all inputs, learned rhythm", 0, ()), ("same, other seeds", 3, ()), ("only learned rhythm, same trees", 0, tuple(m6.NOCAL))):
        q = e.positions(np.c_[np.mean([f for a, f, _ in out if a[1] == off and a[2] == dr], 0), ms], a0, i1, .5, "relative", 1); keep[nm] = q; W = [e.wealth(q[o - x:len(q) - x], R) for x in range(6)]; sh = r.shifts(q[o:], R)
        print(f"{nm:34s}{W[0][-1]:9.0f} fall {(W[0] / np.maximum.accumulate(W[0]) - 1).min():.0%} trades {int((np.diff(q[o:]) != 0).sum())} delays", [round(x[-1] / 1e6, 2) for x in W], "mean %.2f" % np.mean([x[-1] / 1e6 for x in W]), "luck %.3f" % ((1 + (sh >= W[0][-1]).sum()) / (1 + len(sh))), "holds now", "BMT"[q[-1]])
    pd.to_pickle(keep, m6.HERE / "learned6.pkl")
