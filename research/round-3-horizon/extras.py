"""Exploratory notes for the report (no claims): Litecoin epochs, fee misses, persistence."""
import warnings
import numpy as np, pandas as pd
import common as c, forecast as fc, part1, part2
from fetch import COINS
warnings.filterwarnings("ignore")
out = {}
e, s = c.chain(part2.load("LTC","blocks"), part2.load("LTC","anchor")["height"], part2.load("LTC","adjustments"), 4)
t = fc.difficulty(e, s, 505); t = t[t.actual.notna()]
R = ["no change","known part","pace"]
err = t[R+["model"]].sub(t.actual, axis=0).abs(); m = err.groupby(t.epoch).mean()
from scipy import stats
d = m["known part"] - m["model"]
snap = set()
H = np.array([e[k][0] for k in sorted(e)]); K = sorted(e)
for _, h, _ in s:
    j = np.searchsorted(H, h, "right") - 1
    if j >= 0 and 1001 <= h - H[j] + 1 < 1301: snap.add(K[j])
prev = np.array([k - 1 in snap for k in m.index])
out["litecoin"] = {"epochs": len(m), "share_model_better_than_known_part_percent": 100*float((d>0).mean()), "median_advantage_points": float(d.median()), "mean_advantage_points": float(d.mean()),
  "wilcoxon_per_rule": {r: float(stats.wilcoxon(m[r]-m["model"], alternative="greater").pvalue) for r in R},
  "share_with_snapshot_in_previous_epoch_percent": 100*float(prev.mean()),
  "gain_with_snapshot_percent": 100*(1-m[prev]["model"].mean()/m[prev]["known part"].mean()), "gain_without_percent": 100*(1-m[~prev]["model"].mean()/m[~prev]["known part"].mean()),
  "closes_per_epoch": float(err.groupby(t.epoch).size().mean())}
# fees: bias and typical miss per coin
out["fees"] = {}
for k in COINS:
    mk, _ = part2.market_of(k, *COINS[k]); f, n = part2.fees_of(k, mk.days)
    out["fees"][k] = {}
    for h in (1, 7):
        g = fc.fee_forecasts(mk, f, n, h, range(500, len(f))); y = np.log(fc.later_mean(f, h)); r = np.arange(500, len(f)-h)
        q = {a: v[r]-y[r] for a, v in g.items()}
        out["fees"][k][h] = {"mean_log_error": {a: float(v.mean()) for a, v in q.items()}, "mean_abs_log_error": {a: float(np.abs(v).mean()) for a, v in q.items()},
          "share_of_squared_advantage_from_top_1_percent_days": float(np.sort(q["last day"]**2-q["model"]**2)[::-1][:len(r)//100].sum()/(q["last day"]**2-q["model"]**2).sum())}
# persistence of the Bitcoin loss differences: days per independent day at h = 1
out["persistence"] = {}
_, T1 = part1.loss_tables(1)
for tg, best in (("swing","30-day mean"),("range","last 365 returns"),("fall A","last 365 days"),("fees","last day")):
    days, L, _ = T1[tg]; a, b = days.index("2016-07-01"), days.index("2026-10-23"); x = (L[best]-L["model"])[a:b+1]
    x = x-x.mean(); v = x@x
    out["persistence"][tg] = {"lag1": float(x[1:]@x[:-1]/v), "variance_inflation_60_lags": float(1+2*sum((1-j/61)*(x[j:]@x[:-j])/v for j in range(1,61)))}
c.dump("extras.json", out)
import json; print(json.dumps(c.read(c.ROOT/"extras.json"), indent=1))
