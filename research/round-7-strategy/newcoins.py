import os, sys, json
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, m7, m6, models as M5, engine as e, run6 as r, run7 as q7, waveb as wb, evalb
from concurrent.futures import ProcessPoolExecutor
from sklearn.ensemble import HistGradientBoostingRegressor
H = m7.HERE; CO = ("btc", "eth", "ltc")
def pooled4(a):
    """trained on the three coins, forecast for all four; seed set s, start k0"""
    k0, s0 = a; D = pd.read_pickle(H / "xrp7.pkl")["A"]; drift = D["btc"][2]; p = D["btc"][0]; n = len(p); C = [x for g in m7.ALL7 for x in q7.cols(D["btc"][1], g)]; Ts, w = q7.periods(p, drift); AL = (*CO, "xrp"); T_ = {c: q7.target(D[c][0], drift) for c in AL}; o = {c: np.zeros(n) for c in AL}
    for t in range(r.ix(p, str((pd.Timestamp(q7.FIRST) + pd.Timedelta(days=9 * k0 + 3 * s0)).date())), n, 63):
        z = np.arange(t, min(t + 63, n)); W = w(Ts[p.index[t].year]); A, V, B = [], [], {}
        for c in AL:
            k = np.flatnonzero((T_[c][1] <= t) & np.isfinite(T_[c][0])); X = np.c_[D[c][1][C].values.astype(float), W]
            if len(k) < 500: continue
            m, s = np.nanmean(X[k], 0), np.nanstd(X[k], 0) + 1e-9; use = np.isfinite(X[k]).sum(0) >= 500; f = lambda q: np.where(use, np.nan_to_num(np.clip((q - m) / s, -4, 4)), 0); B[c] = f(X[z])
            if c != "xrp": A.append(f(X[k])); V.append(T_[c][0][k])
        if A:
            g = HistGradientBoostingRegressor(learning_rate=.03, max_iter=150, max_leaf_nodes=7, min_samples_leaf=300, l2_regularization=10, early_stopping=False, random_state=m6.SEED + 100 * k0 + 7919 * s0).fit(np.concatenate(A), np.concatenate(V))
            for c in B: o[c][z] = g.predict(B[c])
    return a, o
def rd(a):
    c, k, g = a; D = pd.read_pickle(H / "xrp7.pkl")["A"]; q7.FIRST = str((pd.Timestamp("2015-07-01") + pd.Timedelta(days=9 * k)).date()); p, E, drift = D[c]; rb = q7.rhythm(p, drift, q7.periods(D["btc"][0], drift)[0])[0] if c != "btc" else q7.rhythm(p, drift)[0]
    d = q7.ridge(p, E[["RATES.dollar", "RATES.two", "CARRY.gap63"]].set_axis(["USD.a", "USD.b", "USD.c"], axis=1), drift, "USD") if g == "USD" else q7.ridge(p, E, drift, g); return a, rb, d
