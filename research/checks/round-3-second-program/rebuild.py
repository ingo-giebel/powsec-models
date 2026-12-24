"""Second implementation of the round 3 passes, written from the protocols. Imports no round 3 code."""
import json, sys
from datetime import date, timedelta
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(7)
load = lambda p: json.load(open(R / p))
END = "2026-12-22"

def expanding(X, y, lag, first, start):
    """OLS refitted every day on rows first..t-lag; returns prediction and residual variance."""
    n, k = X.shape; A = np.c_[np.ones(n), X]
    S, b, yy = np.zeros((k+1, k+1)), np.zeros(k+1), 0.0
    pred, var, used, m = np.full(n, np.nan), np.full(n, np.nan), first, 0
    for t in range(n):
        while used <= t - lag:
            a = A[used]; S += np.outer(a, a); b += a*y[used]; yy += y[used]**2; m += 1; used += 1
        if t >= start and m > 60:
            w = np.linalg.solve(S, b); pred[t] = A[t] @ w; var[t] = max(yy - w @ b, 0)/(m-k-1)
    return pred, var

def roll(v, k):
    c = np.r_[0, np.cumsum(v)]; out = np.full(len(v), np.nan); out[k-1:] = (c[k:]-c[:-k])/k; return out

def ahead(v, h):
    c = np.r_[0, np.cumsum(v)]; out = np.full(len(v), np.nan); out[:len(v)-h] = (c[h+1:]-c[1:len(v)-h+1])/h; return out

class Series:
    def __init__(s, c):
        s.days = sorted(d for d in c if d <= END)
        assert (date.fromisoformat(s.days[-1])-date.fromisoformat(s.days[0])).days == len(s.days)-1, "gap"
        o, h, l, s.close = np.log(np.array([c[d][:4] for d in s.days], float)).T
        s.span = 100*(np.exp(h-l)-1); s.low = l
        s.var = np.maximum(.5*(h-l)**2-(2*np.log(2)-1)*(s.close-o)**2, 1e-7)
        s.ret = np.r_[0, np.diff(s.close)]; s.wd = np.array([date.fromisoformat(d).weekday() for d in s.days])
        s.tom = (s.wd+1) % 7; s.weekend = s.tom >= 5; s.n = len(s.days)
    def i(s, d): return s.days.index(d)
    def swing(s):
        loss = np.minimum(s.ret, 0)
        X = np.column_stack([np.log(s.var), np.log(roll(s.var, 7)), np.log(roll(s.var, 30)), s.tom == 5, s.tom == 6, s.tom == 0, loss, roll(loss, 7)*7]).astype(float)
        X[:29] = 0
        p, v = expanding(X, np.log(ahead(s.var, 1)), 1, 29, 120)
        return np.exp(p+v/2)

def rules(y, weekend, f, start, stat):
    """all / all same type / 365 / 365 same type, using outcomes known at t (index < t)."""
    out = {k: np.full((len(y),)+np.shape(stat(np.zeros(3))), np.nan) for k in ("all", "all wd", "365", "365 wd")}
    for t in range(start, len(y)):
        past, w = y[:t], weekend[:t]; q, qw = past[-365:], w[-365:]
        out["all"][t] = stat(past); out["all wd"][t] = stat(past[w == weekend[t]])
        out["365"][t] = stat(q); out["365 wd"][t] = stat(q[qw == weekend[t]])
    return out

TAU = np.array([.05, .95])
pin = lambda y, q: np.mean(np.maximum(TAU*(y[:, None]-q), (TAU-1)*(y[:, None]-q)), axis=1)
def boot(d, block=28, draws=4000):
    n = len(d); c = np.r_[d, d[:block]]-d.mean(); cs = np.r_[0, np.cumsum(c)]; k = int(np.ceil(n/block))
    st = rng.integers(0, n, (draws, k)); m = (cs[st+block]-cs[st]).sum(1)/(k*block)
    return float((1+(m >= d.mean()).sum())/(draws+1))
