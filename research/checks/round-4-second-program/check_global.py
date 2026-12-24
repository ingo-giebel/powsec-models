"""Lead's own check of lane G. Nothing is imported from the lane; only its results-run1.json, diagnosis.json are read for comparison.
Rebuilt from the raw files: stress, yields, dollar, liquidity with their delays; present swing model; G1, G2 on S1, S7; P1, P2, P3 on the
price change; perfect hindsight on the price change; FOMC event days. Run: python3.14 -I check_global.py"""
import csv, datetime as D, glob, json, re, zipfile
import numpy as np, pandas as pd
from scipy import stats
ROOT = "../../"; G = ROOT + "round4/global/"; rng = np.random.default_rng(99)
R = json.load(open(G + "results-run1.json"))["tests"]; DG = json.load(open(G + "diagnosis.json"))
ts = pd.Timestamp

# prices
d = json.load(open(ROOT + "forecast-models/round2/bitstamp.json")); idx = pd.DatetimeIndex([k for k in sorted(d) if k <= "2026-12-22"]); n = len(idx)
assert (np.diff(idx.values).astype("timedelta64[D]").astype(int) == 1).all()
o, h, l, c = np.log(np.array([d[k.strftime("%Y-%m-%d")][:4] for k in idx], float)).T
gk = np.maximum(.5 * (h - l)**2 - (2 * np.log(2) - 1) * (c - o)**2, 1e-7); ret = np.r_[0, np.diff(c)]; wd = idx.day_of_week.to_numpy()
fwd = lambda x, k: np.array([x[i + 1:i + 1 + k].mean() if i + k < n else np.nan for i in range(n)])
ahead = lambda k: np.r_[c[k:] - c[:-k], np.full(k, np.nan)]

# raw series, each as a pandas series on its own dates plus the first usable day
def curve(kind, col):
    x = {}
    for f in sorted(glob.glob(G + f"data/treasury/{kind}_*.csv")):
        for r in csv.DictReader(open(f)):
            if r[col] not in ("", "N/A"): x[ts(D.datetime.strptime(r["Date"], "%m/%d/%Y"))] = float(r[col])
    return pd.Series(x).sort_index()
y2, y10, r10 = curve("yield", "2 Yr"), curve("yield", "10 Yr"), curve("real_yield", "10 YR")
bd = list(y2.index) + list(pd.bdate_range(y2.index[-1] + D.timedelta(1), periods=10)); bdv = pd.DatetimeIndex(bd)
nth = lambda day, k: bdv[bdv.searchsorted(day, "right") + k - 1]
x = pd.read_csv(G + "data/fsi/fsi.csv"); fsi = pd.Series(x["OFR FSI"].to_numpy(float), index=pd.to_datetime(x["Date"])).sort_index()["2011":]
x = pd.read_csv(G + "data/ecb/usd.csv"); x = x[x["OBS_VALUE"].notna()]; eur = np.log(pd.Series(x["OBS_VALUE"].to_numpy(float), index=pd.to_datetime(x["TIME_PERIOD"])).sort_index()["2011":])
xml = zipfile.ZipFile(G + "data/fed/h41.zip").read("H41_data.xml").decode("utf-8", "replace"); s = xml[xml.index('SERIES_NAME="RESPPMA_N.WW"'):]; s = s[:s.index("Series>")]
assets = pd.Series({ts(re.search(r'TIME_PERIOD="([^"]+)"', q)[1]): float(re.search(r'OBS_VALUE="([^"]+)"', q)[1]) for q in re.findall(r"<[^<>]*Obs [^<>]*>", s)}).sort_index()["2011":]
cash = {}
for f in glob.glob(G + "data/tga/page*.json"):
    for r in json.load(open(f))["data"]:
        a = r["account_type"]
        if a in ("Federal Reserve Account", "Treasury General Account (TGA)"): cash[ts(r["record_date"])] = float(r["close_today_bal"])
        if a == "Treasury General Account (TGA) Closing Balance": cash[ts(r["record_date"])] = float(r["open_today_bal"])