if __name__ == "__main__":
    m7.ALTS = ("eth", "ltc", "xrp"); D, f5 = m7.inputs("2026-12-23"); pd.to_pickle(dict(A=D, f5=f5), H / "xrp7.pkl"); ms = pd.read_pickle(m6.HERE / "wave2.pkl")["avg"]["RISK"][:, 1]; AL = (*CO, "xrp")
    J = [(c, k, "USD") for c in AL for k in range(9)] + [(c, 0, g) for c in CO for g in m7.ALL7]
    with ProcessPoolExecutor(14) as ex: a_, b_ = ex.map(pooled4, [(k, s) for s in range(4) for k in range(9)]), ex.map(rd, J); P4, RD = list(a_), list(b_)
    i0, i1 = r.ix(D["btc"][0], "2020-01-02"), len(D["btc"][0]) - 1; G = {}; gm = lambda x: float(np.exp(np.mean(np.log(x))))
    def ends(c, z, pr=None): p, E, drift = D[c]; f = np.c_[np.expm1(drift + m6.swing(p)[:, 0] * z), ms]; R = e.returns(p if pr is None else pr, i0, i1); return [e.wealth(e.positions(f, i0, i1, .5, "relative", 1, lag=1 + x), R)[-1] for x in range(6)]
    h = {c: e.hold(D[c][0], i0, i1, "BTC", e.COST[0])[-1] for c in AL}; q = {(c, k, g): (x, y) for (c, k, g), x, y in RD}; tr = {s: {c: np.mean([o[c] for (k, s_), o in P4 if s_ == s], 0) for c in AL} for s in range(4)}
    old = [v for a, v in pd.read_pickle(H / "waveb.pkl") if a[1] == "pool"]; print("trees as before:", {c: bool(np.allclose(np.mean([o[c] for o in old], 0), tr[0][c])) for c in CO})
    show = lambda n, c, l: print(f"{n:34s}{c}  end {l[0]:9.0f}  x{l[0] / h[c]:5.2f}  with delays x{gm([x / h[c] for x in l]):5.2f}  late {[round(x / 1e6, 2) for x in l]}")
    print("\nXRP, OWN DATA, not looked at before; hold", round(h["xrp"])); x, y = q["xrp", 0, "USD"]; Z = {"RHYTHM B": x, "DOLLAR": y, "RHYTHM B + DOLLAR": (x + y) / 2, "TREES THREE COINS": tr[0]["xrp"]}; [show(n, "xrp", ends("xrp", z)) for n, z in Z.items()]
    print("\nBITCOIN'S POSITIONS ON OTHER COINS"); p = D["btc"][0]; x, y = q["btc", 0, "USD"]; ZB = {"RHYTHM B": x, "RHYTHM B + DOLLAR": (x + y) / 2, "TREES THREE COINS": tr[0]["btc"]}
    for c in ("eth", "ltc", "xrp", "bch", "xlm"):
        n = np.load(m7.PSM / f"round4/shared-data/{c}-1h.npz"); s = pd.Series(n["close"], n["ts"]); s = s[~s.index.duplicated()].sort_index(); need = np.array([int(t.timestamp()) - 3600 for t in (p.index + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC")]); i = np.searchsorted(s.index.values, need, side="right") - 1; pr = p.copy(); pr["BTC"] = np.where(i >= 0, s.values[i], np.nan); j = max(i0, int(np.flatnonzero(np.isfinite(pr.BTC.values))[0])); h[c] = e.hold(pr, j, i1, "BTC", e.COST[0])[-1]; print(c, "hold", round(h[c]), "from", pr.index[j].date()); R = e.returns(pr, i0, i1); dr = D["btc"][2]
        for n_, z in ZB.items(): f = np.c_[np.expm1(dr + m6.swing(p)[:, 0] * z), ms]; show("  " + n_, c, [e.wealth(e.positions(f, i0, i1, .5, "relative", 1, lag=1 + x)[j - i0:], R[j - i0:])[-1] for x in range(6)])
    print("\nOTHER REFIT DAYS, RHYTHM B + DOLLAR, nine:"); [print(c, sorted(round(ends(c, (q[c, k, "USD"][0] + q[c, k, "USD"][1]) / 2)[0] / h[c], 2) for k in range(9))) for c in AL]
    print("OTHER SEEDS, TREES THREE COINS, four sets:"); [print(c, [round(ends(c, tr[s][c])[0] / 1e6, 2) for s in range(4)], "with delays x", [round(gm([x / h[c] for x in ends(c, tr[s][c])]), 2) for s in range(4)]) for c in AL]
    print("RHYTHM B TOGETHER WITH EACH GROUP, factor with delays: Bitcoin, ether, litecoin, all"); T = {g: [gm([x / h[c] for x in ends(c, (q[c, 0, g][0] + q[c, 0, g][1]) / 2)]) for c in CO] for g in m7.ALL7}; T["DOLLAR"] = [gm([x / h[c] for x in ends(c, (q[c, 0, "USD"][0] + q[c, 0, "USD"][1]) / 2)]) for c in CO]; T["rhythm alone"] = [gm([x / h[c] for x in ends(c, q[c, 0, "USD"][0])]) for c in CO]
    [print(f"  {g:14s}", [round(x, 2) for x in v], round(gm(v), 2)) for g, v in sorted(T.items(), key=lambda x: -gm(x[1]))]
    # exits
    print("\nWHEN THE MODELS LEFT EACH COIN (RHYTHM B + DOLLAR)"); 
    for c in AL:
        z = (q[c, 0, "USD"][0] + q[c, 0, "USD"][1]) / 2; pp, E, drift = D[c]; pos = e.positions(np.c_[np.expm1(drift + m6.swing(pp)[:, 0] * z), ms], i0, i1, .5, "relative", 1); k = np.flatnonzero(np.r_[True, pos[1:] != pos[:-1]]); ix = pp.index[i0:i1]; v = pp.BTC.values[i0:i1 + 1]; print(c, [(str(ix[a].date()), str(ix[b].date()) if b < len(ix) else "today", f"coin {v[min(b, len(v) - 1)] / v[a] - 1:+.0%}") for a, b in zip(k, np.r_[k[1:], len(pos)]) if pos[a] == 1])
