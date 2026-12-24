"""Round 6: inputs with publication delays, forecasts (drift + swing x direction), and the money rule. Read PLAN.md first."""
import csv, io, json, os, sys, zipfile, warnings, xml.etree.ElementTree as ET
from pathlib import Path
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "4")
import numpy as np, pandas as pd
from scipy.optimize import minimize
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parents[1]; PSM = HERE.parent; S5 = PSM / "round5/strategy"; G4 = PSM / "round4/global"
sys.path[:0] = [str(S5), str(G4 / "scripts")]
import models as M5, engine as e
D = HERE / "data"; SEED = 20261224; TD = pd.Timedelta

# ------------------------------------------------------------------ raw series
def yahoo(name, cut):
    r = json.load(open(D / f"y_{name}.json"))["chart"]["result"][0]; q = r["indicators"]
    ix = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").normalize().tz_localize(None)
    s = pd.Series((q.get("adjclose") or [{"adjclose": q["quote"][0]["close"]}])[0]["adjclose"], ix, dtype=float).dropna(); s = s[s > 0]
    return s[~s.index.duplicated(keep="last")][:cut]

def macro(cut):
    """Series indexed by the day on which the value may first be used."""
    import raw as R4
    day = lambda x: pd.to_datetime(np.asarray(x, "int64"), unit="D"); out = {}
    T = R4.treasury(G4 / "data")
    for k, v in T.items(): out[k] = pd.Series(list(v.values()), day(list(v)) + TD(days=1)).sort_index()
    cache = HERE / "data/h41-assets.json"
    if not cache.exists(): cache.write_text(json.dumps({str(k): v for k, v in R4.h41(G4 / "data").items()}))
    a = json.loads(cache.read_text()); fed = pd.Series(list(a.values()), day([int(k) for k in a]) + TD(days=3)).sort_index()          # millions
    g = R4.tga(G4 / "data"); tga = pd.Series(list(g.values()), day(list(g)) + TD(days=2)).sort_index()                                # millions
    B = np.array(sorted(T["y2"])); q = R4.rrp(G4 / "data", B, B[-1]); rrp = pd.Series(list(q.values()), day(list(q)) + TD(days=1)).sort_index()
    out["fed"], out["tga"], out["rrp"] = fed, tga, rrp
    f = pd.read_csv(G4 / "data/fsi/fsi.csv", index_col=0, parse_dates=True); out["fsi"] = pd.Series(f["OFR FSI"].values, f.index + TD(days=4))
    r = list(csv.DictReader(open(D / "ecb_assets.csv"))); out["ecb"] = pd.Series([float(x["OBS_VALUE"]) for x in r if x["OBS_VALUE"]], [pd.Timestamp.fromisocalendar(int(x["TIME_PERIOD"][:4]), int(x["TIME_PERIOD"][6:]), 5) + TD(days=6) for x in r if x["OBS_VALUE"]]).sort_index()
    r = list(csv.DictReader(open(D / "ecb_m3.csv"))); m3 = pd.Series([float(x["OBS_VALUE"]) for x in r], [pd.Timestamp(x["TIME_PERIOD"]) + pd.offsets.MonthEnd(0) + TD(days=32) for x in r]).sort_index(); out["m3"] = m3
    m2 = {}
    for _, x in ET.iterparse(io.BytesIO(zipfile.ZipFile(D / "h6.zip").read("H6_data.xml")), events=("end",)):
        if x.tag.endswith("Series"):
            if x.get("SERIES_NAME") == "M2.M": m2 = {o.get("TIME_PERIOD"): float(o.get("OBS_VALUE")) for o in x if o.tag.endswith("Obs")}
            x.clear()
    assert m2, "M2.M not found"
    m2 = pd.Series(m2); m2.index = pd.to_datetime(m2.index) + pd.offsets.MonthEnd(0) + TD(days=32); out["m2"] = m2.sort_index()
    s = json.load(open(D / "stable.json")); out["stable"] = pd.Series([x["totalCirculatingUSD"]["peggedUSD"] for x in s], pd.to_datetime([int(x["date"]) for x in s], unit="s").normalize() + TD(days=2), dtype=float)
    f = json.load(open(D / "fng.json"))["data"]; out["fng"] = pd.Series([float(x["value"]) for x in f], pd.to_datetime([int(x["timestamp"]) for x in f], unit="s").normalize() + TD(days=2)).sort_index()
    for a_, n in (("Bitcoin", "wbtc"), ("Recession", "wrec")): i = json.load(open(D / f"wiki_{a_}.json"))["items"]; out[n] = pd.Series([float(x["views"]) for x in i], pd.to_datetime([x["timestamp"][:8] for x in i]) + TD(days=2))
    fu = [x for p in sorted(D.glob("funding_*.json")) for x in json.load(open(p))]; fu = pd.Series([float(x["fundingRate"]) for x in fu], pd.to_datetime([x["fundingTime"] for x in fu], unit="ms").normalize()); out["funding"] = fu.groupby(level=0).mean(); out["funding"].index += TD(days=2)
    cm = json.load(open(PSM / "forecast-models/round2/cm.json")); C = pd.DataFrame([{k: (float(x[k]) if x.get(k) not in (None, "") else np.nan) for k in ("AdrActCnt", "CapMVRVCur", "FlowInExNtv", "FlowOutExNtv", "HashRate", "IssTotNtv", "PriceUSD", "SplyCur", "FeeTotNtv")} for x in cm], index=pd.to_datetime([x["time"][:10] for x in cm]) + TD(days=2)).sort_index()
    return {k: v[~v.index.duplicated(keep="last")][:cut] for k, v in out.items()}, C[:cut]

