"""After the first run, exploratory: which rule, coin and day decide the failures?"""
import sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
import common as c, forecast as fc, part2
from fetch import COINS
warnings.filterwarnings("ignore")
if __name__ == "__main__":
    out = {}
    with ProcessPoolExecutor(6) as pool:
        tasks = list(pool.map(part2.coin_scores, [(k, s, a, True, True) for k, (s, a) in COINS.items()]))
    for target in ("swing 1 d", "swing 7 d", "fall 10% 7 d"):
        h = part2.HORIZON[target]
        tables = {k: s[target][0] for k, s, _ in tasks}
        pooled = part2.pool(tables)
        out[target] = {"rules": {}, "largest_days": {}}
        print("\n", target)
        for r in [k for k in pooled if k != "model"]:
            d = pooled[r] - pooled["model"]
            nw, bo = fc.p_better(d.to_numpy(), h), c.bootstrap_p(d.to_numpy(), 28)
            out[target]["rules"][r] = {"gain_percent": 100*(1-pooled["model"].mean()/pooled[r].mean()), "p_newey_west": nw, "p_bootstrap": bo}
            print(f"  {r:22} gain {100*(1-pooled['model'].mean()/pooled[r].mean()):6.1f}% NW {nw:.2g} boot {bo:.2g} largest day {d.abs().idxmax()} share of sum {d.abs().max()/d.sum():.2f}")
        for k, t in tables.items():
            top = t.max(axis=1).nlargest(3)
            out[target]["largest_days"][k] = {day: t.loc[day].round(3).to_dict() for day in top.index}
            print("  ", k, {day: (round(v, 1), t.loc[day].idxmax()) for day, v in top.items()}, "model max", round(t.model.max(), 1))
    flats = {}
    for k, (s, a) in COINS.items():
        m, log = part2.market_of(k, s, a)
        flats[k] = {"at_floor": [m.days[i] for i in np.flatnonzero(m.var <= 1.0001e-7)], "smallest": [(m.days[i], float(m.var[i])) for i in np.argsort(m.var)[:3]], "log": log}
        print(k, flats[k]["at_floor"], flats[k]["smallest"]); [print("    ", x) for x in log]
    out["candles"] = flats
    c.dump("diagnosis.json", out)
