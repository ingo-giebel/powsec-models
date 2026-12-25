"""Round 11, parts B and C: alarms before great falls without rhythm or calendar, tested on every coin ever traded against Tether at Binance and on 98 markets. Read ../PLAN.md first."""
import sys; from pathlib import Path
H11 = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(H11.parent / "round10/code"), str(H11.parent / "round9/code")]
from general10 import *
from scipy.optimize import minimize
YEARS11 = range(2019, 2027); K0 = 1.5; B0 = r.ix(p, "2019-01-02"); HID = (24, 12); FIVE = ("ETH", "LTC", "XRP", "BCH", "XLM", "BTC", "BCC", "BCHABC", "BCHSV"); SW = [9, 10]
STABLE = set("USDC TUSD PAX BUSD USDP FDUSD DAI SUSD USDS USDSB UST USTC USD1 USDE XUSD BFUSD RLUSD AEUR EURI EUR GBP AUD TRY BRL RUB UAH NGN ZAR JPY BIDR IDRT BVND BKRW VAI EURS USDSOLD PYUSD U USDD GUSD LUSD FRAX KGST RWUSD USDEB".split()); OTHER = set("WNXM PAXG XAUT WBTC WBETH BNSOL BTCB BETH WSTETH CBBTC WAXL_".split())
expit = lambda x: 1 / (1 + np.exp(-np.clip(x, -35, 35))); logit = lambda q: np.log(np.clip(q, 1e-6, 1 - 1e-6) / (1 - np.clip(q, 1e-6, 1 - 1e-6)))
def coins():
    """clean series of daily closes; returns {name: log price by day} and the list of excluded names"""
    D = json.load(open(H11 / "data/coins.json")); base = {s[:-4] for s in D}; out, no, cuts = {}, [], []
    for s, d in D.items():
        b = s[:-4]; lev = any(b.endswith(x) and (b[:-len(x)] in base or b == x) for x in ("UP", "DOWN", "BULL", "BEAR")) or b in ("BULL", "BEAR")
        if b in STABLE or b in OTHER or lev or b in FIVE: no.append(b); continue
        q = pd.Series(d["close"], pd.to_datetime(d["days"]), dtype=float); q = q[q > 0]; q = q[~q.index.duplicated(keep="last")]; l = np.log(q); gap = l.index.to_series().diff().dt.days.fillna(1).values; ch = l.diff().fillna(0).abs().values; at = [0, *np.flatnonzero((gap >= 3) & (ch > np.log(3))), len(l)]
        for i, (a, z) in enumerate(zip(at, at[1:])):
            if i or len(at) > 2: cuts.append((b, str(l.index[a].date()), round(float(np.exp(l.iloc[a] - l.iloc[a - 1])), 4) if i else None, z - a))
            out[b + (f"#{i + 1}" if i else "")] = l.iloc[a:z]
    return out, no, cuts
def fall(l, days=30):
    """1 if a close within `days` calendar days lies K0 usual swings below today's; nan while the window is open. Also swing and the row on which the outcome is known"""
    x = l.values; m = len(x); sg_ = ((l.diff().pow(2).ewm(halflife=30, min_periods=60).mean() * 21) ** .5).values; e_ = np.searchsorted(l.index.values, (l.index + pd.Timedelta(days=days)).values, side="right") - 1; y = np.full(m, np.nan)
    for t in range(m):
        if np.isfinite(sg_[t]) and e_[t] > t: y[t] = float(x[t + 1:e_[t] + 1].min() - x[t] <= -K0 * sg_[t])
    return y, sg_, (l.index + pd.Timedelta(days=days)).values
def inputs3(X, sg_): s = pd.Series(np.log(sg_ + 1e-9)); return np.c_[X[:, SW[0]], X[:, SW[1]], (s - s.expanding(120).mean()).values]
def coin_table(l):
    """on the US calendar; the last day of a delisted coin ends its open windows with the prices that existed"""
    c = l.reindex(CAL[(CAL >= l.index[0]) & (CAL <= l.index[-1])], method="ffill"); X = m9.features(c); y, s, kn = fall(c); over = kn <= np.datetime64(CAL[-1]); y[~over] = np.nan; return dict(ix=np.searchsorted(CAL.values, c.index.values), fresh=np.isin(c.index.values, l.index.values), lp=c.values, X=X, S3=inputs3(X, s), y=y, sg=s, known=kn)
def raw_series():
    """the 98 markets without the cut of daily changes at 30%, for the money that would have been made"""
    out = {}
    for f in sorted((R9 / "data").glob("*.json")):
        q = json.load(open(f))["chart"]["result"][0]; c = q["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["indicators"]["quote"][0]["close"]; s = pd.Series(c, pd.to_datetime(q["timestamp"], unit="s", utc=True).tz_convert(q["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(), dtype=float).dropna(); s = s[s > 0]; out[f.stem] = np.log(s[~s.index.duplicated(keep="last")])
    return out
def market_table(l):
    """own sessions of the 98 markets, great fall within 21 sessions"""
    x = l.values; s = ((l.diff().pow(2).ewm(halflife=30, min_periods=60).mean() * 21) ** .5).values; X = m9.features(l); y = np.full(len(x), np.nan)
    for t in range(len(x) - 21):
        if np.isfinite(s[t]) and s[t] > 1e-4: y[t] = float(x[t + 1:t + 22].min() - x[t] <= -K0 * s[t])
    kn = np.r_[l.index.values[21:], np.full(21, np.datetime64("2100-01-01"))].astype("datetime64[ns]"); return dict(day=l.index.values, lp=x, X=X, S3=inputs3(X, s), y=y, sg=s, known=kn)
