"""Forecast comparison as fixed in PROTOCOL.md. Usage: python3.14 study.py <repo> <bundle> <out.json>"""
import json, sys, csv, datetime as dt
import numpy as np, pandas as pd
from scipy import stats, optimize, signal
from sklearn.linear_model import LogisticRegression

REPO, BUNDLE, OUT = sys.argv[1:4]
L = lambda n: json.load(open(f"{REPO}/data/{n}"))
T = lambda s: pd.Timestamp(s)

# ---------------------------------------------------------------- data
spot = pd.DataFrame(L("btc-spot-and-ai-index-daily-2023-2026.json")["daily_observations"]).set_index("date_utc")
E = L("btc-consensus-epochs-2023-2026.json")
chain = pd.DataFrame(E["daily_chain_stats"]).set_index("date_utc")
flow = pd.DataFrame(L("etf-and-cme-flows-2024-2026.json")["daily_flows"]).set_index("date_utc")
mnav = pd.DataFrame(L("corporate-treasuries-mnav-2023-2026.json")["daily_mnav"]).set_index("date_utc")
pools = pd.DataFrame([{k: r[k] for k in ("date_utc", "as_of_utc", "block_height_end")}
                      for r in L("mining-pools-and-bip110-2023-2026.json")["daily_pool_snapshots"]]).set_index("date_utc")
days = list(spot.index); N = len(days); idx = {d: i for i, d in enumerate(days)}
assert all((T(b) - T(a)).days == 1 for a, b in zip(days, days[1:])) and list(chain.index) == days
late = {}
for nm, tab in (("chain", chain), ("flow", flow), ("mnav", mnav), ("spot", spot)):
    late[nm] = int(sum(T(a) > T(d + "T23:59:59Z") for d, a in tab["as_of_utc"].items()))
print("records released after their own day end:", late)

C = np.log(spot["btc_close_usd"].to_numpy(float))
H, Lo, Op = (np.log(spot[f"btc_{k}_usd"].to_numpy(float)) for k in ("high", "low", "open"))
gk = 0.5 * (H - Lo) ** 2 - (2 * np.log(2) - 1) * (C - Op) ** 2
assert (gk > 0).all()
ret = np.r_[np.nan, np.diff(C)]
col = lambda t, c: t[c].reindex(days).astype(float)

def usable(tab, c):
    """value by origin day; records released after the day end move to the next day"""
    s = pd.Series(np.nan, index=range(N + 1))
    for d, v, a in zip(tab.index, tab[c], tab["as_of_utc"]):
        if v is None or pd.isna(v): continue
        s[idx[d] + (T(a) > T(d + "T23:59:59Z"))] = float(v)
    return s[:N]
f1 = usable(flow, "etf_net_flow_btc"); fs = f1.dropna()
flow5 = fs.rolling(5).sum().reindex(range(N)).ffill().to_numpy()
basis = usable(flow, "cme_annualized_basis_pct").ffill().to_numpy()
oi = usable(flow, "cme_open_interest_btc").dropna()
oi5 = np.log(oi).diff(5).reindex(range(N)).ffill().to_numpy()
mn = np.log(usable(mnav, "gross_mnav_multiple")).ffill().to_numpy()
hr = col(chain, "estimated_active_hashrate_ehs"); hr7 = np.log(hr.rolling(7).mean()).to_numpy()
subsidy = np.where(np.array(days) < "2024-04-20", 6.25, 3.125)
hp = np.log((chain["blocks_mined"].to_numpy(float) * subsidy + chain["total_fee_btc"].to_numpy(float)) * np.exp(C) / (hr.to_numpy() * 1000))
lagdiff = lambda x, k: np.r_[np.full(k, np.nan), x[k:] - x[:-k]]
X_price = {
    "past returns": np.c_[lagdiff(C, 7), lagdiff(C, 30)],
    "network": np.c_[hp, lagdiff(hr7, 30)],
    "capital flows": np.c_[flow5, basis, oi5, mn],
}
PER = {"primary": ("2026-02-17", N - 1), "second": ("2025-01-12", idx["2026-02-17"])}
def origins(per, h):
    a, last = PER[per]; return np.arange(idx[a], last - h + 1)

