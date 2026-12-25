"""Round 12, transfers of the CANDIDATE (PLASTIC) without any new training: MSCI World since 1972, and the coins of round 11.
The life of the network is run again from the same seeds; the forecasts for the shares must be the same as in the test. usage: later12.py"""
import sys; sys.argv = [sys.argv[0], "test"]
from test12 import *
import nets12 as nn, urllib.request, build12
sys.path.append(str(HERE.parent / "round11/code"))
SC = np.log(.9) / np.log(.7)          # coins: a fall of 30% counts like a fall of 10%: all returns times this number
def msci():
    f = HERE / "data/msci_world.json"
    if not f.exists(): f.write_bytes(urllib.request.urlopen(urllib.request.Request("https://query1.finance.yahoo.com/v8/finance/chart/%5E990100-USD-STRD?period1=0&period2=1798156800&interval=1d", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
    q = json.load(open(f))["chart"]["result"][0]; s = pd.Series(q["indicators"]["quote"][0]["close"], pd.to_datetime(q["timestamp"], unit="s").normalize(), dtype=float).dropna(); return np.log(s[~s.index.duplicated(keep="last")])
def coins():
    """returns of all coins of round 11 on the calendar of the US exchange, times SC; the market: Bitcoin"""
    from storm11 import coins as c11
    q, _, _ = c11(); b = json.load(open(HERE.parent / "round11/data/coins.json")); L = {"BTC": pd.Series(np.log(np.array(b["BTCUSDT"]["close"], float)), pd.to_datetime(b["BTCUSDT"]["days"]))}
    for k in ("ETH", "LTC", "XRP", "BCH", "XLM"):
        if k + "USDT" in b: x = b[k + "USDT"]; L[k] = pd.Series(np.log(np.array(x["close"], float)), pd.to_datetime(x["days"]))
    L |= {k: v for k, v in q.items() if len(v) >= 380 and k not in L}; cal = pd.bdate_range("2017-08-17", "2026-12-23"); cal = cal[~cal.isin(pd.to_datetime([]))]; P = pd.DataFrame({k: v[~v.index.duplicated(keep="last")].reindex(cal[(cal >= v.index[0]) & (cal <= v.index[-1])], method="ffill") for k, v in L.items()}, index=cal); return P * SC
def life_again(r_, extra, stops):
    """as run12.life, with further series that are only forecast, and copies of the network at the days `stops`"""
    keep = {}; clock = [int(np.flatnonzero(YR >= 1935)[0])]; old = nn.run
    def spy(P, x, masks=None):
        if not torch.is_grad_enabled():
            if clock[0] in stops: keep[clock[0]] = [(W.detach().numpy().copy(), b.detach().numpy().copy()) for W, b in P]
            clock[0] += 1
        return old(P, x, masks)
    nn.run = spy; mu, sd = scale(1960); XX = np.concatenate([X, extra], 0); XX = np.clip((XX - mu) / sd, -5, 5); YY = np.concatenate([Y, np.full((len(extra), Y.shape[1]), np.nan, "float32")], 0); full = np.isfinite(XX).all(-1); tr = np.arange(len(XX)) < 50
    out = nn.plastic(np.where(full[..., None], XX, np.nan), YY, 13, int(np.flatnonzero(YR >= 1935)[0]), SEED + 77 * r_, tr); nn.run = old; k = np.flatnonzero(YR >= 1935); z = np.full_like(out, np.nan); C = {}
    for a, b in ((1960, 1990), (1990, 2030)):
        i0, i1 = np.flatnonzero(YR >= a)[0], np.flatnonzero(YR < b)[-1] + 1
        for t in range(i0, i1, 26):
            q = k[k < t - 13]; g = np.isfinite(out[:50, q]) & np.isfinite(Y[:50, q]); c = logistic(out[:50, q][g][:, None], Y[:50, q][g], 0.); e = min(t + 26, i1); z[:, t:e] = c[0] * out[:, t:e] + c[1]
            for s in range(t, e): C[s] = c
    return r_, np.where(full, z, np.nan), keep, C, mu, sd
def frozen(P, c, x):
    """log odds of the network as it was on one day"""
    h = np.broadcast_to(x, (M, *x.shape))
    for i, (W, b) in enumerate(P): h = h @ W + b; h = np.tanh(h) if i < 2 else h
    return c[0] * logit(expit(h[..., 0]).mean(0)) + c[1]
def swing_model(cut): s, w = cases(cut); mu, sd = scale(cut); A = np.clip((X[s, w] - mu) / sd, -5, 5); return logistic(A[:, SWX], Y[s, w]), mu, sd
if __name__ == "__main__":
    mw = msci(); print("MSCI World", mw.index[0].date(), mw.index[-1].date(), len(mw), flush=True); r = mw.diff().dropna(); W_ = np.nanmax(X[0][:, 13:][None], 0); O, yo = own(r), outcome(r); at = r.index.get_indexer(DAYS[WK], method="ffill"); near = (DAYS[WK] - r.index[np.maximum(at, 0)]).days <= 7; E_ = np.full((1, len(WK), 27), np.nan, "float32"); g = (at >= 0) & near; E_[0, g, :13] = O[at[g]]; E_[0, :, 13:] = X[0, :, 13:]; ym = np.full(len(WK), np.nan); ym[g] = yo[at[g]]
    stops = {int(np.flatnonzero(YR >= y)[0]): y for y in (2015, 2020, 2025)}
    with ProcessPoolExecutor(3) as ex: LF = list(ex.map(life_again, range(RUNS), [E_] * RUNS, [set(stops)] * RUNS))
    F = pd.read_pickle(HERE / "forecasts12-test.pkl")["F"]; dev = max(float(np.nanmax(np.abs(z[:55][:, YR >= 1990] - F["PLASTIC", r_][:, YR >= 1990]))) for r_, z, *_ in LF); print("largest deviation from the forecasts of the test", dev); assert dev < 1e-3; z = np.nanmean([q[1][55] for q in LF], 0); out = dict(deviation=dev)
    SWM = {c: swing_model(c) for c in range(1970, 2030, 5)}; sw = np.full(len(WK), np.nan); us = np.full(len(WK), np.nan)
    for c, (b, mu, sd) in SWM.items(): k = (YR >= c) & (YR < c + 5); x = np.clip((E_[0, k] - mu) / sd, -5, 5)[:, SWX]; sw[k] = x @ b[:-1] + b[-1]; us[k] = Y[cases(c)].mean()
    for nm, a, b_ in (("MSCI World 1974 to 1989", 1974, 1990), ("MSCI World 1990 to 2026", 1990, 2030), ("MSCI World 1974 to 2026", 1974, 2030)):
        k = np.isfinite(z) & np.isfinite(sw) & np.isfinite(ym) & (YR >= a) & (YR < b_); d = detect(np.c_[sw[k], z[k]], ym[k], YR[k], ["SWING", "PLASTIC"]); out[nm] = dict(weeks=int(k.sum()), collapses=float(ym[k].mean()), detection=d); print(nm, k.sum(), ym[k].mean().round(3), {a_: {x_: round(v_, 3) for x_, v_ in v.items()} for a_, v in d.items()}, flush=True)
    lp = mw.reindex(mw.index.union(DAYS)).ffill().reindex(DAYS).values; bill = np.nan_to_num(Z["rf"]); i0 = int(WK[(YR >= 1974) & np.isfinite(z)][0]); n = len(DAYS); T = np.arange(i0 + 1, n - 1); R_ = (lp[T + 1] - lp[T])[:, None]; act = np.ones((len(T), 1), bool)
    with ProcessPoolExecutor(12) as ex:
        for nm, v in (("PLASTIC", z), ("SWING", sw)):
            q = np.full(n, np.nan); i = np.flatnonzero((WK >= i0) & np.isfinite(v)); q[WK[i]] = share((us / expit(v))[i]); q = pd.Series(q).ffill().values; o = out.setdefault("MSCI World, money", {})[nm] = protect(ex, q[T - 1][:, None], R_, bill[T + 1], act, nm); o |= {a: float(1e5 * np.exp(o[b])) for a, b in (("end", "growth"), ("end_held", "growth_held"), ("end_constant", "growth_constant"))}; o["from"] = str(DAYS[T[0]].date())
    # coins
    P = coins(); cal = P.index; RC = P.diff(); names = ["Banks", "Steel", "Autos", "Mach", "BldMt", "Food", "Util", "Drugs", "Hshld"]; J = RC.drop(columns="BTC"); J.columns = names + [f"X{i}" for i in range(J.shape[1] - 9)]; s0 = int(np.flatnonzero(J.notna().sum(axis=1).values >= 20)[0]); WC = np.full((len(cal), 14), np.nan); WC[s0:] = wide(J.iloc[s0:], RC["BTC"].fillna(0).iloc[s0:]); neutral = scale(2015)[0]; WC[:, 11], WC[:, 12] = neutral[24], neutral[25]; wk = np.arange(252, len(cal), STEP); print("coins", P.shape, "weeks", len(wk), flush=True); rows = []
    for j, c in enumerate(P):
        r = RC[c].dropna(); ix = cal.get_indexer(r.index); o_, y_ = own(r), outcome(r); s_ = r.cumsum().values
        if ix[-1] < len(cal) - 1:          # a coin that ended: its open windows end with the prices that existed
            for t in range(max(0, len(r) - H), len(r) - 1): y_[t] = float(s_[t + 1:].min() - s_[t] <= np.log(1 - DEPTH))
        k = np.flatnonzero(np.isin(ix, wk)); x = np.c_[o_[k], WC[ix[k]]]; g = np.isfinite(x).all(1) & np.isfinite(y_[k]) & (cal[ix[k]].year >= 2018); rows += [(j, ix[a], *b, e) for a, b, e in zip(k[g], x[g], y_[k][g])]
    Q = np.array(rows, float); xx, yy, day = Q[:, 2:29], Q[:, 29], cal[Q[:, 1].astype(int)]; f, s1, u1 = np.empty(len(Q)), np.empty(len(Q)), np.empty(len(Q))
    for t, y0 in stops.items():
        k = (day.year >= y0) & (day.year < y0 + 5); f[k] = np.mean([frozen(q[2][t], q[3][t], np.clip((xx[k] - q[4]) / q[5], -5, 5)) for q in LF], 0); b, mu, sd = SWM[y0]; s1[k] = np.clip((xx[k] - mu) / sd, -5, 5)[:, SWX] @ b[:-1] + b[-1]; u1[k] = Y[cases(y0)].mean()
    qu = day.to_period("Q").astype(str).values; d = detect(np.c_[s1, f], yy, qu, ["SWING", "PLASTIC"]); btc = Q[:, 0] == 0; out["coins"] = dict(coins=int(len(np.unique(Q[:, 0]))), cases=len(Q), collapses=float(yy.mean()), detection=d, bitcoin=dict(weeks=int(btc.sum()), collapses=float(yy[btc].mean()), auc={"SWING": auc(s1[btc], yy[btc]), "PLASTIC": auc(f[btc], yy[btc])})); D_ = pd.DataFrame(dict(d=Q[:, 1], f=f, s=s1, y=yy)).groupby("d"); m = D_.mean(); out["coins"]["across_weeks_correlation"] = {"SWING": float(m.s.corr(m.y)), "PLASTIC": float(m.f.corr(m.y))}; out["coins"]["within_weeks"] = {a: float(np.mean([auc(g_[b].values, g_.y.values) for _, g_ in D_ if .05 < g_.y.mean() < .95 and len(g_) > 20])) for a, b in (("SWING", "s"), ("PLASTIC", "f"))}
    print("COINS", {k: v for k, v in out["coins"].items() if k != "detection"}, {a_: {x_: round(v_, 3) for x_, v_ in v.items()} for a_, v in d.items()}); json.dump(out, open(HERE / "later12.json", "w"), indent=1); pd.to_pickle(dict(z=z, sw=sw, us=us, ym=ym, weeks=WK, coins=pd.DataFrame(dict(coin=[list(P)[int(a)] for a in Q[:, 0]], day=day, plastic=f, swing=s1, y=yy)), states={q[0]: (q[2], {t: q[3][t] for t in stops}) for q in LF}), HERE / "later12.pkl")
