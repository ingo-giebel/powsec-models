"""Lead's own check of lane R: outcomes from the raw files, own loss and test code, stored forecasts of the deciding run.
Nothing is imported from the lane. HAR-RV, the simple swing rules and the 365-day loss limit are rebuilt from raw data."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
ROOT = Path(__file__).resolve().parents[2]; L = ROOT / "round4/risk"
F = pickle.load(open(L / "data/results.pkl", "rb")); R = json.loads((L / "results.json").read_text()); rng = np.random.default_rng(99)

d = json.loads((ROOT / "forecast-models/round2/bitstamp.json").read_text()); days = [x for x in sorted(d) if x <= "2026-12-22"]
o, h, l, c = np.log(np.array([d[x][:4] for x in days], float)).T; n = len(days); ix = {x: i for i, x in enumerate(days)}
gk = np.maximum(.5 * (h - l)**2 - (2 * np.log(2) - 1) * (c - o)**2, 1e-7); ret = np.r_[np.nan, np.diff(c)]
fwd = lambda x, k: np.array([x[i + 1:i + 1 + k].mean() if i + k < n else np.nan for i in range(n)])
P = {"A": ("2020-01-01", "2022-12-31"), "B": ("2023-01-01", "2026-12-22")}

def nw(x, k):
    x = np.asarray(x); m = len(x); u = x - x.mean(); q = max(2 * (k - 1), 7)
    v = (u @ u + 2 * sum((1 - j / (q + 1)) * (u[j:] @ u[:-j]) for j in range(1, q + 1))) / m
    corr = (m + 1 - 2 * k + k * (k - 1) / m) / m; return stats.t.sf(x.mean() / np.sqrt(v / m / corr), m - 1)
def boot(x, block=28, draws=9999):
    m = len(x); k = int(np.ceil(m / block)); u = np.r_[x - x.mean()]; s = rng.integers(0, m - block + 1, (draws, k)); b = np.empty(draws)
    for j in range(draws): b[j] = np.concatenate([u[a:a + block] for a in s[j]])[:m].mean()
    return (1 + (b - b.mean() >= x.mean()).sum()) / (draws + 1)
p_of = lambda x, k=1, block=28: max(nw(x, k), boot(x, block))
def holm(p):
    out, r = {}, 0
    for i, (k, v) in enumerate(sorted(p.items(), key=lambda q: q[1])): r = max(r, (len(p) - i) * v); out[k] = min(1, r)
    return out
def table(name, loss, rules, present, cands, per, k=1, block=28, rel=True, ref=None):
    """Own gains and p values against the lane's; returns the largest deviation."""
    ref = ref or R[name]["candidates"]; ok = np.all([np.isfinite(v) for v in loss.values()], 0); per = {q: v[ok[v]] for q, v in per.items()}; per["AB"] = np.r_[per["A"], per["B"]]; worst, out = [0, 0], {}
    for m in cands:
        g = {}
        for q, i in per.items():
            b = min(rules, key=lambda r: loss[r][i].mean())
            for tag, opp in (("rule", b), ("present", present)): g[tag, q] = 100 * (1 - loss[m][i].mean() / loss[opp][i].mean()) if rel else 100 * (loss[opp][i] - loss[m][i]).mean()
        pr = max(p_of(loss[r][per["AB"]] - loss[m][per["AB"]], k, block) for r in rules); pp = p_of(loss[present][per["AB"]] - loss[m][per["AB"]], k, block)
        worst[0] = max(worst[0], *(abs(g[t, q] - ref[m]["gain_" + t][q]) for t in ("rule", "present") for q in ("A", "B", "AB"))); worst[1] = max(worst[1], abs(pr - ref[m]["p_rules"]), abs(pp - ref[m]["p_present"])); out[m] = (g, pr, pp)
    print(f"{name:14s} rows {len(cands)}  n {[len(v) for v in per.values()]}  largest deviation: gain {worst[0]:.2g}, p {worst[1]:.2g}"); return out
span = lambda dd, k: {q: np.arange({x: i for i, x in enumerate(dd)}[a], {x: i for i, x in enumerate(dd)}[b] - k + 1) for q, (a, b) in P.items()}
SW = ["HAR-RV", "HAR up/down", "HAR jumps", "HARQ", "GARCH", "GJR", "Realized GARCH", "HAR two regimes", "Average"]; res = {}

for k in (1, 7):
    y = fwd(gk, k); f = {q[2]: v for q, v in F.items() if q[0] == "S" and q[1] == k}; loss = {m: y / v - np.log(y / v) - 1 for m, v in f.items()}
    res[f"S{k}"] = table(f"S{k}", loss, [m for m in f if m not in SW + ["present model"]], "present model", SW, span(days, k), k)