def logistic(A, y, pen=.03):
    """logistic regression, also for shares as outcome"""
    A = np.c_[A, np.ones(len(A))]; w = np.r_[np.full(A.shape[1] - 1, pen), 0]
    def f(b): z = A @ b; q = expit(z); return float((np.logaddexp(0, z) - y * z).mean() + .5 * (w * b * b).sum()), A.T @ (q - y) / len(y) + w * b
    return minimize(f, np.zeros(A.shape[1]), jac=True, method="L-BFGS-B").x
def rows(tabs, year, key):
    """every fifth day with an outcome known before January 1"""
    c = np.datetime64(f"{year}-01-01"); A, Y = [], []
    for t in tabs: ok = np.isfinite(t["X"]).all(1) & np.isfinite(t["S3"]).all(1) & np.isfinite(t["y"]) & (t["known"] < c); k = np.flatnonzero(ok)[::5]; A.append(t[key][k]); Y.append(t["y"][k])
    return np.concatenate(A), np.concatenate(Y)
def storm(a):
    """storm network: three runs of five networks 14-24-12-1; returns its weights and the usual frequency"""
    y, s, A, Y = a; torch.set_num_threads(1); mu, sd = A.mean(0), A.std(0) + 1e-6; S_ = ((A - mu) / sd).astype("float32"); T = torch.from_numpy(Y.astype("float32")); seed = m9.SEED + 7000 + 1000 * s + y; N = nets8.Net(14, HID, 1, seed); rng = np.random.default_rng(seed); opt = torch.optim.Adam(N.parameters(), .003)
    for i in range(1500):
        if i == 1000: opt.param_groups[0]["lr"] = .001
        j = rng.integers(0, len(S_), (nets8.MEMBERS, 512)); l = torch.nn.functional.binary_cross_entropy_with_logits(N(torch.from_numpy(S_[j]))[..., 0], T[j]) * nets8.MEMBERS + 1e-4 * sum((w ** 2).sum() for w in N.parameters()); opt.zero_grad(); l.backward(); opt.step()
    return y, s, (mu, sd, [w.detach().numpy() for w in N.W], [b.detach().numpy() for b in N.B], N.O.detach().numpy(), N.o.detach().numpy())
def forward(net, X):
    mu, sd, W, B, O, o = net; ok = np.isfinite(X).all(1); h = np.broadcast_to(((np.nan_to_num(X) - mu) / sd), (len(O), *X.shape))
    for w, b in zip(W, B): h = np.tanh(h @ w + b)
    return np.where(ok, expit((h @ O + o)[..., 0]).mean(0), np.nan)
def fit_all(tabs, first=2014, last=2026):
    """per year: networks, swing-only regression, usual frequency"""
    J, out = [], {}
    for y in range(first, last + 1):
        A, Y = rows(tabs, y, "X"); S3, _ = rows(tabs, y, "S3"); m, s = S3.mean(0), S3.std(0) + 1e-9; out[y] = dict(usual=float(Y.mean()), cases=len(Y), swing=(m, s, logistic((S3 - m) / s, Y)), nets=[None] * 3); J += [(y, k, A, Y) for k in range(3)]
    with ProcessPoolExecutor(12) as ex:
        for y, k, N in ex.map(storm, J): out[y]["nets"][k] = N
    return out
def chances(t, days, M, first=2014):
    """chance of a great fall per day from both models, and the usual frequency"""
    yr = pd.DatetimeIndex(days).year.values; n_ = len(yr); a, b, u = (np.full(n_, np.nan) for _ in range(3))
    for y in range(first, 2027):
        k = np.flatnonzero(yr == y)
        if len(k): a[k] = np.mean([forward(N, t["X"][k]) for N in M[y]["nets"]], 0); m, s, w = M[y]["swing"]; z = (t["S3"][k] - m) / s; b[k] = expit(np.c_[z, np.ones(len(k))] @ w); u[k] = M[y]["usual"]
    return a, b, u
def share(ratio, band=.2):
    """target share min(1, ratio); moves only if the target is at least `band` away; nan: no change"""
    q = np.empty(len(ratio)); cur = None
    for t, x in enumerate(np.minimum(1, ratio)):
        if cur is None: cur = 1. if not np.isfinite(x) else x
        elif np.isfinite(x) and abs(x - cur) >= band - 1e-9: cur = x
        q[t] = cur
    return q
def trend(lp, k=200): a = pd.Series(np.exp(lp)); m = a.rolling(k, min_periods=100).mean(); return np.where(m.isna(), 1., (a > m).astype(float))
def stop(lp, sg_):
    """out 1.5 swings below the highest close since entry, back in at a new high of 21 trading days"""
    q = np.ones(len(lp)); on, top = True, lp[0]
    for t in range(len(lp)):
        if on: top = max(top, lp[t]); on = not (np.isfinite(sg_[t]) and lp[t] <= top - K0 * sg_[t])
        elif lp[t] >= lp[max(0, t - 21):t + 1].max(): on, top = True, lp[t]
        q[t] = on
    return q
