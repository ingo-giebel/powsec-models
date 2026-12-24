"""Part A: reliable indicators, against chance; common relations of the coins; values before the great falls."""
import json, numpy as np, pandas as pd, m7, m6, models as M5
from scipy.stats import rankdata
P = [("2012-01-01", "2015-12-31"), ("2016-01-01", "2019-12-31"), ("2020-01-01", "2022-12-31"), ("2023-01-01", "2026-12-31")]
def outcome(p): y, known = M5.outcomes(p); return (y[:, 0] - y[:, 1]) / m6.swing(p)[:, 0], known
def corr(X, v, rows):
    o = np.full(X.shape[1], np.nan)
    for j in range(X.shape[1]):
        k = rows & np.isfinite(X[:, j]) & np.isfinite(v)
        if k.sum() >= 250 and np.ptp(X[k, j]) > 0: o[j] = np.corrcoef(rankdata(X[k, j]), rankdata(v[k]))[0, 1]
    return o
def table(p, E, v, known):
    ix = p.index; R = []
    for a, b in P: end = np.searchsorted(ix.values, np.datetime64(b), side="right"); R.append(corr(E.values, v, (ix >= a) & (ix <= b) & (known < end)))
    return np.array(R)
def reliable(R): n = np.isfinite(R).sum(0); s = np.sign(np.nansum(np.sign(R), 0)); return (n >= 3) & np.where(np.isfinite(R), (np.sign(R) == s) & (np.abs(R) >= .05), True).all(0)
if __name__ == "__main__":
    A = pd.read_pickle(m7.HERE / "full7.pkl")["A"]; T = {}; out = {}
    for c, (p, E, _) in A.items():
        E = E[[x for x in E if not x.startswith("MSCI.")]]; v, known = outcome(p); R = table(p, E, v, known); ok = reliable(R); T[c] = pd.DataFrame(R.T, E.columns, ["12-15", "16-19", "20-22", "23-26"]).assign(ok=ok)
        fin = np.flatnonzero(np.isfinite(v)); n = len(fin); rng = np.random.default_rng(7); cnt = []; w = pd.DataFrame(E).rank().values                                              # chance: outcomes moved in a circle
        for s in rng.integers(250, n - 250, 200): q = v.copy(); q[fin] = np.roll(v[fin], s); cnt.append(int(reliable(table(p, E, q, known)).sum()))
        cnt = np.array(cnt); out[c] = dict(reliable=int(ok.sum()), of=int((np.isfinite(R).sum(0) >= 3).sum()), chance_mean=float(cnt.mean()), chance95=float(np.quantile(cnt, .95)), p=float((1 + (cnt >= ok.sum()).sum()) / 201)); print(c, out[c])
        print(T[c][ok].drop(columns="ok").round(2).assign(m=T[c][ok].drop(columns="ok").mean(axis=1).round(2)).sort_values("m").to_string())
    W = {c: T[c].drop(columns="ok").mean(axis=1) for c in T}; print("agreement of the relations between coins (rank correlation over inputs)"); print(pd.DataFrame({c: {d: round(W[c].corr(W[d], method="spearman"), 2) for d in W} for c in W}))
    late = {c: T[c][["20-22", "23-26"]].mean(axis=1) for c in T}; early = {c: T[c][["12-15", "16-19"]].mean(axis=1) for c in T}; print("does the past relation predict the later one? rank correlation 12-19 against 20-26:", {c: round(early[c].corr(late[c], method="spearman"), 2) for c in T}, "| 20-22 against 23-26:", {c: round(T[c]["20-22"].corr(T[c]["23-26"], method="spearman"), 2) for c in T})
    al = T["btc"].ok & T["eth"].ok & T["ltc"].ok; print("reliable for all three:", list(al[al].index)); two = T["btc"].ok & (T["eth"].ok | T["ltc"].ok); print("Bitcoin and one other:", list(two[two].index))
    p, E, _ = A["btc"]; Z = (E - E.rolling(1260, min_periods=250).mean()) / E.rolling(1260, min_periods=250).std(); ev = ["2013-12-04", "2017-12-18", "2021-04-14", "2021-11-08", "2025-10-06"]
    M = pd.DataFrame({d: Z[pd.Timestamp(d) - pd.Timedelta(days=30):d].mean() for d in ev}); M["same"] = (np.sign(M).sum(axis=1).abs() == M.notna().sum(axis=1)) & (M.notna().sum(axis=1) >= 4); M["min"] = M[ev].abs().min(axis=1); print("same direction before all great falls (z against five years)"); print(M[M.same & (M["min"] > .3)].round(1).sort_values("min", ascending=False).to_string())
    pd.to_pickle(dict(T=T, M=M, out=out), m7.HERE / "ind7.pkl"); json.dump(out, open(m7.HERE / "ind7.json", "w"), indent=1)
