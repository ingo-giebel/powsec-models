"""Checks written AFTER the deciding run (exploratory, never for a verdict).
usage: extra.py   (reads run1/forecasts.npz and out/real; writes out/real/extra-checks.json)
1. Implied volatility: HAR + DVOL against the published formula and others, period B.
2. RMSE of realized variance against HAR-RV with and without the five days of largest error.
3. What the gate learned: weights by weekday of the target day and by the size of the last day.
"""
import glob
import json
import os

import numpy as np

import combine
import prep

ROOT = prep.ROOT
z = np.load(os.path.join(ROOT, "run1", "forecasts.npz"))
models, days = list(z["models"]), z["origin"]
c = prep.get("real")["btc"]
out = {"note": "written after the deciding run; raw p values; exploratory"}


def series(h, m):
    return z[f"forecast__{h}"][:, models.index(m)]


dv = {}
for h, hor in (("gk1", 1), ("gk7", 7)):
    y = z[f"outcome__{h}"]
    B = (days >= "2023-01-01") & np.isfinite(y)
    L = {m: combine.qlike(y[B], series(h, m)[B]) for m in ("published formula", "HAR + DVOL", "HAR, same window (no DVOL)", "C7", "C3", "C3 recalibrated (no DVOL)", "HAR-RV", "HAR two regimes", "Average of eight", "C4")}
    r = {"days": int(B.sum()), "loss": {m: float(v.mean()) for m, v in L.items()}}
    for a, b in (("HAR + DVOL", "published formula"), ("HAR, same window (no DVOL)", "published formula"), ("HAR + DVOL", "HAR, same window (no DVOL)"), ("HAR + DVOL", "HAR two regimes"),
                 ("HAR + DVOL", "Average of eight"), ("HAR + DVOL", "C4"), ("HAR + DVOL", "C3"), ("C7", "C3 recalibrated (no DVOL)")):
        d = L[b] - L[a]
        r[f"{a} vs {b}"] = {"gain_pct": float(100 * d.mean() / L[b].mean()), "p": combine.p_one_sided(d, hor)[0]}
    dv[h] = r
out["implied_volatility_period_B"] = dv
rm = {}
for h in ("rv1", "rv7"):
    y = z[f"outcome__{h}"]
    AB = (days >= "2020-01-01") & np.isfinite(y)
    rm[h] = {}
    for m in ("C1", "C2", "C3", "C4", "C5", "C6", "ols", "HAR two regimes", "Average of eight", "harconv-8", "lin-img", "img-s", "img-m"):
        e1, e0 = (y - series(h, m))[AB] ** 2, (y - series(h, "HAR-RV"))[AB] ** 2
        top = np.argsort(e0 + e1)[::-1][:5]
        keep = np.ones(AB.sum(), bool)
        keep[top] = False
        Bm = days[AB] >= "2023-01-01"
        rm[h][m] = {"rmse_gain_vs_HAR-RV_pct": float(100 * (1 - np.sqrt(e1.mean() / e0.mean()))), "without_5_largest_error_days_pct": float(100 * (1 - np.sqrt(e1[keep].mean() / e0[keep].mean()))),
                    "period_A_pct": float(100 * (1 - np.sqrt(e1[~Bm].mean() / e0[~Bm].mean()))), "period_B_pct": float(100 * (1 - np.sqrt(e1[Bm].mean() / e0[Bm].mean()))),
                    "the_5_days": [str(d) for d in days[AB][top]], "share_of_HAR-RV_squared_error_in_them": float(e0[top].sum() / e0.sum())}
out["rmse_realized_variance"] = rm
W, st = [], []
di = {d: i for i, d in enumerate(c["days"])}
for path in sorted(glob.glob(os.path.join(prep.OUT, "real", "gate-16@????.npz"))):
    g = np.load(path)
    W.append(g["gate_w"])
    st += [di[d] for d in g["days"]]
W, st = np.concatenate(W), np.array(st)
late = np.array([c["days"][i] >= "2020-01-01" for i in st])
W, st = W[late], st[late]
tom = (c["wd"][st] + 1) % 7
s0 = c["static"][st, 0]
q = np.quantile(s0, [1 / 3, 2 / 3])
gate = {"models": list(prep.GATE)}
for k, h in enumerate(prep.HEADS):
    gate[h] = {lab: W[m][:, k].mean(0).round(3).tolist() for lab, m in (("target Mon-Fri", tom < 5), ("target Saturday", tom == 5), ("target Sunday", tom == 6),
                                                                   ("last day calm against its 30-day level (lowest third)", s0 < q[0]), ("middle third", (s0 >= q[0]) & (s0 < q[1])), ("last day wild (highest third)", s0 >= q[1]))}
    gate[h]["sd_of_each_weight_over_days"] = W[:, k].std(0).round(3).tolist()
gate["largest_single_weight"] = float(W.max())
out["gate_weights"] = gate
json.dump(combine.clean(out), open(os.path.join(prep.OUT, "real", "extra-checks.json"), "w"), indent=1)
print(json.dumps(combine.clean(out["rmse_realized_variance"]["rv7"]), indent=0)[:1500])
