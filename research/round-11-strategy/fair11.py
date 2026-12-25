"""Round 11, amendment 2: the basket and the best coin of round 10 with all coins, also the failed ones; what happened to the coins; why the storm network failed."""
from eval11 import *
sys.path[:0] = [str(H11.parent / "round10/code")]
import joint10 as j10
def nets(s):
    """bubble networks of run s, forecasts for all coins (round 9, unchanged)"""
    V, known, _ = q7.target(p, drift); return m9.bubble(s, True, m9.features(np.log(p.BTC)), V, known, p.index, OTH)[2]
def run(q, LPX, ok, best=None, lag=1):
    """q: calls (0 Bitcoin, 1 shares, 2 bills) from i0 on. In Bitcoin: half Bitcoin, half all coins `ok` in equal parts, reset monthly; or with `best` the one coin (column 0: Bitcoin) with the highest surprise. Only prices of today count: while a coin has no price, it can be neither bought nor sold; once its history has ended, it is written into bills at its last price"""
    m, K_ = len(q), LPX.shape[1]; cost = np.r_[np.full(K_, e.COST[0]), e.COST[1:]]; v = None; out = [1e5]; cur = 0; mon = CAL.month.values; held = []
    for k in range(m):
        t = i0 + k; w = np.zeros(K_ + 2); live = FRESH[t]; end = t > LAST          # end: the history of the coin is over
        if v is not None and (v[:K_][end] > 0).any(): x = v[:K_][end].sum(); v[:K_][end] = 0; v[-1] += x * (1 - e.COST[0]) * (1 - e.COST[2])
        lock = np.zeros(K_ + 2) if v is None else np.r_[np.where(live, 0, v[:K_]), 0, 0]          # suspended: cannot be sold
        if q[k]: w[K_ - 1 + q[k]] = 1
        elif best is None: on = ok[t] & live; on[0] = False; w[0] = .5 if on.any() else 1.; w[:K_][on] = .5 / max(1, on.sum())
        else:
            s = np.where(ok[t] & live, best[t - lag], np.nan); s = np.where(np.isfinite(s), s, -9); j = int(s.argmax())
            if k == 0 or q[k - 1] or s[cur] == -9: cur = j
            elif j != cur and s[j] - s[cur] >= .5 * abs(s[cur]): cur = j
            w[cur] = 1; held.append(cur)
        reset = v is None or q[k] != q[k - 1] or (not q[k] and ((best is None and mon[t] != mon[t - 1]) or (best is not None and v[cur] == 0)))
        if reset: tot = 1e5 if v is None else (v - lock).sum(); old = np.zeros(K_ + 2) if v is None else v - lock; z = w * tot; v = lock + w * (tot - (np.abs(z - old) * cost).sum())
        g = np.r_[np.exp(np.nan_to_num(LPX[t + 1] - LPX[t])), 1 + R[k, 1], 1 + R[k, 2]]; v = v * g; out.append(v.sum())
    return np.array(out), held
