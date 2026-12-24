"""Data, features and forecasts. All series end at `cut` before anything is computed."""
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent; PSM = HERE.parents[1]
REPO = PSM / "repository"
sys.path.insert(0, str(REPO / "programs/python"))
import forecast as fc
HALVINGS = pd.to_datetime(["2009-01-03", "2012-11-28", "2016-07-09", "2020-05-11", "2024-04-20", "2028-04-20"])
JOBS = 6
MODELS = ["mean", "trend", "momentum", "power law", "cycle", "published risk", "ridge", "forest", "boosting", "network", "average"]

def yahoo(name, cut):
    r = json.load(open(HERE / f"data/y_{name}.json"))["chart"]["result"][0]
    ix = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").normalize().tz_localize(None)
    s = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], ix, dtype=float).dropna()
    return s[~s.index.duplicated(keep="last")][:cut]

def load(cut):
    cut = pd.Timestamp(cut)
    spy = yahoo("SPY", cut); cal = spy["2011-08-19":].index
    cal = cal[cal <= cut]          # live copy: the caller passes the last complete US trading day
    # Bitcoin at 16:00 New York: the hourly bar that ends then
    z = np.load(PSM / "round4/shared-data/btc-1h.npz")
    h = pd.Series(z["close"], z["ts"])
    tail = json.load(open(HERE / "data/btc-1h-tail.json"))["data"]["ohlc"]
    t = pd.Series([float(b["close"]) for b in tail], [int(b["timestamp"]) for b in tail])
    h = pd.concat([h, t[t.index > h.index[-1]]])
    need = (cal + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC")
    ts = np.array([int(x.timestamp()) - 3600 for x in need])
    pos = np.searchsorted(h.index.values, ts, side="right") - 1
    btc = pd.Series(np.where(pos >= 0, h.values[pos], np.nan), cal)
    candles = json.load(open(PSM / "forecast-models/round2/bitstamp.json"))
    candles = {d: v for d, v in candles.items() if pd.Timestamp(d) < cut}   # candle of day d ends after the US close of d
    daily = pd.Series({pd.Timestamp(d): v[3] for d, v in candles.items()}).sort_index()
    early = cal < pd.Timestamp("2012-01-03")
    btc[early] = daily.reindex(cal[early] - pd.Timedelta(days=1), method="ffill").values
    urth = yahoo("URTH", cut); px = yahoo("5E990100-USD-STRD", cut).reindex(cal, method="ffill")
    m = urth.reindex(cal); first = urth.index[0]
    m[cal < first] = px[cal < first] / px[first] * urth[first]               # price index only before the fund existed
    p = pd.DataFrame({"BTC": btc, "MSCI": m.ffill(), "TBILL": yahoo("BIL", cut).reindex(cal).ffill()})
    for k in ("SPY", "QQQ", "ACWI", "GLD", "IEF"): p[k] = yahoo(k, cut).reindex(cal).ffill()
    p["VIX"] = yahoo("5EVIX", cut).reindex(cal, method="ffill")
    cm = pd.Series({pd.Timestamp(r["time"][:10]): float(r["PriceUSD"]) for r in json.load(open(PSM / "forecast-models/round2/cm.json")) if r.get("PriceUSD") and r["time"][:10] < "2011-08-18"})
    return p, pd.concat([cm, daily]).sort_index(), candles

def features(p, daily, candles):
    cal = p.index; lb, lm = np.log(p.BTC), np.log(p.MSCI); f = {}
    for n, s in (("b", lb), ("m", lm)):
        for k in (21, 63, 252): f[f"{n}_mom{k}"] = s - s.shift(k)
        f[f"{n}_d200"] = s - s.rolling(200).mean()
        f[f"{n}_vol"] = np.log(s.diff().rolling(21).std())
        f[f"{n}_high"] = s - s.rolling(252).max()
    f["b_mom5"] = lb - lb.shift(5)
    f["vix"] = np.log(p.VIX); f["bill"] = np.log(p.TBILL).diff(63); f["bond"] = np.log(p.IEF).diff(63); f["gold"] = np.log(p.GLD).diff(63)
    x = np.log((daily.index - HALVINGS[0]).days.values.astype(float)); y = np.log(daily.values); n = np.arange(1, len(x) + 1)
    mx, my = np.cumsum(x) / n, np.cumsum(y) / n
    b = (np.cumsum(x * y) / n - mx * my) / np.maximum(np.cumsum(x * x) / n - mx * mx, 1e-12); a = my - b * mx
    i = np.searchsorted(daily.index.values, cal.values) - 1                  # last candle finished before the US close
    f["power"] = lb - (a[i] + b[i] * np.log((cal - HALVINGS[0]).days.values.astype(float)))
    j = np.searchsorted(HALVINGS.values, cal.values, side="right") - 1
    ph = 2 * np.pi * (cal.values - HALVINGS.values[j]) / (HALVINGS.values[j + 1] - HALVINGS.values[j])
    f["sin"], f["cos"] = np.sin(ph.astype(float)), np.cos(ph.astype(float))
    mk = fc.Market(candles); n = len(mk.days); s7 = mk.volatility(7, range(fc.FIRST_FIT, n))["model"]
    fall = fc.fall_risk(mk, range(fc.FIRST_FIT, n, 7), 7)[0]["model"]
    d = np.array(pd.to_datetime(mk.days)); i = np.searchsorted(d, cal.values) - 1
    f["swing"] = np.where(i >= 0, np.log(s7)[i], np.nan); f["fall"] = np.where(i >= 0, fall[i], np.nan)
    return pd.DataFrame(f, index=cal)

def outcomes(p, days=30):
    cal = p.index; j = np.searchsorted(cal.values, (cal + pd.Timedelta(days=days)).values, side="right") - 1
    ok = cal + pd.Timedelta(days=days) <= cal[-1]; l = np.log(p[["BTC", "MSCI"]].values)
    y = np.where(ok[:, None], l[j] - l, np.nan); return y, np.where(ok, j, 10**9)      # j: day the outcome is known

SETS = {"trend": (["b_up"], ["m_up"]), "momentum": (["b_mom21", "b_mom63", "b_mom252"], ["m_mom21", "m_mom63", "m_mom252"]),
        "power law": (["power"], []), "cycle": (["sin", "cos"], []), "published risk": (["swing", "fall"], [])}

def fit_predict(kind, X, y, Z, seed):
    m, s = X.mean(0), X.std(0) + 1e-9; X, Z = (X - m) / s, np.clip((Z - m) / s, -5, 5); c, w = y.mean(), y.std(); v = (y - c) / w
    if kind == "ols": g = Z @ np.linalg.lstsq(X, v, rcond=None)[0]
    elif kind == "ridge": g = Z @ np.linalg.solve(X.T @ X + .3 * len(X) * np.eye(X.shape[1]), X.T @ v)
    elif kind == "forest": g = RandomForestRegressor(300, min_samples_leaf=60, max_features=.33, n_jobs=JOBS, random_state=seed).fit(X, v).predict(Z)
    elif kind == "boosting": g = HistGradientBoostingRegressor(learning_rate=.03, max_iter=150, max_leaf_nodes=7, min_samples_leaf=100, l2_regularization=10, early_stopping=False, random_state=seed).fit(X, v).predict(Z)
    else: g = np.mean([MLPRegressor(hidden_layer_sizes=(16, 8), alpha=30, max_iter=150, learning_rate_init=.003, random_state=seed + k).fit(X, v).predict(Z) for k in range(5)], 0)
    return c + w * g

def forecasts(p, f, first="2015-07-01", min_train=500, seed=20261224):
    f = f.copy(); f["b_up"] = (f.b_d200 > 0).astype(float).where(f.b_d200.notna()); f["m_up"] = (f.m_d200 > 0).astype(float).where(f.m_d200.notna())
    y, known = outcomes(p); n = len(p); t0 = int(np.searchsorted(p.index.values, np.datetime64(first)))
    allf = [c for c in f if c not in ("b_up", "m_up", "swing", "fall")]; mf = [c for c in allf if c.startswith("m_")] + ["vix", "bill", "bond", "gold"]
    out = {}
    base = np.full((n, 2), np.nan)
    for t in range(t0, n): k = known <= t; base[t] = y[k].mean(0)
    out["mean"] = base
    for name in MODELS[1:-1]:
        heavy = name in ("forest", "boosting", "network"); step = 63 if heavy else 21
        cols = SETS.get(name, (allf, mf)); kind = name if name in ("ridge", "forest", "boosting", "network") else "ols"
        o = base.copy()
        for a in (0, 1):
            if not cols[a]: continue
            X = f[cols[a]].values; good = np.isfinite(X).all(1)
            for t in range(t0, n, step):
                k = np.flatnonzero((known <= t) & good & np.isfinite(y[:, a])); z = np.arange(t, min(t + step, n)); z = z[good[z]]
                if len(k) >= min_train and len(z): o[z, a] = fit_predict(kind, X[k], y[k, a], X[z], seed)
        out[name] = o
    out["average"] = np.mean([out[k] for k in MODELS[1:-1]], 0)
    return {k: np.expm1(v) for k, v in out.items()}

if __name__ == "__main__":
    cut, dest = sys.argv[1:3]; p, d, c = load(cut); f = features(p, d, c); F = forecasts(p, f)
    pd.to_pickle({"p": p, "f": f, "F": F}, HERE / dest); print(dest, len(p), p.index[0].date(), p.index[-1].date(), "missing prices", int(p[["BTC", "MSCI", "TBILL"]].isna().sum().sum()))