def inputs(cut):
    """prices, inputs per group, long-term drift of Bitcoin; only values usable at the close of each trading day"""
    p, daily, candles = M5.load(cut); f5 = M5.features(p, daily, candles); cal = p.index; cut = pd.Timestamp(cut); X, C = macro(cut)
    at = lambda s, back=0: s.reindex(cal - TD(days=back), method="ffill").set_axis(cal)
    y = {n: at(yahoo(n, cut), 0) for n in ("HYG", "IEF", "VIX3M", "XLY", "XLP", "IWM", "SPY", "EEM", "KRE", "SMH", "VIX", "GLD")} | {n: at(yahoo(n, cut), 1) for n in ("DXY", "COPPER", "MOVE")}
    lg = np.log; ch = lambda s, k: s - s.shift(k); G = {}
    def dd(s, days, back=0): return at(s, back) - at(s, back + days)                                                                     # change over calendar days
    net = lg((X["fed"].reindex(pd.date_range("2011-01-03", cal[-1]), method="ffill") - X["tga"].reindex(pd.date_range("2011-01-03", cal[-1]), method="ffill") - X["rrp"].reindex(pd.date_range("2011-01-03", cal[-1]), method="ffill").fillna(0)))
    eur = pd.Series({pd.Timestamp(r["TIME_PERIOD"]) + TD(days=1): float(r["OBS_VALUE"]) for r in csv.DictReader(open(G4 / "data/ecb/usd.csv")) if r["OBS_VALUE"]}).sort_index()[:cut]
    full = pd.date_range("2010-02-10", cal[-1]); glob = lg(X["m2"].reindex(full, method="ffill") * 1e3 + X["m3"].reindex(full, method="ffill") * eur.reindex(full, method="ffill"))
    G["LIQ"] = {"net": (dd(net, 91), 1), "ecb": (dd(lg(X["ecb"]), 91), 1), "m2": (dd(lg(X["m2"]), 365), 1), "m3": (dd(lg(X["m3"]), 365), 1), "global60": (dd(glob, 91, 60), 1), "stable": (dd(lg(X["stable"]), 91), 1)}
    y10, y2, r10 = at(X["y10"]), at(X["y2"]), at(X["r10"])
    G["RATES"] = {"dollar": (ch(lg(y["DXY"]), 63), -1), "real": (ch(r10, 63), -1), "two": (ch(y2, 63), -1), "slope": (y10 - y2, 1), "infl": (ch(y10 - r10, 63), 1)}
    fsi = at(X["fsi"]); rel = lambda a, b, k: ch(lg(y[a] / y[b]), k)
    G["RISK"] = {"stress": (fsi, -1), "stress21": (ch(fsi, 21), -1), "credit": (rel("HYG", "IEF", 63), 1), "term": (lg(y["VIX"] / y["VIX3M"]), -1), "move": (lg(y["MOVE"]) - lg(y["MOVE"]).rolling(252).mean(), -1), "cyclical": (rel("XLY", "XLP", 63), 1)}
    G["GROWTH"] = {"cugold63": (rel("COPPER", "GLD", 63), 1), "cugold252": (rel("COPPER", "GLD", 252), 1)} | {n.lower(): (rel(n, "SPY", 63), 1) for n in ("IWM", "EEM", "KRE", "SMH")}
    c = C.asfreq("D"); r = lambda s, k: s.rolling(k, min_periods=k // 2).mean(); usd = c.IssTotNtv * c.PriceUSD; cap = lg(c.PriceUSD * c.SplyCur); ad = lg(r(c.AdrActCnt, 28))
    n = np.arange(1, len(c) + 1); u, w = ad.ffill().bfill().values, cap.ffill().bfill().values; mu, mw = np.cumsum(u) / n, np.cumsum(w) / n; b = (np.cumsum(u * w) / n - mu * mw) / np.maximum(np.cumsum(u * u) / n - mu ** 2, 1e-9)
    G["CHAIN"] = {"mvrv": (at(lg(c.CapMVRVCur)), -1), "miners": (at(lg(r(usd, 7) / r(usd, 365))), -1), "hash": (at(lg(r(c.HashRate, 30) / r(c.HashRate, 60))), 1), "active": (at(lg(r(c.AdrActCnt, 28) / r(c.AdrActCnt, 365))), 1), "perUser": (at(pd.Series(w - mw - b * (u - mu), c.index)), -1), "netflow": (at(r((c.FlowInExNtv - c.FlowOutExNtv) / c.SplyCur, 28)), -1)}
    G["ATTN"] = {"wiki": (at(lg(r(X["wbtc"], 7) / X["wbtc"].rolling(365).mean())), -1), "recession": (at(lg(r(X["wrec"], 28) / X["wrec"].rolling(365).mean())), -1), "greed": (at(X["fng"].rolling(30).mean()), -1), "funding": (at(X["funding"].rolling(30).mean()), -1)}
    G["PRICE"] = {k: (f5[k], s) for k, s in (("b_mom21", 1), ("b_mom63", 1), ("b_mom252", 1), ("b_d200", 1), ("b_high", 1), ("b_vol", -1), ("power", -1))}
    G["CYCLE"] = {k: (f5[k], 0) for k in ("sin", "cos")}; G["MSCI"] = {k: (f5[k], 0) for k in ("m_mom63", "m_mom252", "m_d200", "m_high", "m_vol")}
    F = pd.DataFrame({f"{g}.{k}": v[0].astype(float).replace([np.inf, -np.inf], np.nan) for g, q in G.items() for k, v in q.items()}, index=cal); sign = {f"{g}.{k}": v[1] for g, q in G.items() for k, v in q.items()}
    # drift of Bitcoin over 30 days from the long-term trend in log time, slope known at t
    t0 = M5.HALVINGS[0]; x = lg((daily.index - t0).days.values.astype(float)); z = lg(daily.values); n = np.arange(1, len(x) + 1); mx, mz = np.cumsum(x) / n, np.cumsum(z) / n
    sl = (np.cumsum(x * z) / n - mx * mz) / np.maximum(np.cumsum(x * x) / n - mx * mx, 1e-12); i = np.searchsorted(daily.index.values, cal.values) - 1; days = (cal - t0).days.values.astype(float)
    return p, F, sign, sl[i] * lg((days + 30) / days), f5

# ------------------------------------------------------------------ forecasts
GROUPS = ["LIQ", "RATES", "RISK", "GROWTH", "CHAIN", "ATTN", "PRICE", "CYCLE"]; ECON = GROUPS[:4]; NOCAL = GROUPS[:7]
def swing(p):
    r = np.log(p[["BTC", "MSCI"]]).diff(); return (r.pow(2).ewm(halflife=30, min_periods=60).mean() ** .5 * 21 ** .5).values

def scale(X, k, z):
    """scaled training and forecast rows; late columns out, missing values neutral"""
    use = np.isfinite(X[k]).sum(0) >= 500; A, Z = X[k][:, use], X[z][:, use]; m, s = np.nanmean(A, 0), np.nanstd(A, 0) + 1e-9
    f = lambda q: np.nan_to_num(np.clip((q - m) / s, -4, 4)); return f(A), f(Z), use

def direction(p, F, sign, drift, first, seed=SEED, jobs=8, heavy=True, drop=()):
    """direction forecasts z per model for Bitcoin and MSCI World; training only on finished outcomes"""
    y, known = M5.outcomes(p); n = len(p); t0 = int(np.searchsorted(p.index.values, np.datetime64(first))); sg = swing(p); base = np.full(n, np.nan)
    for t in range(300, n): base[t] = y[known <= t, 1].mean()
    dr = np.c_[drift, base]; V = np.clip((y - dr) / sg, -3, 3); cols = {g: [c for c in F if c.startswith(g + ".") and c not in drop] for g in GROUPS + ["MSCI"]}; Z = {}
    ridge = lambda A, v: np.linalg.solve(A.T @ A + .3 * len(A) * np.eye(A.shape[1]), A.T @ v)
    for g in GROUPS + ["MSCI"]:
        o = np.zeros((n, 2)); X = F[cols[g]].values
        for a in (0, 1):
            if (a == 0) == (g == "MSCI") or (a == 1 and g in ("CHAIN", "ATTN", "PRICE", "CYCLE")): continue
            for t in range(t0, n, 21):
                k = np.flatnonzero((known <= t) & np.isfinite(V[:, a])); z = np.arange(t, min(t + 21, n)); A, B, u = scale(X, k, z)
                if u.any(): o[z, a] = B @ ridge(A, V[k, a])
        Z[g] = o
    ms = np.mean([Z[g][:, 1] for g in ECON + ["MSCI"]], 0)                                                                                # one MSCI forecast for all models
    out = {g: Z[g][:, 0] for g in GROUPS} | {"ECONOMY": np.mean([Z[g][:, 0] for g in ECON], 0), "NO CALENDAR": np.mean([Z[g][:, 0] for g in NOCAL], 0), "WITH CALENDAR": np.mean([Z[g][:, 0] for g in GROUPS], 0)}
    s = np.array([sign[c] for g in NOCAL for c in cols[g]], float); X = F[[c for g in NOCAL for c in cols[g]]].values; o = np.zeros(n)
    for t in range(t0, n, 21):
        k = np.flatnonzero((known <= t) & np.isfinite(V[:, 0])); z = np.arange(t, min(t + 21, n)); A, B, u = scale(X, k, z); a, b = (A * s[u]).mean(1), (B * s[u]).mean(1); a0 = a.std() + 1e-9
        o[z] = b / a0 * max(0, (a / a0) @ V[k, 0] / (1.3 * len(k)))
    out["SIGNS"] = o
    if heavy:
        for tag, gs in ((" no cal", NOCAL), (" cal", GROUPS)):
            X = F[[c for g in gs for c in cols[g]]].values
            for name in ("FOREST", "BOOSTING"):
                o = np.zeros(n)
                for t in range(t0, n, 63):
                    k = np.flatnonzero((known <= t) & np.isfinite(V[:, 0])); z = np.arange(t, min(t + 63, n)); A, B, _ = scale(X, k, z)
                    m = RandomForestRegressor(300, min_samples_leaf=60, max_features=.33, n_jobs=jobs, random_state=seed) if name == "FOREST" else HistGradientBoostingRegressor(learning_rate=.03, max_iter=150, max_leaf_nodes=7, min_samples_leaf=100, l2_regularization=10, early_stopping=False, random_state=seed)
                    o[z] = m.fit(A, V[k, 0]).predict(B)
                out[name + tag] = o
    rm = base + sg[:, 1] * ms
    return {k: np.expm1(np.c_[drift + sg[:, 0] * v, rm]) for k, v in out.items()}, t0

def money_rule(p, F, first, groups, lam=.02, drop=()):
    """w = logistic(x b + a): share of Bitcoin, trained on daily log growth after costs; held if w > 1/2"""
    X = F[[c for g in groups for c in F if c.startswith(g + ".") and c not in drop]].values; R = p[["BTC", "MSCI"]].pct_change().values; n = len(p); t0 = int(np.searchsorted(p.index.values, np.datetime64(first))); w = np.full(n, np.nan); cost = e.COST[0] + e.COST[1]
    for t in range(t0, n, 63):
        k = np.arange(260, t - 1); z = np.arange(t, min(t + 63, n)); A, B, _ = scale(X, k, z); A, B = np.c_[A, np.ones(len(A))], np.c_[B, np.ones(len(B))]; rb, rm = R[k + 2, 0], R[k + 2, 1]        # decision at k, trade at the close of k+1, first return k+2
        ok = k + 2 <= t; A, rb, rm = A[ok], rb[ok], rm[ok]; pen = np.r_[np.ones(A.shape[1] - 1), .1] * lam
        def f(b):
            q = 1 / (1 + np.exp(-np.clip(A @ b, -30, 30))); g = 1 + rm + q * (rb - rm); d = np.diff(q); h = np.sqrt(d * d + 1e-6); dq = (rb - rm) / g / len(q); c = cost * d / h / len(q)
            dq[1:] -= c; dq[:-1] += c; return -(np.log(g).mean() - cost * h.mean()) * 252 + (pen * b * b).sum(), -(A.T @ (dq * q * (1 - q))) * 252 + 2 * pen * b
        b = minimize(f, np.zeros(A.shape[1]), jac=True, method="L-BFGS-B", options=dict(maxiter=300)).x; w[z] = 1 / (1 + np.exp(-B @ b))
    return w

def vote(P, R, half=252):
    """P: day x model positions held from t to t+1. Weights from discounted log growth up to t-1 (no look-ahead), all in on the heaviest asset."""
    T, K = P.shape; g = np.log1p(R[np.arange(T)[:, None], P]); s = np.zeros(K); o = np.empty(T, int); d = .5 ** (1 / half)
    for t in range(T):
        w = np.exp(s - s.max()); v = np.bincount(P[t], w, 3); o[t] = v.argmax() if t == 0 or v.max() > 1.0001 * v[o[t - 1]] else o[t - 1]
        if t: s = d * s + g[t - 1]                                                      # one day behind: the return of the trading day itself is not used
    return o