cash = pd.Series(cash).sort_index(); rr = {}
for f in glob.glob(G + "data/rrp/*.json"):
    for q in json.load(open(f))["repo"]["operations"]:
        if "Reverse" in q["operationType"]: rr[ts(q["operationDate"])] = rr.get(ts(q["operationDate"]), 0) + float(q["totalAmtAccepted"]) / 1e6
rrp = pd.Series(rr).sort_index().reindex(y2.index[y2.index >= "2011"].union(pd.DatetimeIndex(list(rr)))).fillna(0.)
same = lambda q: q.index
use = {"fsi": pd.DatetimeIndex([nth(q, 2) for q in fsi.index]), "cash": pd.DatetimeIndex([nth(q, 1) for q in cash.index]), "assets": assets.index + pd.Timedelta(days=2)}
def daily(values, usable):
    """Last value usable at the end of each calendar day."""
    q = pd.Series(np.asarray(values, float), index=usable); q = q[~q.index.duplicated(keep="last")]; return q.reindex(idx.union(q.index)).ffill().reindex(idx).to_numpy()
print("units: assets", assets.iloc[-1], "cash", cash.iloc[-1], "reverse repo", rrp.iloc[-1], "| last dates", *(q.index[-1].date() for q in (fsi, y2, r10, eur, assets, cash, rrp)))
s1 = daily(fsi, use["fsi"]); s2 = daily(fsi - fsi.shift(5), use["fsi"])
mv = lambda q, unit: np.log1p(unit * q.diff().abs().rolling(5).mean())
s3, s4, s5 = daily(mv(y2, 100), y2.index), daily(mv(y10, 100), y10.index), daily(mv(eur, 1e4), eur.index)
idx0, idx = idx, pd.date_range(idx[0] - pd.Timedelta(days=28), idx[-1]); liq = np.log(daily(assets, use["assets"]) - daily(cash, use["cash"]) - daily(rrp, rrp.index)); idx = idx0; p1 = liq[28:] - liq[:-28]  # 28 days back reaches before the first price day
p2, p3, p4 = daily(r10 - r10.shift(20), r10.index), 100 * daily(eur - eur.shift(20), eur.index), s2

# tests
def nw(x, k):
    m = len(x); u = x - x.mean(); q = max(2 * (k - 1), 7); v = (u @ u + 2 * sum((1 - j / (q + 1)) * (u[j:] @ u[:-j]) for j in range(1, q + 1))) / m
    return stats.t.sf(x.mean() / np.sqrt(v / m / ((m + 1 - 2 * k + k * (k - 1) / m) / m)), m - 1)
def boot(x, block, draws=9999):
    m = len(x); k = int(np.ceil(m / block)); u = x - x.mean(); cs = np.r_[0, np.cumsum(u)]; q = rng.integers(0, m - block + 1, (draws, k)); b = (cs[q + block] - cs[q]).sum(1) / (k * block)
    return (1 + (b >= x.mean()).sum()) / (draws + 1)
p_of = lambda x, k: max(nw(x, k), boot(x, 60 if k == 30 else 28))
i_ = {k.strftime("%Y-%m-%d"): i for i, k in enumerate(idx)}
span = lambda k: {"A": np.arange(i_["2020-01-01"], i_["2022-12-31"] - k + 1), "B": np.arange(i_["2023-01-01"], i_["2026-12-22"] - k + 1)}
roll = lambda x, k: pd.Series(x).rolling(k).mean().to_numpy(); neg = np.minimum(ret, 0); ql = lambda y, f: y / f - np.log(y / f) - 1
def ols(X, Y, k, rows):
    f = np.full(n, np.nan); ok = np.isfinite(X).all(1) & np.isfinite(Y); ok[:29] = False
    for t in rows:
        q = np.flatnonzero(ok[:t - k + 1]); A, b = X[q], Y[q]; w = np.linalg.lstsq(A, b, rcond=None)[0]; u = b - A @ w; f[t] = np.exp(X[t] @ w + u @ u / (len(b) - A.shape[1]) / 2)
    return f

