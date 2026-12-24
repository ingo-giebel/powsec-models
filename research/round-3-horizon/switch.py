"""Exploratory: difficulty model against a two-step simple rule.

The rule uses 'known part' until b blocks are found, then 'pace'. b is chosen on
Bitcoin adjustments before July 2016 only and is then kept, also for Litecoin.
"""
import numpy as np
from scipy import stats
import common as c, forecast as fc, part2

def errors(epochs, closes, first):
    t = fc.difficulty(epochs, closes, first)
    t = t[t["actual"].notna()].copy()
    for k in ("no change", "known part", "pace", "model"):
        t[k] = (t[k] - t["actual"]).abs()
    return t

def per_epoch(t, b):
    t = t.assign(switch=np.where(t["blocks"] >= b, t["pace"], t["known part"]))
    return t.groupby("epoch")[["known part", "pace", "switch", "model"]].mean()

be, bc = c.btc_blocks()
early = errors(be, bc, min(be))
early = early[early["epoch"] < 207]
grid = range(100, 2000, 100)
score = {b: per_epoch(early, b)["switch"].mean() for b in grid}
b = min(score, key=score.get)
ends = {k: be[k + 1][1] for k in be if k + 1 in be}
cut = min(k for k in ends if ends[k] >= fc.seconds("2023-01-01"))
bt = errors(be, bc, 207)
le, lc = c.chain(part2.load("LTC", "blocks"), part2.load("LTC", "anchor")["height"], part2.load("LTC", "adjustments"), 4)
sets = {"Bitcoin 2016-07 to 2022-12": bt[bt["epoch"] < cut], "Bitcoin 2023-01 to 2026-12": bt[bt["epoch"] >= cut],
        "Bitcoin all": bt, "Litecoin 2016-07 to 2026-12": errors(le, lc, 505)}
out = {"switch_after_blocks": b, "development_epochs": int(early["epoch"].nunique()), "development_scores": score}
for name, t in sets.items():
    m = per_epoch(t, b)
    d = m["switch"] - m["model"]
    out[name] = {"epochs": len(m), "mean_error": m.mean().to_dict(), "gain_over_switch_percent": 100 * (1 - m["model"].mean() / m["switch"].mean()),
                 "p_wilcoxon": float(stats.wilcoxon(d, alternative="greater").pvalue), "p_bootstrap": c.bootstrap_p(d, 4)}
    print(name, out[name])
print("switch after", b, "blocks;", out["development_epochs"], "epochs")
c.dump("switch.json", out)
