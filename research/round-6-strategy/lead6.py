import os, sys, json
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, m6, engine as e, run6 as r, models as M5
from sklearn.ensemble import HistGradientBoostingRegressor
from concurrent.futures import ProcessPoolExecutor
H = m6.HERE
def boost(p, F, drift, groups, first, seed):
    y, known = M5.outcomes(p); n = len(p); t0 = int(np.searchsorted(p.index.values, np.datetime64(first))); sg = m6.swing(p)[:, 0]; V = np.clip((y[:, 0] - drift) / sg, -3, 3); X = F[[c for g in groups for c in F if c.startswith(g + ".")]].values; o = np.zeros(n)
    for t in range(t0, n, 63):
        k = np.flatnonzero((known <= t) & np.isfinite(V)); z = np.arange(t, min(t + 63, n)); A, B, u = m6.scale(X, k, z)
        o[z] = HistGradientBoostingRegressor(learning_rate=.03, max_iter=150, max_leaf_nodes=7, min_samples_leaf=100, l2_regularization=10, early_stopping=False, random_state=seed).fit(A, V[k]).predict(B)
    return np.expm1(drift + sg * o)
def job(a):
    name, groups, k, off, cut = a
    if cut: p, F, sign, drift, _ = m6.inputs(cut)
    else: d = pd.read_pickle(H / "full.pkl"); p, F, drift = d["p"], d["F"], d["drift"]
    return a, boost(p, F, drift, groups, str((pd.Timestamp("2015-07-01") + pd.Timedelta(days=9 * k + off)).date()), m6.SEED + 100 * k + 7919 * off)
if __name__ == "__main__":
    G = m6.GROUPS; sets = {"all": G} | {"without " + g: [x for x in G if x != g] for g in G} | {"only CYCLE": ["CYCLE"], "CYCLE+PRICE": ["CYCLE", "PRICE"], "CYCLE+economy": ["CYCLE"] + m6.ECON, "CYCLE+CHAIN": ["CYCLE", "CHAIN"], "economy only": m6.ECON, "without economy": [x for x in G if x not in m6.ECON], "without CYCLE and power": None}
    sets.pop("without CYCLE and power"); J = [(s, g, k, 0, None) for s, g in sets.items() for k in range(9)] + [("all, seeds " + str(x), G, k, x, None) for x in (3, 6) for k in range(9)] + [("cut", G, k, 0, c) for c in ("2022-06-30", "2025-10-31") for k in range(9)]
    with ProcessPoolExecutor(12) as ex: out = list(ex.map(job, J))
    w2 = pd.read_pickle(H / "wave2.pkl"); d = pd.read_pickle(H / "full.pkl"); p, a0, i1 = d["p"], d["a0"], d["i1"]; i0 = r.ix(p, "2020-01-02"); o = i0 - a0; R = e.returns(p, i0, i1); ms = w2["avg"]["RISK"][:, 1]; yr = p.index[i0:i1].year; keep = {}
    for s in dict.fromkeys(j[0] for j in J if j[0] != "cut"):
        f = np.mean([v for a, v in out if a[0] == s], 0); q = e.positions(np.c_[f, ms], a0, i1, .5, "relative", 1); ww = [e.wealth(q[o - x:len(q) - x], R)[-1] / 1e6 for x in range(6)]; l = np.diff(np.log(e.wealth(q[o:], R))) - np.log1p(R[:, 0]); keep[s] = q
        print(f"{s:22s} {ww[0]:5.2f}  delays {min(ww):.2f} to {max(ww):.2f} mean {np.mean(ww):.2f}  trades {int((np.diff(q[o:]) != 0).sum()):3d}  per year", {int(y): round(float(np.exp(l[yr == y].sum())), 2) for y in np.unique(yr)}, flush=True)
    full = np.array([v for a, v in out if a[0] == "all"])
    for c in ("2022-06-30", "2025-10-31"): v = np.array([x for a, x in out if a[0] == "cut" and a[4] == c]); n = v.shape[1]; print("cut", c, "largest difference of forecasts", float(np.nanmax(np.abs(v - full[:, :n]))))
    q = keep["all"]; assert (q == w2["P"]["BAG BOOSTING cal"]).all(); idx = p.index[i0:i1]; q = q[o:]
    c = np.flatnonzero(np.r_[True, q[1:] != q[:-1]]); print("stays outside Bitcoin (start, days, log gain against Bitcoin)", [(str(idx[a].date()), int(b - a), round(float(np.log1p(R[a:b, q[a]]).sum() - np.log1p(R[a:b, 0]).sum()), 2)) for a, b in zip(c, np.r_[c[1:], len(q)]) if q[a]])
    # money by a second program, share by share
    usd, held, px = 1e5, None, p[["BTC", "MSCI", "TBILL"]].values; fee = (.002, .0005, .0002); units = 0
    for n, t in enumerate(range(i0, i1)):
        if held is None: units = usd * (1 - fee[q[0]]) / px[t, q[0]]; held = q[0]
        elif q[n] != held: usd = units * px[t, held] * (1 - fee[held]); units = usd * (1 - fee[q[n]]) / px[t, q[n]]; held = q[n]
    print("second program", round(units * px[i1, held]), "engine", round(e.wealth(q, R)[-1]))
    f = np.mean(full, 0); print("forecast on", p.index[-1].date(), {k: [round(float(x), 3) for x in v[-1]] for k, v in w2["avg"].items() if k in ("BOOSTING cal", "CYCLE", "RISK", "PLUS ridge", "ECONOMY", "NO CALENDAR", "WITH CALENDAR")}, "held now", {k: "BMT"[w2["P"][k][-1]] for k in ("BAG BOOSTING cal", "BAG CYCLE", "BAG RISK", "BAG PLUS ridge", "BAG NO CALENDAR", "BAG WITH CALENDAR")})
    st = [str(x.date()) for x in pd.date_range("2020-01", "2025-12", freq="MS")]; rat = []
    for s0 in st: a = r.ix(p, s0); z = w2["P"]["BAG BOOSTING cal"][a - a0:]; RR = e.returns(p, a, i1); rat.append((e.wealth(z, RR)[-1] - 1e5) / (max(e.hold(p, a, i1, k, e.COST[j])[-1] for k, j in (("BTC", 0), ("MSCI", 1), ("SPY", 1), ("QQQ", 1), ("GLD", 1))) - 1e5) - 1)
    rat = np.array(rat); print("72 monthly starts, lead over the best buy and hold: above", (rat > 0).sum(), "20%", (rat >= .2).sum(), "50%", (rat >= .5).sum(), "100%", (rat >= 1).sum(), "worst", round(rat.min(), 2), st[int(rat.argmin())])