worst = [0, 0]
for name, k in (("S1", 1), ("S7", 7)):
    y = fwd(gk, k); S = span(k); rows = np.r_[S["A"], S["B"]]; base = [np.ones(n), np.log(gk), np.log(roll(gk, 7)), np.log(roll(gk, 30))] + ([((wd + 1) % 7 == j).astype(float) for j in (5, 6, 0)] if k == 1 else []) + [neg, 7 * roll(neg, 7)]
    f = {"present": ols(np.column_stack(base), np.log(y), k, rows), "G1": ols(np.column_stack(base + [s1, s2]), np.log(y), k, rows), "G2": ols(np.column_stack(base + [s3, s4, s5]), np.log(y), k, rows)}
    L = {m: ql(y, v) for m, v in f.items()}
    for m in ("G1", "G2"):
        g = {q: 100 * (1 - L[m][i].mean() / L["present"][i].mean()) for q, i in (S | {"AB": rows}).items()}; p = p_of((L["present"] - L[m])[rows], k); q = R[name]["models"][m]
        dg, dp = max(abs(g[a] - q["gain_present"][a]) for a in g), abs(p - q["test_present"]["p"]); worst = [max(worst[0], dg), max(worst[1], dp)]
        print(f"{name} {m} against present: A {g['A']:+.2f} B {g['B']:+.2f} A+B {g['AB']:+.2f} p {p:.3f} | difference to lane: gain {dg:.1e}, p {dp:.3f}")
z = lambda x: np.clip((pd.Series(x) - pd.Series(x).expanding(180).mean()) / pd.Series(x).expanding(180).std(), -4, 4).to_numpy()
def ridge(Z, y, k, tau, rows):
    f = np.full(n, np.nan); ok = np.isfinite(Z).all(1) & np.isfinite(y); T = np.diag(1 / np.asarray(tau, float)**2)
    for t in rows:
        q = np.flatnonzero(ok[:t - k + 1]); A, b = Z[q], y[q] - y[q].mean(); f[t] = Z[t] @ np.linalg.solve(A.T @ A / k + T, A.T @ b / k)
    return f
now = lambda q: daily(q, q.index)
for k in (1, 7, 30):
    y = ahead(k); S = span(k); rows = np.r_[S["A"], S["B"]]; pm = np.array([np.nan if t < 365 + k else y[:t - k + 1].mean() for t in range(n)])
    for m, sig in (("P1", [p1]), ("P2", [p2, p3]), ("P3", [p4])):
        f = ridge(np.column_stack([z(v) for v in sig]), y, k, [.1] * len(sig), rows); e = (y - f)**2; g = {q: 100 * (1 - e[i].mean() / min((y[i]**2).mean(), ((y - pm)[i]**2).mean())) for q, i in (S | {"AB": rows}).items()}
        p = max(p_of((y**2 - e)[rows], k), p_of(((y - pm)**2 - e)[rows], k)); q = R[f"C{k}"]["models"][m]; dg, dp = max(abs(g[a] - q["gain_rule"][a]) for a in g), abs(p - q["p_rules"]); worst = [max(worst[0], dg), max(worst[1], dp)]
        print(f"C{k} {m} against the best constant: A {g['A']:+.2f} B {g['B']:+.2f} A+B {g['AB']:+.2f} p {p:.3f} | difference to lane: gain {dg:.1e}, p {dp:.3f}")
    w = lambda q: np.r_[now(q)[k:] - now(q)[:-k], np.full(k, np.nan)]
    H = np.column_stack([z(now(r10 - r10.shift(20))), z(100 * now(eur - eur.shift(20))), z(now(fsi - fsi.shift(5))), z(w(fsi)), z(w(r10)), z(100 * w(eur))]); f = ridge(H, y, k, [.1, .1, .1, 1, 1, 1], rows)
    # the window columns of a training row are known once that row's target is known, so the fit itself has no look-ahead
    g = {q: 100 * (1 - ((y - f)[i]**2).mean() / (y[i]**2).mean()) for q, i in (S | {"AB": rows}).items()}; q = DG["ladder"][f"C{k}"]["c hindsight"]; print(f"   hindsight: A {g['A']:+.2f} B {g['B']:+.2f} A+B {g['AB']:+.2f} | lane {q['A']:+.2f} {q['B']:+.2f} {q['AB']:+.2f}")
