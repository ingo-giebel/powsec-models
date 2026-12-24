"""Would the data before 2020 have shown a period of about four years? Same ridge as CYCLE, period length free."""
import numpy as np, pandas as pd, m6, engine as e, run6 as r, models as M5
d = pd.read_pickle(m6.HERE / "full.pkl"); w2 = pd.read_pickle(m6.HERE / "wave2.pkl"); p, drift, a0, i1 = d["p"], d["drift"], d["a0"], d["i1"]; i0 = r.ix(p, "2020-01-02"); o = i0 - a0; R = e.returns(p, i0, i1); ms = w2["avg"]["RISK"][:, 1]
y, known = M5.outcomes(p); sg = m6.swing(p)[:, 0]; V = np.clip((y[:, 0] - drift) / sg, -3, 3); day = (p.index - p.index[0]).days.values; n = len(p); L = np.arange(1.5, 8.01, .25); Q = {}; fit = {}
def r2(X, k): b = np.linalg.solve(X[k].T @ X[k] + .3 * len(k) * np.eye(2) * .5, X[k].T @ V[k]); return 1 - ((V[k] - X[k] @ b) ** 2).sum() / (V[k] ** 2).sum()
jan = {yy: int(np.searchsorted(p.index.values, np.datetime64(f"{yy}-01-01"))) for yy in range(2016, 2027)}
for T in L:
    X = np.c_[np.sin(2 * np.pi * day / (T * 365.25)), np.cos(2 * np.pi * day / (T * 365.25))]; z = np.zeros(n)
    for t in range(r.ix(p, "2015-07-01"), n, 21):
        k = np.flatnonzero((known <= t) & np.isfinite(V)); q = np.arange(t, min(t + 21, n)); A, B, _ = m6.scale(X, k, q); z[q] = B @ np.linalg.solve(A.T @ A + .3 * len(A) * np.eye(2), A.T @ V[k])
    Q[T] = e.positions(np.c_[np.expm1(drift + sg * z), ms], a0, i1, .5, "relative", 1); fit[T] = {yy: r2(X, np.flatnonzero((known <= t) & np.isfinite(V))) for yy, t in jan.items()}
F = pd.DataFrame(fit).T; print("fit to the past (R2 of the scaled 30-day return), by January, and money since 2020 (million)"); F["money"] = [e.wealth(Q[T][o:], R)[-1] / 1e6 for T in L]; print(F[[2016, 2018, 2020, 2022, 2024, 2026, "money"]].round(3).to_string())
best = {yy: float(F[yy].idxmax()) for yy in jan}; print("best period by past fit each January", best); q = np.concatenate([Q[best[yy]][(p.index[a0:i1].year == yy)] for yy in range(2016, 2027)]); 
for nm, x in (("period chosen each January", q), ("period chosen once in January 2020", Q[best[2020]]), ("halving", w2["P"]["BAG CYCLE"])): print(nm, [round(e.wealth(x[o - z:len(x) - z], R)[-1] / 1e6, 2) for z in range(6)])
