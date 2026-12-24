"""Lead's own check of lane N: outcomes, published forecasts and rules from the raw files, own loss and test code,
stored corrections of the deciding run (run1/). Nothing is imported from the lane. The networks are not refitted here."""
import json, pickle
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
ROOT = Path(__file__).resolve().parents[2]; L = ROOT / "round4/neural"; RUN = L / "run1"
R = json.loads((RUN / "results.json").read_text()); rng = np.random.default_rng(99)

d = json.loads((ROOT / "forecast-models/round2/bitstamp.json").read_text()); days = [x for x in sorted(d) if x <= "2026-12-22"]
o, h, l, c = np.log(np.array([d[x][:4] for x in days], float)).T; n = len(days); ix = {x: i for i, x in enumerate(days)}
gk = np.maximum(.5 * (h - l)**2 - (2 * np.log(2) - 1) * (c - o)**2, 1e-7); ret = np.r_[np.nan, np.diff(c)]
fwd = lambda x, k: np.array([x[i + 1:i + 1 + k].mean() if i + k < n else np.nan for i in range(n)])
y1, y7, r1 = fwd(gk, 1), fwd(gk, 7), np.r_[np.diff(c), np.nan]
low = np.array([min(l[i + 1:i + 8]) if i + 7 < n else np.nan for i in range(n)]); ev = np.where(np.isfinite(low), np.expm1(low - c) <= -.1, np.nan)
P = {"A": ("2020-01-01", "2022-12-31"), "B": ("2023-01-01", "2026-12-22")}; H = {"S1": 1, "S7": 7, "Q1": 1, "F7": 7, "M1": 1, "M7": 7}
s0 = ix["2015-07-20"]; T = np.arange(ix["2020-01-01"], n); wd = pd.DatetimeIndex(days).weekday.to_numpy(); tom = (wd + 1) % 7

def nw(x, k):
    x = np.asarray(x); m = len(x); u = x - x.mean(); q = max(2 * (k - 1), 7)
    v = (u @ u + 2 * sum((1 - j / (q + 1)) * (u[j:] @ u[:-j]) for j in range(1, q + 1))) / m
    corr = (m + 1 - 2 * k + k * (k - 1) / m) / m; return stats.t.sf(x.mean() / np.sqrt(v / m / corr), m - 1), np.sqrt(v / m)
def boot(x, block=28, draws=9999):
    m = len(x); k = int(np.ceil(m / block)); s = rng.integers(0, m - block + 1, (draws, k)); cs = np.r_[0, np.cumsum(x - x.mean())]
    last = m - (k - 1) * block; b = (cs[s[:, :-1] + block] - cs[s[:, :-1]]).sum(1) + cs[s[:, -1] + last] - cs[s[:, -1]]
    return (1 + (b / m >= x.mean()).sum()) / (draws + 1)
p_of = lambda x, k: max(nw(x, k)[0], boot(x))
def holm(p):
    out, r = {}, 0
    for i, (k, v) in enumerate(sorted(p.items(), key=lambda q: q[1])): r = max(r, (len(p) - i) * v); out[k] = min(1, r)
    return out

# published forecasts, own code, refitted every day
g = pd.Series(np.where(np.arange(n) >= s0, gk, np.nan)); neg = np.minimum(np.nan_to_num(ret), 0); neg[s0] = 0
roll = lambda k: g.rolling(k).mean().to_numpy()
own = {}
for k in (1, 7):
    X = np.column_stack([np.ones(n), *(np.log(roll(j)) for j in (1, 7, 30)), *([(tom == j).astype(float) for j in (5, 6, 0)] if k == 1 else []), neg, pd.Series(neg).rolling(7).sum()])
    Y = np.log(fwd(gk, k)); mean, med = np.full(n, np.nan), np.full(n, np.nan)
    for t in range(s0 + 120, n):
        A, b = X[s0 + 29:t - k + 1], Y[s0 + 29:t - k + 1]; w = np.linalg.solve(A.T @ A, A.T @ b); u = b - A @ w; f = X[t] @ w; mean[t] = np.exp(f + (u @ u - len(u) * u.mean()**2) / (len(b) - A.shape[1]) / 2); med[t] = np.exp(f / 2)
    own[f"S{k}"], own[f"M{k}"] = mean, med
