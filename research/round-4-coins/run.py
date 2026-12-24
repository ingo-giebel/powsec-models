"""Follow-up of round 4: the linear correction on five other coins. Plan: PLAN.md. Usage: run.py PREP_PKL results.json"""
import json, pickle, sys, warnings
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats
warnings.filterwarnings("ignore")
PREP = pickle.load(open(sys.argv[1], "rb")); COINS = ["eth", "ltc", "xrp", "bch", "xlm"]; COL = {1: 5, 7: 6}; NEED = 730
rng = np.random.default_rng(20261224)

def nw(x, k):
    m = len(x); u = x - x.mean(); q = max(2 * (k - 1), 7)
    v = (u @ u + 2 * sum((1 - j / (q + 1)) * (u[j:] @ u[:-j]) for j in range(1, q + 1))) / m
    c = (m + 1 - 2 * k + k * (k - 1) / m) / m; return stats.t.sf(x.mean() / np.sqrt(v / m / c), m - 1), np.sqrt(v / m)
def boot(x, block=28, draws=9999):
    m = len(x); k = int(np.ceil(m / block)); s = rng.integers(0, m - block + 1, (draws, k)); cs = np.r_[0, np.cumsum(x - x.mean())]
    last = m - (k - 1) * block; b = (cs[s[:, :-1] + block] - cs[s[:, :-1]]).sum(1) + cs[s[:, -1] + last] - cs[s[:, -1]]
    return (1 + (b / m >= x.mean()).sum()) / (draws + 1)
p_of = lambda x, k: float(max(nw(x, k)[0], boot(x)))

def refit(Z, Y, days, k, first):
    """Corrections per year. Returns {year: (keep, mean, sd, coefficients)}."""
    out = {}
    for y in range(2020, 2027):
        new = f"{y}-01-01"
        if new not in first: continue
        a = np.arange(0, first[new] - k); a = a[np.isfinite(Z[a]).all(1) & np.isfinite(Y[a])]
        if len(a) < NEED: continue
        m, s = Z[a].mean(0), Z[a].std(0); keep = s > 1e-9
        out[y] = keep, m, s, sm.QuantReg(Y[a], np.c_[np.ones(len(a)), ((Z[a] - m) / np.where(keep, s, 1))[:, keep]]).fit(q=.5, max_iter=5000).params, len(a)
    return out
def apply(Z, u, rows, fits, years):
    f = np.full(len(u), np.nan)
    for y, (keep, m, s, b, *_) in fits.items():
        i = rows[years[rows] == y]; f[i] = u[i] * np.exp(np.c_[np.ones(len(i)), ((Z[i] - m) / np.where(keep, s, 1))[:, keep]] @ b)
    return f

def own_median(q, k):
    """Own calculation of the uncorrected forecast: regression on logs, refitted daily."""
    g = pd.Series(q["var"]); n = len(g); r = np.r_[0, np.diff(q["close"])]; neg = np.minimum(r, 0); wd = pd.DatetimeIndex(q["days"]).weekday.to_numpy(); tom = (wd + 1) % 7
    X = np.column_stack([np.ones(n), *(np.log(g.rolling(j).mean()) for j in (1, 7, 30)), *([(tom == j).astype(float) for j in (5, 6, 0)] if k == 1 else []), neg, pd.Series(neg).rolling(7).sum()])
    y = np.log(np.array([g[i + 1:i + 1 + k].mean() if i + k < n else np.nan for i in range(n)])); f = np.full(n, np.nan)
    for t in range(200, n): A, b = X[29:t - k + 1], y[29:t - k + 1]; f[t] = np.exp(X[t] @ np.linalg.lstsq(A, b, rcond=None)[0] / 2)
    return f