def report(name, L, model, idx, h=1):
    m = {k: v[idx].mean() for k, v in L.items()}; best = min((k for k in m if k != model), key=m.get)
    p = max(boot((L[k]-L[model])[idx]) for k in m if k != model)
    print(f"{name:46s} n {len(idx):5d} gain {100*(1-m[model]/m[best]):6.2f}%  vs {best:12s} p {p:.4f}"); return best

def logit_fit(x, e, ridge=1.0):
    m, s = x.mean(), x.std(); z = np.c_[np.ones(len(x)), (x-m)/s]; w = np.zeros(2); P = np.diag([0, ridge])
    for _ in range(40):
        p = 1/(1+np.exp(-z @ w)); g = z.T @ (e-p)-P @ w; H = (z*(p*(1-p))[:, None]).T @ z+P; d = np.linalg.solve(H, g); w += d
        if np.abs(d).max() < 1e-9: break
    return lambda q: 1/(1+np.exp(-(w[0]+w[1]*(q-m)/s)))

def range_and_move(s, sw, start, avg=True):
    y = np.r_[np.diff(s.close), np.nan]; z = y/np.sqrt(sw); q = lambda v: np.quantile(v, TAU)
    r = rules(y, s.weekend, None, start, q); full = np.full((s.n, 2), np.nan); two = full.copy()
    for t in range(start, s.n):
        k = z[:t]; k = k[np.isfinite(k)]; full[t] = np.quantile(k, TAU)*np.sqrt(sw[t]); two[t] = np.quantile(z[max(0, t-730):t][np.isfinite(z[max(0, t-730):t])], TAU)*np.sqrt(sw[t])
    new = (two+r["365 wd"])/2
    LR = {k: pin(y, v) for k, v in r.items()} | {"present": pin(y, full), "new": pin(y, new)}
    e = (np.abs(np.expm1(y)) >= .04).astype(float); pr = rules(e, s.weekend, None, start, lambda v: v.mean()); x = np.log(sw); pm = np.full(s.n, np.nan)
    for t in range(start, s.n):
        ok = np.isfinite(x[:t]); pm[t] = logit_fit(x[:t][ok], e[:t][ok])(x[t])
    LM = {k: (v-e)**2 for k, v in pr.items()} | {"present": (pm-e)**2}
    cov = lambda b, idx: 100*np.mean((y[idx] >= b[idx, 0]) & (y[idx] <= b[idx, 1])); wid = lambda b, idx: 100*np.mean(b[idx, 1]-b[idx, 0])
    return LR, LM, new, full, r, cov, wid
drop = lambda L, *k: {a: b for a, b in L.items() if a not in k}

print("== A volume (Coinbase)"); raw = load("round3-direction/data/btc-coinbase.json"); c = {d: (v["open"], v["high"], v["low"], v["close"]) for d, v in raw.items()}
c["2017-04-15"] = (1169.53, 1192.5, 1165.0, 1173.45); s = Series(c); vol = np.array([raw[d]["vol"] for d in s.days]); lv = np.log(vol)
for h in (1, 7):
    Y = np.log(ahead(vol, h)); base = np.column_stack([lv, np.log(roll(vol, 7)), np.log(roll(vol, 30))])
    ex = [np.log(s.var), np.log(roll(s.var, 7))]
    if h == 1: ex = [(s.tom == d).astype(float) for d in range(6)]+ex
    F = {}
    for nm, X in (("U1", base), ("U2", np.column_stack([base]+ex))):
        X = X.copy(); X[:29] = 0; F[nm] = expanding(X, Y, h, 29, 300)[0]
    F |= {"last": lv, "7d": base[:, 1], "30d": base[:, 2]}
    if h == 1: F["same wd"] = np.r_[np.full(6, np.nan), lv[:-6]]
    L = {k: (v-Y)**2 for k, v in F.items()}
    for nm in ("U1", "U2"):
        for a, b in (("2020-01-01", "2022-12-31"), ("2023-01-01", END), ("2020-01-01", END)):
            idx = np.arange(s.i(a), s.i(b)-h+1); best = report(f"volume {h}d {nm} {a[:4]}-{b[:4]}", drop(L, "U2" if nm == "U1" else "U1"), nm, idx)
        miss = lambda k: 100*np.median(np.abs(np.expm1(F[k][idx]-Y[idx]))); print("    median miss", round(miss(nm), 1), "rules", {k: round(miss(k), 1) for k in F if k[0] != "U"})

