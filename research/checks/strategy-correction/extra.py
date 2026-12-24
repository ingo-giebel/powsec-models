"""Audit findings 1 (rounding), 3 (choice in January) and the counts that differ from mine, checked with own code."""
import causal as c, numpy as np, pandas as pd, m6, rhythm6, models as M5, engine as e, run6 as r
from causal import HERE, PSM
d5 = pd.read_pickle(PSM / "round5/strategy/full.pkl"); d6 = pd.read_pickle(PSM / "round6/full.pkl"); w2 = pd.read_pickle(PSM / "round6/wave2.pkl"); p, f = d5["p"], d5["f"]; n = len(p); a0, i0, i1 = r.ix(p, "2016-01-04"), r.ix(p, "2020-01-02"), n - 1; o = i0 - a0; R = e.returns(p, i0, i1)
# 1. the same cycle input, only rounded differently (whole days divided by whole days)
j = np.searchsorted(c.H.values, p.index.values, side="right") - 1; a = 2 * np.pi * (p.index - c.H[j]).days.values / (c.H[j + 1] - c.H[j]).days.values; new = np.c_[np.sin(a), np.cos(a)]; print("largest difference of the input", np.abs(new - f[["sin", "cos"]].values).max())
keep = c.phases; c.phases = lambda cal, mode, old: (lambda t: new); _, v = c.five(("old", "boosting")); c.phases = keep
F = np.log1p(d5["F"]["average"]); F[:, 0] += (v - np.log1p(d5["F"]["boosting"][:, 0])) / 9; pos = e.positions(np.expm1(F), a0, i1, .5, "relative", 1); base = e.positions(d5["F"]["average"], a0, i1, .5, "relative", 1); print("baseline", round(e.wealth(base[o:], R)[-1]), "with other rounding", round(e.wealth(pos[o:], R)[-1]), "days changed", int((pos[o:] != base[o:]).sum()))
# 3. rhythm: period chosen from outcomes known on the last trading day of December
src = (PSM / "round6/code/rhythm6.py").read_text(); assert src.count("(known <= t1) & ok") == 1; ns = {"__name__": "strict"}; exec(compile(src.replace("(known <= t1) & ok", "(known <= t1 - 1) & ok"), "rhythm6-strict", "exec"), ns); ms = w2["avg"]["RISK"][:, 1]
for nm, fn in (("as built", rhythm6.rhythm), ("strict December", ns["rhythm"])): q, Ts, *_ = fn(p, d6["drift"], ms); print("rhythm", nm, round(e.wealth(q[o:], R)[-1]), Ts)
# counts since 2016 and since 2020
R5, R6 = pd.read_pickle(HERE / "causal.pkl"); sg = m6.swing(p)[:, 0]; x = np.mean([np.c_[np.expm1(d6["drift"] + sg * R6["fixed", b][1]), pd.read_pickle(PSM / "round6/bags.pkl")[b][0]["CYCLE"][:, 1]] for b in range(9)], 0); q = e.positions(x, a0, i1, .5, "relative", 1); old = w2["P"]["BAG BOOSTING cal"]; print("trees, 1,461 days: position days changed since 2016", int((q != old).sum()), "since 2020", int((q[o:] != old[o:]).sum()))
for k in ("BAG WITH CALENDAR", "BAG NO CALENDAR"): print(k, "mean of nine", round(e.wealth(w2["P"][k][o:], R)[-1]), "| single run", round(e.wealth(d6["P"][k[4:]][o:], R)[-1]))
# where the lead is made: growth against Bitcoin per year, corrected baseline and trees
yr = p.index[i0:i1].year; b5 = np.mean([np.log1p(d5["F"][k][:, 0]) if ("fixed", k) not in R5 else R5["fixed", k] for k in M5.MODELS[1:-1]], 0); m5 = np.log1p(d5["F"]["average"][:, 1]); cb = e.positions(np.expm1(np.c_[b5, m5]), a0, i1, .5, "relative", 1)
for nm, z in (("baseline corrected", cb), ("trees corrected", q)):
    lw = np.diff(np.log(e.wealth(z[o:], R))) - np.log1p(R[:, 0]); print(nm, round(e.wealth(z[o:], R)[-1]), "factor against Bitcoin per year", {int(y): round(float(np.exp(lw[yr == y].sum())), 2) for y in np.unique(yr)})
    out = (p.index[i0:i1] < "2022-01-01") | ((p.index[i0:i1] >= "2023-01-01") & (p.index[i0:i1] < "2025-10-01")); print("   without 2022 and without the time since October 2025:", round(float(np.exp(lw[out].sum())), 2))