def job(a): kind, o, q = a; return run(np.roll(q, o), LPX, OKX)[0][-1] if kind == "calls" else None
C5 = ("eth", "ltc", "xrp", "bch", "xlm"); D = pd.read_pickle(H11 / "eval11.pkl"); SR, *_ = coins(); SR = {k: v for k, v in SR.items() if len(v) >= 380}; NM = ["btc", *C5, *SR]; LPX = np.full((n, len(NM)), np.nan); LPX[:, 0] = np.log(p.BTC.values)
for j, c in enumerate(C5, 1): LPX[:, j] = np.log(j10.price(c).values)
for j, (k, l) in enumerate(SR.items(), 6): c = l.reindex(CAL[(CAL >= l.index[0]) & (CAL <= l.index[-1])], method="ffill"); LPX[np.searchsorted(CAL.values, c.index.values), j] = c.values
FRESH = np.isfinite(LPX)
for j, (k, l) in enumerate(SR.items(), 6): FRESH[:, j] = CAL.isin(l.index)
LAST = np.array([int(np.flatnonzero(x)[-1]) for x in FRESH.T]); LAST[LAST >= n - 1] = n; FIRST = np.array([int(np.flatnonzero(np.isfinite(x))[0]) for x in LPX.T]); OKX = np.isfinite(LPX) & (np.arange(n)[:, None] - FIRST[None] >= 252); OTH = {k: m9.features(pd.Series(LPX[:, j], CAL)) for j, k in enumerate(NM) if j}
if __name__ == "__main__":
    q = pd.read_pickle(H11.parent / "round10/joint10.pkl")["P"]["Either alarm"]; out = {}; print("coins one could buy on 2020-01-02:", int(OKX[i0].sum()) - 1, "at the end:", int(OKX[n - 1].sum()) - 1, "ever since 2020:", int(OKX[i0:].any(0).sum()) - 1)
    fl = lambda w: float((w / np.maximum.accumulate(w) - 1).min()); w0 = e.wealth(q, R); five = OKX.copy(); five[:, 6:] = False; alive = OKX & (LAST >= n)[None]
    with ProcessPoolExecutor(9) as ex: CN = list(ex.map(nets, range(9)))
    B = j10.e9.build(str(H11.parent / "round9/models9.pkl")); rh = B["base"]["Learned rhythm (as probabilities)"]; M9 = pd.read_pickle(H11.parent / "round9/models9.pkl")["nets"]; bt = np.mean([M9[s, True][0] for s in range(9)], 0); sur = np.column_stack([((rh + x) / 2 * B["values"]).sum(1) for x in [bt] + [np.mean([c[k] for c in CN], 0) for k in NM[1:]]])
    al = lambda x: j10.joint(j10.e9.fore(B, B["P"]["all"]["Rhythm + bubble network"]), x)
    for name, ok, best in (("Basket, five survivors", five, None), ("Basket, all coins", OKX, None), ("Basket, all still traded", alive, None), ("Best coin, five survivors", five, sur), ("Best coin, all coins", OKX, sur), ("Best coin, all still traded", alive, sur)):
        r_ = [run(al(1 + x), LPX, ok, best, 1 + x) for x in range(6)]; w = r_[0][0]; h = run(np.zeros(len(q), int), LPX, ok)[0]; out[name] = dict(later=[float(x[0][-1]) for x in r_], fall=fl(w), held=float(h[-1]) if best is None else None, held_fall=fl(h) if best is None else None); top = pd.Series(r_[0][1]).value_counts().head(5) if best is not None else None; print(name, [round(x / 1e6, 2) for x in out[name]["later"]], "fall", round(out[name]["fall"], 2), "held", None if best is not None else (round(h[-1]), round(fl(h), 2)), "" if top is None else {NM[i]: int(x) for i, x in top.items()}, flush=True)
    with ProcessPoolExecutor(12) as ex: S = np.array(list(ex.map(job, [("calls", o, q) for o in range(21, len(q) - 20, 14)], chunksize=4)))
    out["Basket, all coins"]["p_calls"] = pval(S, out["Basket, all coins"]["later"][0]); out["joint model on Bitcoin"] = float(w0[-1]); print("basket of all coins, calls at other times p", out["Basket, all coins"]["p_calls"])
    # b. what happened to the coins, from the first test day (one year of prices, from 2019 on) to the end or the delisting
    E_ = {}; bl = LPX[:, 0]
    rows_ = []
    for j, k in enumerate(NM[6:], 6):
        t = np.flatnonzero(OKX[:, j] & (np.arange(n) >= B0))
        if len(t) >= 126: a, b = t[0], t[-1]; x = LPX[a:b + 1, j]; rows_.append((k, str(CAL[a].date()), str(CAL[b].date()), float(np.exp(x[-1] - x[0])), float(np.exp(bl[b] - bl[a])), float(np.expm1((x - np.maximum.accumulate(x)).min())), b < n - 1))
    F = pd.DataFrame(rows_, columns=["coin", "from", "to", "times", "bitcoin", "fall", "delisted"]); out["coins"] = dict(number=len(F), delisted=int(F.delisted.sum()), median_times=float(F.times.median()), median_times_delisted=float(F.times[F.delisted].median()), gained=float((F.times > 1).mean()), beat_bitcoin=float((F.times > F.bitcoin).mean()), lost_90=float((F.times < .1).mean()), lost_99=float((F.times < .01).mean()), median_fall=float(F.fall.median()), smallest_fall=float(F.fall.max()), best=F.nlargest(5, "times")[["coin", "from", "times", "bitcoin"]].values.tolist(), quantiles=[float(x) for x in F.times.quantile([.05, .1, .25, .5, .75, .9, .95])]); print(out["coins"]); F.to_csv(H11 / "coins11.csv", index=False, float_format="%.5g")
    # c. falls in percent instead of own swings; common movement
    DT = D["cases"]; keep = D["keep"]; LPk = D["LP"]; t, j = DT[:, 0].astype(int), DT[:, 1].astype(int); ends = np.searchsorted(CAL.values, (CAL + pd.Timedelta(days=30)).values, side="right") - 1; low = np.full(n * 0 + len(DT), np.nan); mn = np.full((n, len(keep)), np.nan)
    for x in range(n): mn[x] = np.nanmin(np.vstack([np.full(len(keep), np.inf), LPk[x + 1:ends[x] + 1]]), 0) - LPk[x]
    yp = (mn[t, j] <= np.log(.8)).astype(float); CT = {k: coin_table(SR[k]) for k in keep}; SGk = np.full((n, len(keep)), np.nan)
    for a, k in enumerate(keep): SGk[CT[k]["ix"], a] = CT[k]["sg"]
    sw = SGk[t, j]; Qr = CAL[t].to_period("Q").astype(str).values; pc = detect(np.c_[sw, DT[:, 3]], yp, Qr, ["today's swing", "storm network"], 1000); out["percent"] = dict(share=float(yp.mean()), **pc); print("falls of 20% within 30 days", yp.mean().round(3), pc)
    el = np.column_stack([OKX[:, NM.index(k)] for k in keep]); x = pd.DataFrame(np.where(el, LPk, np.nan), CAL).diff(21).iloc[B0::21]; c = x.corr(min_periods=12).values; rho = float(np.nanmean(c[np.triu_indices(len(c), 1)])); K_ = len(keep); out["common"] = dict(mean_correlation_of_months=rho, months=len(x), independent_markets=float(K_ / (1 + (K_ - 1) * rho))); print(out["common"]); json.dump(out, open(H11 / "fair11.json", "w"), indent=1)
