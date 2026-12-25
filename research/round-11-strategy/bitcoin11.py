"""Round 11, part D: the alarms on Bitcoin, 2020-01-02 to 2026-12-23 (years that we know), with the leverage alarm."""
from eval11 import *
D = pd.read_pickle(H11 / "eval11.pkl"); MD, al, ub, btc = D["models"], D["alarm"], D["alarm_usual"], D["btc"]; back = CAL - pd.Timedelta(days=1)
def daily(x): s = pd.Series(x, dtype=float); s.index = pd.to_datetime(s.index); return s.sort_index()
def at(s): return s.reindex(back, method="ffill", limit=7).values
def leverage():
    """inputs known at the US close: the last value of the day before"""
    m = json.load(open(H11 / "data/margin.json")); assert all(max(m[k]) == "2026-12-23" and len(m[k]) > 3500 for k in ("long", "short")), "borrowed positions are incomplete"; o = json.load(open(H11 / "data/metrics.json"))["BTCUSDT"]; v = json.load(open(H11 / "data/dvol.json"))["BTC"]; f = {}
    for k in ("long", "short"): s = np.log(daily(m[k])).asfreq("D").ffill(limit=7); f[f"borrowed {k}s against their year"] = at(s - s.rolling(365, min_periods=200).mean()); f[f"borrowed {k}s, 30 days"] = at(s - s.shift(30))
    s = np.log(daily({k: float(x["sum_open_interest"]) for k, x in o.items() if float(x["sum_open_interest"]) > 0})).asfreq("D").ffill(limit=7); f["open positions, 30 days"] = at(s - s.shift(30)); f["open positions against their year"] = at(s - s.rolling(365, min_periods=200).mean())
    f["funding rate, 30 days"] = E["ATTN.funding"].values; f["expected against actual swing"] = at(np.log(daily(v))) - np.log(100 * btc["sg"] * 12 ** .5); return pd.DataFrame(f, CAL)
def lev_alarm(X, first=2019):
    y = btc["y"]; kn = btc["known"]; a, u, W = np.full(n, np.nan), np.full(n, np.nan), {}
    for yr in range(first, 2027):
        k = np.flatnonzero((kn < np.datetime64(f"{yr}-01-01")) & np.isfinite(y) & (CAL >= "2017-06-01")); z = np.flatnonzero(CAL.year == yr); use = np.isfinite(X[k]).sum(0) >= 250; m, s = np.nanmean(X[k][:, use], 0), np.nanstd(X[k][:, use], 0) + 1e-9; g = lambda q: np.nan_to_num(np.clip((q[:, use] - m) / s, -4, 4)); w = logistic(g(X[k]), y[k]); a[z] = expit(np.c_[g(X[z]), np.ones(len(z))] @ w); u[z] = y[k].mean(); W[yr] = dict(zip(np.array(XL.columns)[use], w[:-1].round(3).tolist()))
    return a, u, W