print("== B span (Bitstamp)"); b = load("round3-direction/data/btc-bitstamp-round2.json"); s = Series(b); sp = np.maximum(s.span, .01); ls = np.log(sp); y = np.r_[sp[1:], np.nan]
loss = np.minimum(s.ret, 0); X = np.column_stack([ls, roll(ls, 7), roll(ls, 30), s.tom == 5, s.tom == 6, s.tom == 0, loss, roll(loss, 7)*7]).astype(float); X[:29] = 0
F = {"H2": np.exp(expanding(X, np.log(y), 1, 29, 400)[0]), "last": sp, "7 mean": roll(sp, 7), "30 mean": roll(sp, 30)}
sw = np.lib.stride_tricks.sliding_window_view
for k in (7, 30): F[f"{k} med"] = np.r_[np.full(k-1, np.nan), np.median(sw(sp, k), axis=1)]
kind = {5: 1, 6: 2}; g = np.array([kind.get(d, 0) for d in s.wd]); gt = np.array([kind.get(d, 0) for d in s.tom])
for nm in ("all med", "30 med wd", "365 med", "365 med wd"): F[nm] = np.full(s.n, np.nan)
for t in range(800, s.n):
    p = sp[:t+1]; med = np.median(p); F["all med"][t] = med; F["30 med wd"][t] = F["30 med"][t]*np.median(p[g[:t+1] == gt[t]])/med
    q, w = sp[t-364:t+1], s.wd[t-364:t+1] >= 5; F["365 med"][t] = np.median(q); F["365 med wd"][t] = np.median(q[w == s.weekend[t]])
L = {k: np.abs(v-y) for k, v in F.items()}
for a, e in (("2020-01-01", "2022-12-31"), ("2023-01-01", END), ("2020-01-01", END)):
    idx = np.arange(s.i(a), s.i(e)); best = report(f"span H2 {a[:4]}-{e[:4]}", L, "H2", idx); print("    mean miss", {k: round(v[idx].mean(), 2) for k, v in L.items()})

print("== C range average, two years, and the present models")
def run(name, s, periods, start=250):
    v = s.swing(); LR, LM, new, full, r, cov, wid = range_and_move(s, v, start)
    for a, e in periods:
        idx = np.arange(s.i(a), s.i(e)); t = f"{name} {a[:7]}..{e[:4]}"
        report(t+" range NEW, all rules", drop(LR, "present"), "new", idx); report(t+" range present, all rules", drop(LR, "new"), "present", idx); report(t+" range present, old rules", drop(LR, "new", "365", "365 wd"), "present", idx)
        report(t+" move present, all rules", LM, "present", idx); report(t+" move present, old rules", drop(LM, "365", "365 wd"), "present", idx)
        print(f"    coverage new {cov(new, idx):.1f} present {cov(full, idx):.1f} rule {cov(r['365 wd'], idx):.1f}; width new {wid(new, idx):.1f} present {wid(full, idx):.1f} rule {wid(r['365 wd'], idx):.1f}; new vs present {100*(1-LR['new'][idx].mean()/LR['present'][idx].mean()):.2f}%")
    return s, LR, LM
btc = run("BTC", Series(c), (("2016-07-01", "2022-12-31"), ("2023-01-01", END)))
def clean(main, second, third):
    out, days = {}, []; d, last = date.fromisoformat(min(main)), date.fromisoformat(END); n = 0
    while d <= last:
        k = d.isoformat(); v = main.get(k); refs = [x[k] for x in (second, third) if k in x and x[k][1] > x[k][2]]
        if v is None: v = refs[0] if refs else [prev[3]]*4; n += 1
        elif refs and np.log(v[1]/v[2])-np.log(refs[0][1]/refs[0][2]) > .25: v = refs[0]; n += 1
        out[k] = prev = v; d += timedelta(1)
    return out, n