# start of the data: 2011-08-18 (this lane) or 2015-07-20 (published model), one-day swing
y = fwd(gk, 1); S = span(1); rows = np.r_[S["A"], S["B"]]; base = np.column_stack([np.ones(n), np.log(gk), np.log(roll(gk, 7)), np.log(roll(gk, 30))] + [((wd + 1) % 7 == j).astype(float) for j in (5, 6, 0)] + [neg, 7 * roll(neg, 7)])
late = np.log(y).copy(); late[:i_["2015-07-20"] + 29] = np.nan; e, f = ql(y, ols(base, np.log(y), 1, rows)), ql(y, ols(base, late, 1, rows)); r7 = ql(y, roll(gk, 7))
for q, i in S.items(): print(f"one-day swing model, {q}: loss with data from 2011 {e[i].mean():.4f}, from 2015 {f[i].mean():.4f} ({100 * (1 - f[i].mean() / e[i].mean()):+.1f}%), plain 7-day average {r7[i].mean():.4f}")
print("largest difference over the 13 rebuilt tests: gain %.2g points, p %.3f" % tuple(worst))

# FOMC days: own reading of the calendar pages, then the swing against the same weekday around
M = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}; M |= {k[:3]: v for k, v in M.items()}
strip = lambda f: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", open(f, errors="replace").read()))); days = set()
for yr in range(2016, 2021):
    for a, b in re.findall(r"((?:Jan/Feb|Apr/May|Jul/Aug|Oct/Nov|January|February|March|April|May|June|July|August|September|October|November|December)) (\d{1,2}(?:-\d{1,2})?)(?: \(cancelled\))? Meeting - %d" % yr, strip(G + f"data/fomc/{yr}.htm")): days.add(D.date(yr, M[re.findall(r"[A-Z][a-z]+", a)[-1]], int(b.split("-")[-1])))
t = strip(G + "data/fomc/calendar.htm")
for yr in range(2021, 2027):
    b = t[t.index(f"{yr} FOMC Meetings"):]; b = b[:b.index("FOMC Meetings", 20)] if "FOMC Meetings" in b[20:] else b
    for a, q in re.findall(r"((?:January|February|March|April|May|June|July|August|September|October|November|December|Jan/Feb|Apr/May|Jul/Aug|Oct/Nov)) (\d{1,2}-\d{1,2})", b): days.add(D.date(yr, M[a.split("/")[-1]], int(q.split("-")[-1])))
days -= {D.date(2020, 3, 18)}; print("FOMC days per year", {yr: sum(q.year == yr for q in days) for yr in range(2016, 2027)})
lv = dict(zip(idx.date, np.log(gk))); out = []
for q in sorted(days):
    near = [q + D.timedelta(j) for j in (-14, -7, 7, 14)]; near = [v for v in near if v in lv and v not in days]
    if q in lv and len(near) > 1: out.append((q.year, lv[q] - np.mean([lv[v] for v in near])))
out = pd.DataFrame(out, columns=["y", "d"])
for a, b in ((2016, 2019), (2020, 2022), (2023, 2026)):
    v = out[out.y.between(a, b)].d; e = v.sem() * stats.t.ppf(.975, len(v) - 1); print(f"FOMC {a}-{b}: n {len(v)}, swing {100 * np.expm1(v.mean() / 2):+.1f}% ({100 * np.expm1((v.mean() - e) / 2):+.1f} to {100 * np.expm1((v.mean() + e) / 2):+.1f}) | lane {DG['events']['Garman-Klass']['fomc'][f'{a}-{b}']}")