if __name__ == "__main__":
    XL = leverage(); print(XL.notna().idxmax().astype(str).to_dict()); a, b, u = chances(btc, CAL, MD); lv, lu, W = lev_alarm(XL.values); print("leverage alarm", {y: W[y] for y in (2020, 2023, 2026)}); us = pd.Series(btc["sg"]).expanding(60).median().values; dl = lambda c, v: logit(c) - logit(v); idx = expit(logit(u) + (dl(a, u) + dl(al, ub) + np.nan_to_num(dl(lv, lu))) / 3); lp = btc["lp"]
    Q = {"Storm network": share(u / a), "Swing only": share(u / b), "Market alarm": share(ub / al), "Leverage alarm": share(lu / lv), "Storm index": share(u / idx), "Volatility": share(us / btc["sg"]), "200-day average": trend(lp), "Stop-loss": stop(lp, btc["sg"])}; T = np.arange(i0, i1); m = len(T); rb, rs, rt = np.log1p(R).T; out = {}; WL = {}
    def growth1(w, alt): c2 = e.COST[1] if alt is rs else e.COST[2]; ch = np.abs(np.diff(w, prepend=w[0])) * (e.COST[0] + c2); ch[0] = w[0] * e.COST[0] + (1 - w[0]) * c2; return np.log1p(w * np.expm1(rb) + (1 - w) * np.expm1(alt)) - ch
    def stats(g): c = np.r_[0, np.cumsum(g)]; d = c - np.maximum.accumulate(c); x = np.sort(np.expm1(c[21:] - c[:-21])); return np.array([np.expm1(d.min()), np.expm1(d).mean(), x[:int(.05 * len(x))].mean(), c[-1]])          # simple losses, as in claim11.py
    for name, alt in (("bills", rt), ("shares", rs)):
        for k, q in Q.items():
            w = q[T - 1]; s = stats(growth1(w, alt)); c = stats(growth1(np.full(m, w.mean()), alt)); S = np.array([stats(growth1(np.roll(w, o), alt)) for o in range(21, m - 20)]); out[f"{k} | {name}"] = o_ = dict(share=float(w.mean()), changes=int((np.abs(np.diff(w)) > 1e-9).sum()), end=float(1e5 * np.exp(s[3])), fall=float(s[0]), depth=float(s[1]), worst_months=float(s[2]), constant=dict(end=float(1e5 * np.exp(c[3])), fall=float(c[0]), depth=float(c[1]), worst_months=float(c[2])), p={x: pval(S[:, i], s[i]) for i, x in enumerate(("fall", "depth", "worst_months", "end"))}); WL[k, name] = np.exp(np.r_[0, np.cumsum(growth1(w, alt))]) * 1e5
            print(f"{k:16s}{name:7s} share {o_['share']:.2f} changes {o_['changes']:3d} end {o_['end']:9.0f} fall {o_['fall']:.0%} depth {o_['depth']:.0%} worst months {o_['worst_months']:.0%} | constant share: end {o_['constant']['end']:9.0f} fall {o_['constant']['fall']:.0%} worst {o_['constant']['worst_months']:.0%} | p fall {o_['p']['fall']:.3f} worst {o_['p']['worst_months']:.3f} end {o_['p']['end']:.3f}", flush=True)
    # detection on Bitcoin: own swings, and falls in percent as in round 9
    ends = lambda h: np.searchsorted(CAL.values, (CAL + pd.Timedelta(days=h)).values, side="right") - 1; ch = {"Storm network": a, "Swing only": b, "Market alarm": al, "Leverage alarm": lv, "Storm index": idx, "Today's swing": btc["sg"]}; det = {}
    for nm, h, x in (("1.5 swings in 30 days", 30, None), ("20% in 7 days", 7, .8), ("20% in 30 days", 30, .8), ("30% in 30 days", 30, .7)):
        en = ends(h); y = btc["y"] if x is None else np.array([float(lp[t + 1:en[t] + 1].min() - lp[t] <= np.log(x)) if en[t] > t else np.nan for t in range(n)]); y = np.where(CAL + pd.Timedelta(days=h) <= CAL[-1], y, np.nan); k = np.arange(i0 - 1, i1 - 1); k = k[np.isfinite(y[k])]; d_ = det[nm] = dict(days=int(y[k].sum()))
        for c, v in ch.items(): own = auc(v[k], y[k]); S = np.array([auc(np.roll(v[k], o), y[k]) for o in range(21, len(k) - 20, 3)]); d_[c] = dict(auc=own, p=pval(S, own))
        print(nm, d_["days"], {c: (round(d_[c]["auc"], 2), round(d_[c]["p"], 3)) for c in ch})
    ev = {}
    for nm, day in (("March 2020", "2020-03-11"), ("May 2021", "2021-05-11"), ("June 2022", "2022-06-09"), ("October 2025", "2025-10-06"), ("today", "2026-12-23")): t = CAL.get_loc(pd.Timestamp(day)); ev[nm] = {c: round(float(v[t] / z[t]), 2) for c, v, z in (("Storm network", a, u), ("Market alarm", al, ub), ("Leverage alarm", lv, lu), ("Storm index", idx, u))}; print(nm, day, ev[nm])
    cl = json.load(open(H11 / "claim11.json")); json.dump(dict(strategies=out, detection=det, events=ev, weights={str(y): w for y, w in W.items()}, joint=cl["Either alarm"]), open(H11 / "bitcoin11.json", "w"), indent=1); pd.to_pickle(dict(Q=Q, W=WL, chance=ch, usual=u), H11 / "bitcoin11.pkl")