out, fam = {"plan": "PLAN.md", "tests": {}}, {}
btc = PREP["btc"]; check = {}
for k in (1, 7):
    diffs, info = {}, {}
    bdays = np.array(btc["days"]); bfirst = {d: i for i, d in enumerate(btc["days"])}; bz = btc["static"]; bu = btc["base"][:, COL[k]]; bv = np.sqrt(btc["target"][f"y{k}"])
    bfit = refit(np.where(np.isfinite(btc["base"]).all(1)[:, None], bz, np.nan), np.log(bv) - np.log(bu), bdays, k, bfirst)
    for c in COINS:
        q = PREP[c]; days = np.array(q["days"]); first = {d: i for i, d in enumerate(q["days"])}; Z = np.where(np.isfinite(q["base"]).all(1)[:, None], q["static"], np.nan)
        u = q["base"][:, COL[k]]; v = np.sqrt(q["target"][f"y{k}"]); years = np.array([int(d[:4]) for d in days]); fits = refit(Z, np.log(v) - np.log(u), days, k, first)
        mine = own_median(q, k); both = np.isfinite(mine) & np.isfinite(u); check[f"{c} {k}"] = float(np.nanmax(np.abs(mine[both] / u[both] - 1)))
        rows = np.flatnonzero(np.isfinite(Z).all(1) & np.isfinite(v) & np.isin(years, list(fits)))
        f = apply(Z, u, rows, fits, years); fb = apply(Z, u, rows, {y: bfit[y] for y in fits}, years)
        L = {"uncorrected": np.abs(v - u), **{r: np.abs(v - w) for r, w in q["forecasts"][f"M{k}"].items() if r != "model"}}
        assert len(L) == (10 if k == 1 else 7), list(L)
        scale = L["uncorrected"][rows].mean(); x = np.abs(v - f); xb = np.abs(v - fb)
        diffs[c] = pd.DataFrame({r: (w - x)[rows] / scale for r, w in L.items()} | {"level": L["uncorrected"][rows] / scale, "bitcoin coefficients": (L["uncorrected"] - xb)[rows] / scale}, index=days[rows])
        best = min((r for r in L if r != "uncorrected"), key=lambda r: L[r][rows].mean())
        info[c] = {"first_day": str(days[rows[0]]), "days": len(rows), "training_days_first_fit": fits[min(fits)][-1], "average_miss_points": {"uncorrected": round(100 * scale, 3), "corrected": round(100 * float(x[rows].mean()), 3), f"best rule ({best})": round(100 * float(L[best][rows].mean()), 3)},
                   "gain_percent": {h: round(100 * float(1 - x[i].mean() / L["uncorrected"][i].mean()), 2) for h, i in {"to 2022": rows[years[rows] <= 2022], "since 2023": rows[years[rows] >= 2023], "both": rows}.items() if len(i)}, "p_uncorrected": p_of((L["uncorrected"] - x)[rows], k)}
    def pool(cs):
        p = pd.concat({c: diffs[c] for c in cs}).groupby(level=1).mean().sort_index(); h = p.index <= "2022-12-31"
        g = {r: {"to 2022": 100 * p[r][h].mean() / p["level"][h].mean(), "since 2023": 100 * p[r][~h].mean() / p["level"][~h].mean(), "both": 100 * p[r].mean() / p["level"].mean()} for r in p if r != "level"}
        return p, g
    p, g = pool(COINS); names = [r for r in p if r not in ("level", "bitcoin coefficients")]
    pv = {r: p_of(p[r].to_numpy(), k) for r in names}; worst = max(pv.values()); fam[k] = worst
    ok = all(g[r][h] > 0 for r in names for h in ("to 2022", "since 2023"))
    out["tests"][f"{k} day" + ("s" if k > 1 else "")] = {"first_day": p.index[0], "last_day": p.index[-1], "days": len(p), "gain_of_uncorrected_loss_percent": {r: {h: round(float(w), 2) for h, w in q.items()} for r, q in g.items()}, "p": {r: round(w, 4) for r, w in pv.items()}, "largest_p": worst, "lower_loss_everywhere": ok,
        "smallest_detectable_gain_percent": round(100 * 2.487 * nw(p["uncorrected"].to_numpy(), k)[1] / p["level"].mean(), 2), "p_bitcoin_coefficients": p_of(p["bitcoin coefficients"].to_numpy(), k), "without_one_coin": {c: round(float(pool([d for d in COINS if d != c])[1]["uncorrected"]["both"]), 2) for c in COINS}, "coins": info}
lo, hi = sorted(fam, key=fam.get); adj = {lo: min(1, 2 * fam[lo])}; adj[hi] = max(adj[lo], fam[hi])
for k, t in zip((1, 7), out["tests"].values()): t["p_corrected_2"] = adj[k]; t["verdict"] = "passed" if t["lower_loss_everywhere"] and adj[k] < .05 else "failed"
out["own_uncorrected_forecast_largest_relative_difference"] = check
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))
