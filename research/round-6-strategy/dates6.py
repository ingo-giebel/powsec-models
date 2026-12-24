import json, numpy as np, pandas as pd, m6, engine as e, run6 as r
d = pd.read_pickle(m6.HERE / "full.pkl"); p, P, a0, i1 = d["p"], d["P"], d["a0"], d["i1"]; i0 = r.ix(p, "2020-01-02"); o = i0 - a0; R = e.returns(p, i0, i1); idx = p.index[i0:i1]; yr = idx.year
print("GAIN PER YEAR, factor against holding Bitcoin"); T = {}
for k in P: w = e.wealth(P[k][o:], R); g = np.diff(np.log(w)) - np.log1p(R[:, 0]); T[k] = {y: np.exp(g[yr == y].sum()) for y in range(2020, 2027)}
print(pd.DataFrame(T).T.round(2).to_string())
for k in ("CYCLE", "RISK", "MONEY no cal", "MONEY cal", "NO CALENDAR", "ECONOMY", "RATES", "LIQ", "PLUS ridge"):
    q = P[k][o:]; c = np.flatnonzero(np.r_[True, q[1:] != q[:-1]]); s = [(idx[a].date(), "BMT"[q[a]], (b - a), round(float(np.log1p(R[a:b, q[a]]).sum() - np.log1p(R[a:b, 0]).sum()), 2)) for a, b in zip(c, np.r_[c[1:], len(q)])]
    out = [x for x in s if x[1] != "B"]; out.sort(key=lambda x: -abs(x[3])); print(k, "| stays out of Bitcoin:", len(out), "| useful", sum(x[3] > 0 for x in out), "| largest (start, asset, days, log gain):", [(str(x[0]), x[1], x[2], x[3]) for x in out[:7]])
# later trades and costs
for k in ("RISK", "MONEY no cal", "NO CALENDAR", "WITH CALENDAR", "CYCLE", "PLUS ridge", "MONEY cal"):
    q = P[k][o:]; print(k, "trade later by 1, 4, 20 days:", [round(e.wealth(P[k][o - z:len(P[k]) - z], R)[-1] / 1e6, 2) for z in (0, 1, 4, 20)], "costs x0, x2, x5:", [round(e.wealth(q, R, e.COST * z)[-1] / 1e6, 2) for z in (0, 2, 5)])