# own HAR-RV from the 5-minute bars and own 30/365-day rules
z = np.load(ROOT / "round4/shared-data/btc-5min.npz"); r5 = np.diff(np.log(np.r_[z["open"][0], z["close"]])); rv = np.maximum((r5.reshape(-1, 288)**2).sum(1), 1e-7); rv = np.r_[np.full(n - len(rv), np.nan), rv]
roll = lambda x, k: pd.Series(x).rolling(k).mean().to_numpy(); s0 = ix["2015-07-20"]; wd = pd.DatetimeIndex(days).weekday.to_numpy(); neg = np.minimum(np.nan_to_num(ret), 0)
for k in (1, 7):
    X = [np.ones(n), *(np.log(roll(rv, j)) for j in (1, 7, 30))] + ([((wd + 1) % 7 == j).astype(float) for j in (5, 6, 0)] if k == 1 else []) + [neg, roll(neg, 7) * 7]; X = np.column_stack(X); Y = np.log(fwd(gk, k)); lane = F["S", k, "HAR-RV"]; dev = []
    for a in (29, 30, 90): # first training row is not in the protocol's text: try plausible starts
        e = []
        for t in range(ix["2020-01-01"], n, 97):
            A, b = X[s0 + a:t - k + 1], Y[s0 + a:t - k + 1]; w = np.linalg.solve(A.T @ A, A.T @ b); u = b - A @ w; e.append(abs(np.exp(X[t] @ w + u @ u / (len(b) - A.shape[1]) / 2) / lane[t] - 1))
        dev.append((a, float(max(e))))
    print(f"own HAR-RV, {k} day(s): largest relative difference by first training row", dev)
g = pd.Series(np.where(np.arange(n) >= s0, gk, np.nan))
for w in (7, 30, 90, 365): print(f"own {w}-day rule: {np.nanmax(np.abs(g.rolling(w).mean().to_numpy() / F['S', 7, f'{w}-day mean'] - 1)):.1g}", end="  ")
print()

# loss limits
fz = lambda y, v, e, a: (y <= v).astype(float) * (y - v) / (a * e) + v / e + np.log(-e) - 1
rules = ["all days", "all days, weekday", "last 365 days", "last 365 days, weekday"]; three = ["GJR, past surprises", "GJR, extreme-value tail", "CAViaR"]; coins = ["btc", "bch", "eth", "ltc", "xlm", "xrp"]
dd = {"btc": days} | {q: F["coin", q]["days"] for q in coins[1:]}; rr = {"btc": ret} | {q: F["coin", q]["ret"] for q in coins[1:]}
for q in coins[1:]: # returns of the coins again from the hourly bars
    b = np.load(ROOT / f"round4/shared-data/{q}-1h.npz"); s = pd.Series(np.log(b["close"]), index=pd.to_datetime(b["ts"], unit="s")); e = s[s.index.hour == 23]; e.index = e.index.strftime("%Y-%m-%d"); e = e.reindex(dd[q]); print(q, f"own daily returns differ by at most {np.nanmax(np.abs(e.diff().to_numpy()[1:] - rr[q][1:])):.1g}", end="; ")
print()
for name, a in (("V5", .05), ("V1", .01)):
    pool = {}; hits = {}
    pick, year = R[name]["average_of"]
    for m in [*rules, "present model", *three, "Average"]:
        cols = {}
        for q in coins:
            v = F["V", q, name, m] if m != "Average" else (F["V", q, name, pick] + F["V", q, name, year]) / 2; y = np.r_[rr[q][1:], np.nan]; x = fz(y, v[:, 0], v[:, 1], a)
            if q == "btc": btc = x; hits[m] = y <= v[:, 0]
            cols[q] = pd.Series(np.where(np.arange(len(x)) >= (0 if q == "btc" else 500), x, np.nan), index=dd[q])
        pool[m] = (btc, pd.DataFrame(cols).reindex(days).mean(axis=1).to_numpy())
    res[name] = table(name, {m: v[0] for m, v in pool.items()}, rules, "present model", [*three, "Average"], span(days, 1), rel=False)
    res[name + "six"] = table(name + " six coins", {m: v[1] for m, v in pool.items()}, rules, "present model", [*three, "Average"], span(days, 1), rel=False, ref=R[name]["six_coins"]["candidates"])
    dev = {m: float(np.nanmean(pool[m][1][ix["2016-07-01"]:ix["2019-12-31"]])) for m in [*three, "Average"]}; db = {m: float(np.nanmean(pool[m][0][ix["2016-07-01"]:ix["2019-12-31"]])) for m in [*three, "Average"]}
    B = span(days, 1)["B"]; AB = np.r_[span(days, 1)["A"], B]; print("   development loss, Bitcoin", {m: round(v, 4) for m, v in db.items()}, "| six coins", {m: round(v, 4) for m, v in dev.items()})
    for m in ("present model", "CAViaR", "Average"):
        k_, N = int(hits[m][B].sum()), len(B); lr = 2 * (stats.binom.logpmf(k_, N, k_ / N) - stats.binom.logpmf(k_, N, a)); print(f"   {m}: hits since 2023 {k_} (expected {a * N:.1f}, Kupiec p {stats.chi2.sf(lr, 1):.3g}); since 2020 {int(hits[m][AB].sum())} (expected {a * len(AB):.0f})")
    for i, tag in ((0, "Bitcoin"), (1, "six coins")): x = {m: v[i] for m, v in pool.items()}; b = min(rules, key=lambda q: x[q][AB].mean()); print(f"   present model against the best rule, {tag}: {100 * (x[b][AB] - x['present model'][AB]).mean():+.1f}, p over all rules {max(p_of(x[q][AB] - x['present model'][AB]) for q in rules):.2g}")