coins = {}
for sym, first, a, b2 in (("ETH", "2016-06-01", "coinbase", "bitstamp"), ("LTC", "2016-09-01", "coinbase", "bitstamp"), ("XRP", "2017-02-01", "bitstamp", "coinbase"), ("BCH", "2018-01-01", "bitstamp", "coinbase"), ("ETC", "2018-09-01", "coinbase", "bitstamp"), ("XLM", "2019-04-01", "coinbase", "bitstamp")):
    m, q, z = (load(f"round3-horizon/data/{sym}-{e}.json") for e in (a, b2, "bitfinex")); m = {d: v for d, v in m.items() if d >= first}; cc, n = clean(m, q, z); s = Series(cc); print(sym, s.days[0], s.n, "replaced", n)
    coins[sym] = run(sym, s, ((s.days[500], END), ("2023-01-01", END)))
print("== pooled over the six coins, day means")
def pool(j, model, omit, since):
    days = [d for d in coins["ETH"][0].days if d >= since and d < END]; keys = [k for k in coins["ETH"][j] if k not in omit]; L = {}
    for k in keys:
        M = np.full((len(coins), len(days)), np.nan)
        for a, x in enumerate(coins.values()):
            pos = {d: i for i, d in enumerate(x[0].days)}
            for b, d in enumerate(days):
                if pos.get(d, -1) >= 347: M[a, b] = x[j][k][pos[d]]
        L[k] = M
    ok = np.isfinite(L[model]).any(0); return {k: np.nanmean(v[:, ok], 0) for k, v in L.items()}
for since in ("2016-01-01", "2023-01-01"):
    for j, nm in ((1, "range"), (2, "move")):
        for lab, om in (("old rules", ("new", "365", "365 wd")), ("all rules", ("new",))):
            L = pool(j, "present", om, since); report(f"six coins {nm} {lab} since {since[:4]}", L, "present", np.arange(len(L["present"])))
    L = pool(1, "new", ("present",), since); report(f"six coins range NEW all rules since {since[:4]}", L, "new", np.arange(len(L["new"])))
print("== fees on the six coins")
FL = {1: {}, 7: {}}
for sym, (s, _, _) in coins.items():
    rows = {r["time"][:10]: (float(r["FeeTotNtv"]), float(r["BlkCnt"])) for r in load(f"round3-horizon/data/{sym}-fees.json")}; f, cn = np.array([rows[d] for d in s.days]).T
    for h in (1, 7):
        Y = np.log(ahead(f, h)); X = [np.log(f), np.log(roll(f, 7)), np.log(roll(f, 30))]; P = {"last": X[0], "7d": X[1], "30d": X[2]}
        if h == 1: P["same wd"] = np.r_[np.full(6, np.nan), X[0][:-6]]; X = X+[(s.tom == d).astype(float) for d in range(6)]+[np.log(cn), np.log(roll(s.var, 7))]
        X = np.column_stack(X); X[:29] = 0; P["model"] = expanding(X, Y, h, 29, 400)[0]; L = {k: (v-Y)**2 for k, v in P.items()}; idx = np.arange(500, s.n-h); report(f"{sym} fees {h}d", L, "model", idx)
        med = {k: 100*np.median(np.abs(np.expm1(v[idx]-Y[idx]))) for k, v in P.items()}; print("    median miss", {k: round(v, 1) for k, v in med.items()}); FL[h][sym] = {k: dict(zip(np.array(s.days)[idx], v[idx])) for k, v in L.items()}
for h in (1, 7):
    days = sorted(set().union(*[set(x["model"]) for x in FL[h].values()])); keys = list(FL[h]["ETH"]); L = {k: np.array([np.mean([x[k][d] for x in FL[h].values() if d in x[k]]) for d in days]) for k in keys}; report(f"six coins fees {h}d pooled", L, "model", np.arange(len(days)))