z = r1 / np.sqrt(own["S1"]); q = np.full((n, 2), np.nan); allq = {r: np.full((n, 2), np.nan) for r in ("all days", "all days, weekday", "last 365 days", "last 365 days, weekday")}; we = np.isin(tom, (5, 6))
for t in range(s0 + 250, n):
    v = z[s0:t]; q[t] = np.quantile(v[np.isfinite(v)], (.05, .95)) * np.sqrt(own["S1"][t]); past = np.arange(s0, t); same = past[we[past] == we[t]]
    for r, i in (("all days", past), ("all days, weekday", same), ("last 365 days", past[-365:]), ("last 365 days, weekday", past[-365:][we[past[-365:]] == we[t]])): allq[r][t] = np.quantile(r1[i], (.05, .95))
own["Q1"] = q
lg = np.column_stack([np.log(pd.Series(gk).rolling(k).mean()) for k in (7, 30, 90)]); pf = np.full(n, np.nan)
for t in T:
    i = np.arange(89, t - 6); m, s = lg[i].mean(0), lg[i].std(0); pf[t] = LogisticRegression(max_iter=300).fit((lg[i] - m) / s, ev[i] > 0).predict_proba((lg[[t]] - m) / s)[0, 1]
own["F7"] = pf

# rules, own code
kind = np.where(wd == 5, 1, np.where(wd == 6, 2, 0)); tk = np.where(tom == 5, 1, np.where(tom == 6, 2, 0)); short = np.arange(n) >= s0; exp = g.expanding().mean().to_numpy()
fac = np.array([gk[s0:t + 1][kind[s0:t + 1] == tk[t]].mean() / exp[t] if t >= s0 + 30 else np.nan for t in range(n)])
rules = {"S1": {"last": roll(1), **{str(k): roll(k) for k in (7, 30, 90, 365)}, "all": exp, "7w": roll(7) * fac, "30w": roll(30) * fac, "allw": exp * fac}, "S7": {"last": roll(1), **{str(k): roll(k) for k in (7, 30, 90, 365)}, "all": exp}}
rules["Q1"] = allq; fin = pd.Series(ev).shift(7); rules["F7"] = {"all": fin.expanding(200).mean().to_numpy(), "365": fin.rolling(365).mean().to_numpy()}
vol = np.sqrt(g); med = lambda x, k: x.rolling(k).median().to_numpy(); ae = vol.expanding().median().to_numpy(); fm = np.array([np.median(np.sqrt(gk[s0:t + 1][kind[s0:t + 1] == tk[t]])) / ae[t] if t >= s0 + 30 else np.nan for t in range(n)])
wk = np.sqrt(g.rolling(7).mean()); rules["M1"] = {"last": vol.to_numpy(), **{str(k): med(vol, k) for k in (7, 30, 90, 365)}, "all": ae, "7w": med(vol, 7) * fm, "30w": med(vol, 30) * fm, "allw": ae * fm}
rules["M7"] = {"last": vol.to_numpy(), "week": wk.to_numpy(), **{str(k): med(wk, k) for k in (30, 90, 365)}, "all": wk.expanding(30).median().to_numpy()}

# against the lane's prepared arrays
prep = pickle.load(open(L / "out/prep-real.pkl", "rb"))["btc"]; assert prep["days"] == days
base = np.column_stack([own["S1"], own["S7"], own["Q1"], own["F7"], own["M1"], own["M7"]]); rel = np.abs(base[T] / prep["base"][T] - 1).max(0)
print("own published forecasts against the lane's, largest relative difference 2020-2026 (S1 S7 q05 q95 F7 M1 M7):", " ".join(f"{x:.1g}" for x in rel))
print("own outcomes against the lane's, days that differ:", {k: int((np.nan_to_num(a[T], nan=-9) != np.nan_to_num(b[T], nan=-9)).sum()) if k == "ev" else f"{np.nanmax(np.abs(a[T] / b[T] - 1)):.1g}" for k, a, b in (("y1", y1, prep["target"]["y1"]), ("y7", y7, prep["target"]["y7"]), ("ev", ev, prep["target"]["ev"]))})
for t in H: print(t, "rules: largest relative difference to the closest rule of the lane", {k: f"{min(np.nanmax(np.abs(v[T] / w[T] - 1)) for m, w in prep['forecasts'][t].items() if m != 'model'):.1g}" for k, v in rules[t].items()}, "| rules in lane", len(prep["forecasts"][t]) - 1)

