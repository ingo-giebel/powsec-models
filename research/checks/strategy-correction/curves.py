"""Curves of the figure in the paper: what 100,000 dollars became, at every fifth trading day and on the last one. Halving models as corrected (1,461 days). Also the lead over holding Bitcoin inside and outside the two common falls."""
import causal as c, json, numpy as np, pandas as pd, m6, models as M5, engine as e, run6 as r
from causal import HERE, PSM
R5, R6 = pd.read_pickle(HERE / "causal.pkl"); d5 = pd.read_pickle(PSM / "round5/strategy/full.pkl"); d6 = pd.read_pickle(PSM / "round6/full.pkl"); bags = pd.read_pickle(PSM / "round6/bags.pkl"); w2 = pd.read_pickle(PSM / "round6/wave2.pkl"); fixed = json.load(open(HERE / "causal.json"))
p = d5["p"]; a0, i0, i1 = r.ix(p, "2016-01-04"), r.ix(p, "2020-01-02"), len(p) - 1; o = i0 - a0; R = e.returns(p, i0, i1); sg = m6.swing(p)[:, 0]; H = r.holds(p, i0, i1); day = p.index[i0:i1 + 1]
F = {k: np.log1p(d5["F"][k]).copy() for k in M5.MODELS[1:-1]}
for (mode, k), v in R5.items():
    if mode == "fixed": F[k][:, 0] = v
base = e.positions(np.expm1(np.mean(list(F.values()), 0)), a0, i1, .5, "relative", 1)
tree = e.positions(np.mean([np.c_[np.expm1(d6["drift"] + sg * R6["fixed", b][1]), bags[b][0]["CYCLE"][:, 1]] for b in range(9)], 0), a0, i1, .5, "relative", 1)
P = {"All data and the halving": tree, "Learned four-year rhythm": pd.read_pickle(PSM / "round6/rhythm6.pkl")["pos"], "Market stress and credit": w2["P"]["BAG RISK"], "Chosen on 2016 to 2019": base}
W = {k: e.wealth(q[o:], R) for k, q in P.items()}; assert np.isclose(W["All data and the halving"][-1], fixed["all data + halving (trees)"]["fixed"]["final"]) and np.isclose(W["Chosen on 2016 to 2019"][-1], fixed["baseline (frozen setting)"]["fixed"]["final"])
out = ((day[1:].year != 2022) & (day[1:] < "2025-10-01")); lead = {k: np.diff(np.log(w)) - np.log1p(R[:, 0]) for k, w in W.items()}
# main model 2 of the second test as planned: one run, the first of the nine
def planned(mode): fc = bags[0][0]; z = lambda v: (np.log1p(v[:, 0]) - d6["drift"]) / sg; f = np.c_[np.expm1(d6["drift"] + sg * (z(fc["WITH CALENDAR"]) + (R6[mode, 0][0] - z(fc["CYCLE"])) / 8)), fc["CYCLE"][:, 1]]; return e.positions(f, a0, i1, .5, "relative", 1)[o:]
def chance(q): x = r.shifts(q, R); w = e.wealth(q, R); return dict(final=round(float(w[-1])), trades=int((np.diff(q) != 0).sum()), largest_fall=round(float((w / np.maximum.accumulate(w) - 1).min()), 4), p_shifts=round(float((1 + (x >= w[-1]).sum()) / (1 + len(x))), 4))
assert (planned("old") == d6["P"]["WITH CALENDAR"][o:]).all(); single = {"as run": chance(planned("old")), "1,461 days": chance(planned("fixed")), "main model 1, without the halving": chance(d6["P"]["NO CALENDAR"][o:])}
W |= {"Bitcoin held": H["BTC"], "World shares held": H["MSCI"]}; pick = sorted({*range(0, len(day), 5), len(day) - 1})
json.dump(dict(unit="dollars", start=str(day[0].date()), end=str(day[-1].date()), dates=[str(day[i].date()) for i in pick], values={k: [round(float(w[i])) for i in pick] for k, w in W.items()}, final={k: round(float(w[-1])) for k, w in W.items()}, trades={k: int((np.diff(q[o:]) != 0).sum()) for k, q in P.items()}, largest_fall={k: round(float((w / np.maximum.accumulate(w) - 1).min()), 4) for k, w in W.items()},
    second_test_main_models=single,
    lead_over_holding={k: dict(all=round(float(np.exp(x.sum())), 3), in_2022_and_since_october_2025=round(float(np.exp(x[~out].sum())), 3), other_days=round(float(np.exp(x[out].sum())), 3)) for k, x in lead.items()}), open(HERE / "curves.json", "w"), indent=1)
print(open(HERE / "curves.json").read()[-1500:])
