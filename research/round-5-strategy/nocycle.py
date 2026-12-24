"""The frozen choice (average, 50% relative, daily) and a new choice on 2016 to 2019, both without the halving cycle, all other models included."""
import json, pandas as pd, robust as r, engine as e, numpy as np
M = r.M; d = pd.read_pickle("full.pkl"); p = d["p"]; f = d["f"].drop(columns=["sin", "cos"]); M.JOBS = 4
M.MODELS = [m for m in M.MODELS if m != "cycle"]; F = M.forecasts(p, f); pd.to_pickle(F, "nocycle.pkl")
o = r.pick(p, F, M.MODELS); i0, i1 = r.ix(p, "2020-01-02", "left"), r.ix(p, "2026-12-27", "right"); R = e.returns(p, i0, i1); pos = e.positions(F["average"], i0, i1, .5, "relative", 1); w = e.wealth(pos, R)
o["frozen setting"] = e.stats(w, pos); json.dump(o, open("nocycle.json", "w"), default=float, indent=1)
for k, v in o.items(): print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
# and holding with only the cycle: calendar rule fixed by the three earlier cycles is not needed; the regression on the cycle alone is in results.json