# fall of 10%, slow days, difficulty drop
low = np.array([min(l[i + 1:i + 8]) if i + 7 < n else np.nan for i in range(n)]); ev = np.where(np.isfinite(low), low - c <= np.log(.9), np.nan)
f = {q[1]: v for q, v in F.items() if q[0] == "F7" and len(q) == 2} | {"Best swing model": F["F7", "swing", 7, R["F7"]["best_swing_model"]]}; print("own F7 events differ on", int(np.nansum(ev != F["event", "F7"]) - np.isnan(ev).sum()), "days")
res["F7"] = table("F7", {m: (v - ev)**2 for m, v in f.items()}, ["past frequency", "last 365 days"], "present model", ["Paths, GJR", "Best swing model", "Self-exciting", "Boosting"], span(days, 7), 7)
b = [(q["time"][:10], int(q["BlkCnt"])) for q in json.loads((ROOT / "forecast-models/history/blkcnt-to-now.json").read_text()) if q["time"][:10] <= "2026-12-22"]; bd = [q[0] for q in b]; cnt = np.array([q[1] for q in b])
sl = np.array([(cnt[i + 1:i + 8] < 115).any() if i + 7 < len(cnt) else np.nan for i in range(len(cnt))], float); f = {q[1]: v for q, v in F.items() if q[0] == "B7" and q[1] != "days"}; sp = span(bd, 7)
res["B7"] = table("B7", {m: (v - sl)**2 for m, v in f.items()}, ["past frequency", "last 365 days"], "present: Poisson 144", [f"Power of {k} days" for k in (7, 14, 28)], sp, 7)
pc = 1 - (1 - stats.poisson.cdf(114, 144))**7; obs = {q: sl[i].mean() for q, i in sp.items()} | {"AB": sl[np.r_[sp["A"], sp["B"]]].mean()}; print(f"   chance alone {100 * pc:.2f}%, with adjustments {100 * R['B7']['chance']['with_adjustments']:.2f}%; observed", {q: f"{100 * v:.1f}%, share {100 * pc / v:.0f}% to {100 * R['B7']['chance']['with_adjustments'] / v:.0f}%" for q, v in obs.items()})
T = F["D5"]; T = T[np.isfinite(T["actual"])].copy(); T["ev"] = (T["actual"] <= -5).astype(float); names = ["past frequency", "last 26 epochs", "pace, yes/no", "ten minutes, yes/no", "Published distribution", "Past surprises"]
E = T.groupby("epoch").agg(first=("day", "min"), last=("day", "max"), ev=("ev", "first")); LL = {m: ((T[m] - T["ev"])**2).groupby(T["epoch"]).mean().to_numpy() for m in names}; per = {q: np.flatnonzero((E["first"] >= a) & (E["last"] < z_)) for q, (a, z_) in P.items()}
res["D5"] = table("D5", {m: v for m, v in LL.items() if not m.startswith("ten")}, ["past frequency", "last 26 epochs"], "pace, yes/no", ["Published distribution", "Past surprises"], per, 1, 2)
AB = np.r_[per["A"], per["B"]]; print("   drops", {q: f"{int(E['ev'].iloc[i].sum())} of {len(i)}" for q, i in (per | {'AB': AB}).items()}, "| gain over the ten-minute rule", {q: f"{100 * (1 - LL['Past surprises'][i].mean() / LL['ten minutes, yes/no'][i].mean()):+.1f}%" for q, i in (per | {'AB': AB}).items()}, f"p {p_of((LL['ten minutes, yes/no'] - LL['Past surprises'])[AB], 1, 2):.2g}")

# verdicts with own p values
ch = {t: R["verdicts"][t]["candidate"] for t in R["verdicts"]}; q = {t: res["V1six" if t == "V1" else t][ch[t]] for t in ch}; better, useful = holm({t: max(v[1], v[2]) for t, v in q.items()}), holm({t: v[1] for t, v in q.items()})
for t in ch: print(f"{t}: {ch[t]:18s} raw rules {q[t][1]:.4f} present {q[t][2]:.4f} | Holm useful {useful[t]:.3f} (lane {R['verdicts'][t]['holm_useful']:.3f}) better {better[t]:.3f} (lane {R['verdicts'][t]['holm_better']:.3f}) | lane verdict {R['verdicts'][t]['verdict']}")