# corrections of the deciding run
def corr(name):
    a = np.full((n, 10, 7), np.nan)
    with np.load(RUN / f"{name}@2020-2026.npz") as f:
        for y in range(2020, 2027):
            t = f[f"t_{y}"]; assert all(days[i][:4] == str(y) for i in t); a[t] = f[f"delta_{y}"]
    assert np.isfinite(a[T]).all(), name; return a
def fc(w):
    sd = np.sqrt(base[:, 0]); lo = np.log(np.clip(base[:, 4], 1e-4, 1 - 1e-4) / (1 - np.clip(base[:, 4], 1e-4, 1 - 1e-4)))
    return {"S1": base[:, 0] * np.exp(w[:, 0]), "S7": base[:, 1] * np.exp(w[:, 1]), "Q1": base[:, 2:4] + w[:, 2:4] * sd[:, None], "F7": 1 / (1 + np.exp(-lo - w[:, 4])), "M1": base[:, 5] * np.exp(w[:, 5]), "M7": base[:, 6] * np.exp(w[:, 6])}
def loss(t, f):
    if t in ("S1", "S7"): u = (y1 if t == "S1" else y7) / f; return u - np.log(u) - 1
    if t == "Q1": e = r1[:, None] - f; return np.where(e >= 0, e * (.05, .95), e * (-.95, -.05)).mean(1)
    if t == "F7": return (f - ev)**2
    return 100 * np.abs(np.sqrt(y1 if t == "M1" else y7) - f)
span = {k: {q: np.arange(ix[a], ix[b] - k + 1) for q, (a, b) in P.items()} for k in (1, 7)}
for k in span: span[k]["A+B"] = np.r_[span[k]["A"], span[k]["B"]]
name = {"N1": "N1-a", "N2": "N2-b", "N3": "N3"}; W = {k: corr(v) for k, v in name.items()}; w = {k: v.mean(1) for k, v in W.items()}
ch = R["chosen"]["N4"]; cols = {"S1": [0], "S7": [1], "Q1": [2, 3], "F7": [4], "M1": [5], "M7": [6]}; w["N4"] = np.full((n, 7), np.nan)
for t, j in cols.items(): w["N4"][:, j] = w[ch[t]][:, j] / 2
LR = {t: {k: loss(t, v) for k, v in rules[t].items()} for t in H}; LP = {t: loss(t, fc(np.zeros((n, 7)))[t]) for t in H}; X, gd, pd_, dd = {}, 0, 0, 0
for m in w:
    f = fc(w[m])
    for t, k in H.items():
        x = loss(t, f[t]); s = span[k]; ab = s["A+B"]; ref = R["candidates"][m][t]; ga = {q: 100 * (1 - x[i].mean() / LP[t][i].mean()) for q, i in s.items()}; gr = {q: 100 * (1 - x[i].mean() / min(v[i].mean() for v in LR[t].values())) for q, i in s.items()}
        pr, pp = max(p_of((v - x)[ab], k) for v in LR[t].values()), p_of((LP[t] - x)[ab], k); se = nw((LP[t] - x)[ab], k)[1]; det = 100 * (stats.norm.isf(.05) + stats.norm.isf(.2)) * se / LP[t][ab].mean()
        X[m, t] = dict(ga=ga, gr=gr, pr=pr, pp=pp, det=det, rA=all(x[s[q]].mean() < v[s[q]].mean() for q in "AB" for v in LR[t].values()), pA=all(ga[q] > 0 for q in "AB"))
        gd = max(gd, *(abs(ga[q] - ref["mean_loss"][q]["gain_vs_present_percent"]) for q in s), *(abs(gr[q] - ref["mean_loss"][q]["gain_vs_best_rule_percent"]) for q in s)); pd_ = max(pd_, abs(pr - ref["p_rules"]), abs(pp - ref["p_present"])); dd = max(dd, abs(det - ref["smallest_detectable_gain_vs_present_percent_5_percent"]))
