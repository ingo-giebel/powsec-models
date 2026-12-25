"""Round 12: data for the figures: one hundred years of falls, trained networks before and after they rebuilt themselves, the six collapses of the World."""
import sys; sys.argv = [sys.argv[0], "test"]
from run12 import *
from data12 import load
from table12 import alive
ind, mk, rf, reg = load(); m = mk.cumsum(); dd = np.expm1(m - m.cummax()).resample("ME").min(); I = json.load(open(HERE / "info12-test.json")); H_ = json.load(open(HERE / "history12.json")); g = I["REWIRING|2025|0"]; a, b = (np.array(g[k][0]) for k in ("before", "after")); e = [I[f"EVOLUTION|2025|{r}"] for r in range(3)]
out = dict(months=[d.strftime("%Y-%m") for d in dd.index], below_high=[round(float(x), 4) for x in dd], falls=H_["US"]["20"], falls_10=len(H_["US"]["10"]), falls_30=len(H_["US"]["30"]), years=round((m.index[-1] - m.index[0]).days / 365.25, 1), collapse_by_quintile=H_["collapse_by_quintile"], return_by_quintile=H_["next_quarter_return_by_quintile"], swing_by_quintile=H_["next_month_swing_by_quintile"],
    rewiring=dict(connections=g["connections"], possible=g["possible"], moved=g["rewired"], kept=g["kept"], inputs_before=a.sum(1).tolist(), inputs_after=b.sum(1).tolist(), units_before=a.sum(0).tolist(), units_after=b.sum(0).tolist(), first=a.tolist(), last=b.tolist()), evolution=dict(history=[x["history"] for x in e], best=[alive(x["best"]) for x in e], connections=[x["connections"][0] for x in e]), growing=I["GROWING|2005|0"], plastic=np.mean([I[f"PLASTIC|None|{r}"]["replaced"] for r in range(3)]))
json.dump(out, open(HERE / "textbook12.json", "w"), indent=None, separators=(",", ":")); print({k: (v if len(str(v)) < 200 else "...") for k, v in out.items()}, g["kept"], a.sum(), b.sum(), (a * b).sum())
