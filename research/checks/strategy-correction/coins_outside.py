"""Audit finding 6: lead of the two rhythm rules over holding, with and without the two common falls (2022; October 2025 onward). Positions from the stored round 7 programs, split by day here."""
import causal, sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, str(causal.PSM / "round7/code"))
import numpy as np, pandas as pd, m6, m7, run7 as q7, engine as e, run6 as r
D = pd.read_pickle(m7.HERE / "xrp7.pkl")["A"]; ms = pd.read_pickle(m6.HERE / "wave2.pkl")["avg"]["RISK"][:, 1]; pb, _, drift = D["btc"]; T = q7.periods(pb, drift)[0]; i0, i1 = r.ix(pb, "2020-01-02"), len(pb) - 1; day = pb.index[i0 + 1:i1 + 1]; out = (day.year != 2022) & (day < "2025-10-01"); keep = {}
def price(c):
    if c in D: return D[c][0]
    q = np.load(m7.PSM / f"round4/shared-data/{c}-1h.npz"); s = pd.Series(q["close"], q["ts"]); s = s[~s.index.duplicated()].sort_index(); need = np.array([int(t.timestamp()) - 3600 for t in (pb.index + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC")]); i = np.searchsorted(s.index.values, need, side="right") - 1; p = pb.copy(); p["BTC"] = np.where(i >= 0, s.values[i], np.nan); return p
for c in ("btc", "eth", "ltc", "xrp", "bch", "xlm"):
    p = price(c)
    if c in D:
        E = D[c][1]; rh = q7.rhythm(p, drift, T)[0]; us = q7.ridge(p, E[["RATES.dollar", "RATES.two", "CARRY.gap63"]].set_axis(["USD.a", "USD.b", "USD.c"], axis=1), drift, "USD"); sg = m6.swing(p)[:, 0]; F = [np.c_[np.expm1(drift + sg * z), ms] for z in (rh, (rh + us) / 2)]
        if c == "btc": keep = F
    else: F = keep
    j = max(i0, int(np.flatnonzero(np.isfinite(p.BTC.values))[0])); R = e.returns(p, i0, i1)[j - i0:]; o = out[j - i0:]; row = []
    for f in F:
        G = []
        for x in range(6): w = e.wealth(e.positions(f, i0, i1, .5, "relative", 1, lag=1 + x)[j - i0:], R); g = np.diff(np.log(w)) - np.log1p(R[:, 0]); G.append([g.sum(), g[o].sum()])
        G = np.exp(np.mean(G, 0)); row.append(f"all {G[0]:5.2f}  outside the two falls {G[1]:4.2f}")
    print(c, "| rhythm:", row[0], "| rhythm + dollar:", row[1])