print(f"24 rows: largest deviation from the lane: gain {gd:.2g} points, p {pd_:.2g}, detectable gain {dd:.2g} points")
def verdict(keys):
    a, b = holm({q: max(X[q]["pr"], X[q]["pp"]) for q in keys}), holm({q: X[q]["pr"] for q in keys}); return {q: (("better" if X[q]["rA"] and X[q]["pA"] and a[q] < .05 else "useful, not better" if X[q]["rA"] and b[q] < .05 else "failed"), a[q], b[q]) for q in keys}
V = verdict([q for q in X if q[1][0] != "M"]); V24 = verdict(list(X))
for q in X:
    lane = R["candidates"][q[0]][q[1]]; lv = lane.get("verdict", lane.get("verdict_outside_family")); e = X[q]
    print(q[0], q[1], f"vs published {e['ga']['A']:+.2f} {e['ga']['B']:+.2f} {e['ga']['A+B']:+.2f} | p rules {e['pr']:.4f} published {e['pp']:.4f} |", (f"16 tests: {V[q][0]} (Holm {V[q][1]:.3f}, {V[q][2]:.3f})" if q in V else "outside family"), f"| all 24 in one family: {V24[q][0]} (Holm {V24[q][1]:.4f}) | lane {lv}", "" if q not in V or V[q][0] == lv else "<<< DIFFERENT")

# controls: linear and shuffled versions; the network against its linear version
for m in ("N1+linear", "N2+linear", "N1+shuffled", "N2+shuffled", "N3+shuffled", "N3+solo", "N2+share50"):
    a = fc(corr(m).mean(1)); out = []
    for t, k in H.items(): ab = span[k]["A+B"]; x = loss(t, a[t]); mine = loss(t, fc(w[m[:2]])[t]); out.append(f"{t} {100 * (1 - x[ab].mean() / LP[t][ab].mean()):+.2f} (p {p_of((LP[t] - x)[ab], k):.4f}; {m[:2]} against it {100 * (1 - mine[ab].mean() / x[ab].mean()):+.2f}, p {p_of((x - mine)[ab], k):.3f})")
    print(m, " | ".join(out))

# typical day in points, per year, and the published models against the rules
for t, k in (("M1", 1), ("M7", 7)):
    for q in "AB":
        i = span[k][q]; b = min(LR[t], key=lambda r: LR[t][r][i].mean()); print(t, q, f"average miss in points: rule {b} {LR[t][b][i].mean():.3f}, published aimed at the median {LP[t][i].mean():.3f},", {m: round(float(loss(t, fc(w[m])[t])[i].mean()), 3) for m in w})
    yr = np.array([int(x[:4]) for x in days]); print("   gain per year against the published median version", {m: {y: round(100 * (1 - loss(t, fc(w[m])[t])[i].mean() / LP[t][i].mean()), 1) for y in range(2020, 2027) for i in [span[k]["A+B"][yr[span[k]["A+B"]] == y]]} for m in w})
for t, k in H.items(): ab = span[k]["A+B"]; print(f"published against the rules, {t}: p {max(p_of((v - LP[t])[ab], k) for v in LR[t].values()):.4f}", end="; ")
print()
i = span[7]["B"]; print("seven days since 2023: mean outcome / published forecast", round(float((y7 / base[:, 1])[i].mean()), 3), "| 2020-2022", round(float((y7 / base[:, 1])[span[7]["A"]].mean()), 3)); x = loss("S7", fc(w["N2"])["S7"]) - LP["S7"]; e = np.sort(x[i])[::-1]; print("N2 S7 extra loss since 2023: share of the worst 20 origins", round(float(e[:20].sum() / e.sum()), 3), "| gain without December and late November 2026", round(100 * (1 - loss("S7", fc(w["N2"])["S7"])[i][: ix["2026-11-15"] - i[0]].mean() / LP["S7"][i][: ix["2026-11-15"] - i[0]].mean()), 2))