# ---------------------------------------------------------------- tests
def nw_t(d, h):
    d = np.asarray(d, float); n = len(d); m = d.mean(); u = d - m; q = max(h - 1, 7)
    v = u @ u / n + 2 * sum((1 - k / (q + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, q + 1))
    c = np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    return m / np.sqrt(v / n) * c, n
def p_better(d, h):          # d = benchmark loss - model loss
    t, n = nw_t(d, h); return float(stats.t.sf(t, n - 1))
def holm(p):
    o = np.argsort(p); out = np.empty(len(p)); r = 0
    for k, i in enumerate(o): r = max(r, (len(p) - k) * p[i]); out[i] = min(1, r)
    return out.tolist()
def ols(X, y): return np.linalg.lstsq(np.c_[np.ones(len(X)), X], y, rcond=None)[0]

res = {"late_records": late}
# ---------------------------------------------------------------- A price
A = []
for h in (1, 7, 30):
    y = np.full(N, np.nan); y[:-h] = C[h:] - C[:-h]
    for per in PER:
        O = origins(per, h); F = {k: np.empty(len(O)) for k in ("historical mean", *X_price)}
        for j, t in enumerate(O):
            tr = np.arange(0, t - h + 1); F["historical mean"][j] = y[tr].mean()
            for k, X in X_price.items():
                ok = tr[np.isfinite(X[tr]).all(1)]; b = ols(X[ok], y[ok]); F[k][j] = b[0] + X[t] @ b[1:]
        F["average of the four"] = np.mean([F[k] for k in ("historical mean", *X_price)], 0)
        for k, f in F.items():
            e0, e1 = y[O] ** 2, (y[O] - f) ** 2
            t, n = nw_t(e0 - (e1 - f ** 2), h)
            A.append(dict(h=h, period=per, model=k, n=n, r2=1 - e1.sum() / e0.sum(), hit=float(np.mean(np.sign(f) == np.sign(y[O]))),
                          up=float(np.mean(y[O] > 0)), p=float(stats.t.sf(t, n - 1)), better=bool(e1.mean() < e0.mean())))
res["A"] = A
# ---------------------------------------------------------------- B volatility
def har_X(v):
    s = pd.Series(v); return np.log(np.c_[v, s.rolling(7).mean(), s.rolling(30).mean()])
def garch_fit(r):
    v0 = r.var()
    def nll(q):
        w, a, b = np.exp(q[0]), 1 / (1 + np.exp(-q[1])), 1 / (1 + np.exp(-q[2]))
        if a + b >= 0.9999: return 1e10
        s = signal.lfilter([1], [1, -b], np.r_[v0, w + a * r[:-1] ** 2])
        return 0.5 * np.sum(np.log(s) + r ** 2 / s)
    best = min((optimize.minimize(nll, [np.log(v0 * 0.05), np.log(a / (1 - a)), np.log(b / (1 - b))], method="Nelder-Mead",
                options=dict(maxiter=2000, xatol=1e-6, fatol=1e-8)) for a, b in ((.05, .9), (.1, .8))), key=lambda o: o.fun)
    return np.exp(best.x[0]), 1 / (1 + np.exp(-best.x[1])), 1 / (1 + np.exp(-best.x[2])), v0
HX = har_X(gk); HARF = {}; B = []
start = 150
gpar = {}
for t in range(idx["2025-01-12"], N, 1):
    if (t - idx["2025-01-12"]) % 30 == 0: cur = garch_fit(ret[1:t + 1])
    gpar[t] = cur
ew = np.full(N, np.nan); ew[30] = np.mean(ret[1:31] ** 2)
for t in range(31, N): ew[t] = .94 * ew[t - 1] + .06 * ret[t] ** 2
for h in (1, 7, 30):
    v = np.full(N, np.nan); cs = np.r_[0, np.cumsum(gk)]; v[:N - h] = (cs[h + 1:] - cs[1:N - h + 1]) / h
    ly = np.log(v); hf = np.full(N, np.nan)
    for t in range(start, N):
        tr = np.arange(29, t - h + 1); b = ols(HX[tr], ly[tr]); s2 = np.var(ly[tr] - np.c_[np.ones(len(tr)), HX[tr]] @ b, ddof=4)
        hf[t] = np.exp(b[0] + HX[t] @ b[1:] + s2 / 2)
    HARF[h] = hf
    for per in PER:
        O = origins(per, h); F = {k: np.empty(len(O)) for k in ("last day", "30-day mean", "expanding mean", "HAR", "EWMA", "GARCH")}
        for j, t in enumerate(O):
            F["last day"][j], F["30-day mean"][j], F["expanding mean"][j] = gk[t], gk[t - 29:t + 1].mean(), gk[:t + 1].mean()
            F["HAR"][j] = hf[t]; ratio = gk[1:t + 1].mean() / np.mean(ret[1:t + 1] ** 2)
            F["EWMA"][j] = ratio * ew[t]
            w, a, b, v0 = gpar[t]; r = ret[1:t + 1]
            s = signal.lfilter([1], [1, -b], np.r_[v0, w + a * r ** 2])[-1]; lr = w / (1 - a - b); g = a + b
            F["GARCH"][j] = ratio * (lr + (s - lr) * np.mean(g ** np.arange(h)))
        Q = {k: v[O] / f - np.log(v[O] / f) - 1 for k, f in F.items()}
        M = {k: (np.log(v[O]) - np.log(f)) ** 2 for k, f in F.items()}
        bench = min(("last day", "30-day mean", "expanding mean"), key=lambda k: Q[k].mean())
        benchM = min(("last day", "30-day mean", "expanding mean"), key=lambda k: M[k].mean())
        for k in F:
            B.append(dict(h=h, period=per, model=k, n=len(O), qlike=Q[k].mean(), mse_log=M[k].mean(), corr_log=float(np.corrcoef(np.log(F[k]), np.log(v[O]))[0, 1]),
                          best_benchmark=bench, gain=1 - Q[k].mean() / Q[bench].mean(), gain_log=1 - M[k].mean() / M[benchM].mean(),
                          p=None if k in ("last day", "30-day mean", "expanding mean") else p_better(Q[bench] - Q[k], h), better=bool(Q[k].mean() < Q[bench].mean())))
res["B"] = B
# ---------------------------------------------------------------- C bands
Cc = []; tau = np.array([.05, .95])
pin = lambda y, q: np.mean(np.maximum(tau * (y[:, None] - q), (tau - 1) * (y[:, None] - q)), 1)
for h in (1, 7):
    y = np.full(N, np.nan); y[:-h] = C[h:] - C[:-h]; z = y / np.sqrt(h * HARF[h])
    for per in PER:
        O = origins(per, h); F = {k: np.empty((len(O), 2)) for k in ("historical quantiles", "normal, constant variance", "HAR volatility")}
        for j, t in enumerate(O):
            tr = np.arange(0, t - h + 1)
            F["historical quantiles"][j] = np.quantile(y[tr], tau)
            F["normal, constant variance"][j] = stats.norm.ppf(tau) * np.sqrt(h * np.mean(ret[1:t + 1] ** 2))
            zz = z[tr]; F["HAR volatility"][j] = np.quantile(zz[np.isfinite(zz)], tau) * np.sqrt(h * HARF[h][t])
        P = {k: pin(y[O], q) for k, q in F.items()}; bench = min(list(F)[:2], key=lambda k: P[k].mean())
        for k, q in F.items():
            Cc.append(dict(h=h, period=per, model=k, n=len(O), pinball=P[k].mean(), coverage=float(np.mean((y[O] >= q[:, 0]) & (y[O] <= q[:, 1]))),
                           below=float(np.mean(y[O] < q[:, 0])), above=float(np.mean(y[O] > q[:, 1])), width=float(np.mean(q[:, 1] - q[:, 0])), best_benchmark=bench,
                           gain=1 - P[k].mean() / P[bench].mean(), p=p_better(P[bench] - P[k], h) if k == "HAR volatility" else None, better=bool(P[k].mean() < P[bench].mean())))
res["C"] = Cc
# ---------------------------------------------------------------- D large moves
def auc(s, e):
    r = stats.rankdata(s); n1 = e.sum(); n0 = len(e) - n1
    return float((r[e].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else None
D = []; h = 7; y = np.full(N, np.nan); y[:-h] = np.expm1(C[h:] - C[:-h])
XD = {"HAR volatility": np.log(HARF[7])[:, None], "capital flows + network": np.c_[X_price["capital flows"], X_price["network"]]}
rng = np.random.default_rng(20261223)
for ev, fn in (("fall of 10% or more", lambda r: r <= -.10), ("move of 10% or more, either way", lambda r: abs(r) >= .10)):
    for per in PER:
        O = origins(per, h); e = fn(y); F = {"base rate": np.empty(len(O)), **{k: np.empty(len(O)) for k in XD}}
        for j, t in enumerate(O):
            tr = np.arange(0, t - h + 1); F["base rate"][j] = e[tr].mean()
            for k, X in XD.items():
                ok = tr[np.isfinite(X[tr]).all(1)]; m, s = X[ok].mean(0), X[ok].std(0)
                F[k][j] = LogisticRegression(C=1.0, max_iter=500).fit((X[ok] - m) / s, e[ok]).predict_proba(((X[t] - m) / s)[None])[0, 1]
        S = {k: (f - e[O]) ** 2 for k, f in F.items()}
        for k, f in F.items():
            bs = []
            for _ in range(2000):
                b = np.concatenate([np.arange(i, i + 21) for i in rng.integers(0, len(O) - 20, len(O) // 21 + 1)])[:len(O)]
                a = auc(f[b], e[O][b]);  bs += [a] if a is not None else []
            starts = int(np.sum(e[O] & ~np.r_[False, e[O][:-1]]))
            D.append(dict(event=ev, period=per, model=k, n=len(O), events=int(e[O].sum()), clusters=starts, brier=S[k].mean(), skill=1 - S[k].mean() / S["base rate"].mean(),
                          auc=auc(f, e[O]), auc_ci=np.quantile(bs, [.025, .975]).tolist(), p=None if k == "base rate" else p_better(S["base rate"] - S[k], h), better=bool(S[k].mean() < S["base rate"].mean())))
res["D"] = D
# ---------------------------------------------------------------- E difficulty
ep = pd.DataFrame(E["epochs"]).set_index("epoch_index"); dif = ep["difficulty"].astype(float)
chg = {k: 100 * (dif[k + 1] / dif[k] - 1) for k in ep.index[:-1]}
rows = []
def close_before(ts):    # last daily close not later than ts
    return idx[(T(ts) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")] if (T(ts) - pd.Timedelta(days=1)) >= T("2023-01-01T00:00:00Z") else None
px14 = {}
for k in ep.index:
    i = close_before(ep.prev_epoch_end_header_utc[k]); px14[k] = C[i] - C[i - 14] if i is not None and i >= 14 else np.nan
snap = [(int(h_), T(a)) for h_, a in zip(pools["block_height_end"], pools["as_of_utc"])]
for k in ep.index[12:-1]:
    past = [j for j in chg if j < k]   # change at the end of epoch j is known when epoch k starts
    r = dict(epoch=int(k), end=ep.end_block_header_utc[k], actual=chg[k], none=0.0, mean=np.mean([chg[j] for j in past]), last=chg[k - 1])
    tr = [j for j in past if np.isfinite(px14[j])]; b = ols(np.array([[px14[j]] for j in tr]), np.array([chg[j] for j in tr])); r["price"] = b[0] + b[1] * px14[k]
    t0 = T(ep.prev_epoch_end_header_utc[k]); s0 = int(ep.start_height[k])
    for q in (.25, .5, .75):
        for hh, a in snap:
            done = hh - s0 + 1
            if done >= q * 2016:
                r[f"pace{int(q*100)}"] = 100 * (1209600 / ((a - t0).total_seconds() / done * 2016) - 1) if done < 2016 else np.nan
                r[f"done{int(q*100)}"] = done; break
    rows.append(r)
R = pd.DataFrame(rows); res["E_rows"] = rows; EE = []
for per, m in (("primary", R.end > "2026-02-17T23:59:59Z"), ("second", (R.end >= "2024-01-01") & (R.end <= "2026-02-17T23:59:59Z"))):
    S = R[m]
    for k in ("none", "mean", "last", "price", "pace25", "pace50", "pace75"):
        ok = S[k].notna(); d0 = (S.actual - 0).abs()[ok]; d1 = (S.actual - S[k]).abs()[ok]
        EE.append(dict(period=per, model=k, n=int(ok.sum()), mae=d1.mean(), mae_none=d0.mean(), rmse=float(np.sqrt(np.mean((S.actual - S[k])[ok] ** 2))), sign=float(np.mean(np.sign(S[k][ok]) == np.sign(S.actual[ok]))),
                       gain=1 - d1.mean() / d0.mean(), p=None if k == "none" else float(stats.wilcoxon(d0 - d1, alternative="greater").pvalue), better=bool(d1.mean() < d0.mean())))
res["E"] = EE
# ---------------------------------------------------------------- F fixed origin
t = idx["2026-02-17"]; r = ret[1:t + 1] - ret[1:t + 1].mean(); n = len(r); K = 292; blk = 20
st = rng.integers(0, n - blk + 1, (20000, K // blk + 1)); path = r[(st[:, :, None] + np.arange(blk)).reshape(20000, -1)[:, :K]].cumsum(1)
q = np.exp(C[t] + np.quantile(path, [.05, .5, .95], axis=0)).T
m = pd.read_csv(f"{BUNDLE}/hindcast-daily-summary.csv"); real = m.realized_spot_btc_usd.to_numpy(); assert np.allclose(real, np.exp(C[t + 1:t + 293]))
tt = np.array([.05, .5, .95]); pb = lambda q: float(np.mean(np.maximum(tt * (real[:, None] - q), (tt - 1) * (real[:, None] - q))))
mq = m[["hc_spot_q05", "hc_spot_q50", "hc_spot_q95"]].to_numpy()
res["F"] = {k: dict(pinball=pb(v), coverage=float(np.mean((real >= v[:, 0]) & (real <= v[:, 2]))), median_rmse=float(np.sqrt(np.mean((real - v[:, 1]) ** 2))), end=v[-1].tolist()) for k, v in (("resampled returns", q), ("coupled model", mq))}
res["F_bands"] = q.tolist()

# ---------------------------------------------------------------- verdicts
key = {"A": ("model", "h"), "B": ("model", "h"), "C": ("model", "h"), "D": ("model", "event"), "E": ("model",)}
for fam, ks in key.items():
    pr = [r for r in res[fam] if r["period"] == "primary" and r["p"] is not None]
    for r, q_ in zip(pr, holm(np.array([r["p"] for r in pr]))):
        r["holm"] = q_; o = next(s for s in res[fam] if s["period"] == "second" and all(s[k] == r[k] for k in ks))
        r["useful"] = bool(r["better"] and o["better"] and q_ < .05)
json.dump(res, open(OUT, "w"), indent=1, default=float)
pd.set_option("display.width", 220, "display.max_columns", 30, "display.max_rows", 200, "display.float_format", "{:.4f}".format)
for fam in "ABCDE":
    print("\n==", fam); print(pd.DataFrame(res[fam]).drop(columns=[c for c in ("auc_ci",) if fam == "D"]).to_string(index=False))
print("\n== F", json.dumps(res["F"], indent=1))
