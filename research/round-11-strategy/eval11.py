"""Round 11, part C: the two primary tests on all coins, and the same on 98 markets."""
from storm11 import *
CC, CM, CB = .002, .0005, .0002; BILL = np.log(p.TBILL.values)
def panel(items, start, per):
    """matrices days x markets from tables with an index `ix` on the US calendar"""
    T = np.arange(start, n); M = len(items); lp = np.full((n, M), np.nan)
    for j, t in enumerate(items): lp[t["ix"], j] = t["lp"]
    return T, lp
def growth(W, R_, bill, act, cost):
    """daily log growth; W[t] is held from t to t+1 and was decided the day before; costs when the target share changes"""
    ch = np.abs(np.diff(W, axis=0, prepend=W[:1])); ch[1:] *= act[:-1]; return np.where(act, np.log1p(W * np.expm1(R_) + (1 - W) * np.expm1(bill)[:, None]) - ch * (cost + CB), 0.)
def score(G, act):
    """largest fall (log), mean depth over the days of the market, total growth"""
    c = np.vstack([np.zeros((1, G.shape[1])), np.cumsum(G, 0)]); d = c - np.maximum.accumulate(c, 0); return d.min(0), (d[1:] * act).sum(0) / act.sum(0), c[-1]
def test(W, R_, bill, act, cost, name, step=7, lo=28):
    """own positions, constant share, and the same positions moved in a circle within each market's own days"""
    M = W.shape[1]; W = np.where(act, W, 1.); f, dp, g = score(growth(W, R_, bill, act, cost), act); mean = np.where(act, W, 0).sum(0) / act.sum(0); Wc = np.where(act, mean[None], 1.); fc, dc, gc = score(growth(Wc, R_, bill, act, 0.), act); f1, d1, g1 = score(growth(np.ones_like(W), R_, bill, act, 0.), act); first = act.argmax(0); L_ = act.sum(0); t = np.arange(len(W))[:, None]; pos = np.clip(t - first, 0, L_ - 1); offs = np.arange(0, L_.max() - 2 * lo, step); S = np.empty((len(offs), 3))
    for i, o in enumerate(offs): Z = np.where(act, W[first + (pos - lo - o % np.maximum(1, L_ - 2 * lo)) % L_, np.arange(M)[None]], 1.); a = score(growth(Z, R_, bill, act, cost), act); S[i] = a[0].mean(), a[1].mean(), a[2].mean()
    own = np.array([f.mean(), dp.mean(), g.mean()]); pv = [pval(S[:, k], own[k]) for k in range(3)]; yrs = L_ / 252
    o = dict(markets=M, share=float(mean.mean()), fall=float(np.expm1(f.mean())), fall_held=float(np.expm1(f1.mean())), fall_constant=float(np.expm1(fc.mean())), fall_other_times=float(np.expm1(S[:, 0].mean())), p_fall=pv[0], depth=float(np.expm1(dp.mean())), depth_held=float(np.expm1(d1.mean())), depth_constant=float(np.expm1(dc.mean())), p_depth=pv[1], growth=float(g.mean()), growth_held=float(g1.mean()), growth_constant=float(gc.mean()), growth_other_times=float(S[:, 2].mean()), p_growth=pv[2], smaller_fall_than_constant=float((f > fc + 1e-9).mean()), more_than_constant=float((g > gc).mean()), more_than_held=float((g > g1).mean()))
    print(f"{name:26s} share {o['share']:.2f} | largest fall {o['fall']:.1%} (held {o['fall_held']:.1%}, constant {o['fall_constant']:.1%}, other times {o['fall_other_times']:.1%}) p {o['p_fall']:.4f} | depth {o['depth']:.1%} (constant {o['depth_constant']:.1%}) p {o['p_depth']:.4f} | log growth {o['growth']:+.2f} (held {o['growth_held']:+.2f}, constant {o['growth_constant']:+.2f}, other {o['growth_other_times']:+.2f}) p {o['p_growth']:.4f} | smaller fall than constant {o['smaller_fall_than_constant']:.0%}, more {o['more_than_constant']:.0%}", flush=True); return o
def wait(q, fresh):
    """no change of the position while trading is suspended"""
    q = q.copy()
    for t in np.flatnonzero(~fresh): q[t] = q[t - 1] if t else q[t]
    return q
def auc(a, y, w=None):
    """area under the ROC curve with ties"""
    u, i = np.unique(a, return_inverse=True); pos = np.bincount(i, y); neg = np.bincount(i, 1 - y); c = np.cumsum(neg) - neg / 2; return float((pos * c).sum() / (pos.sum() * neg.sum()))
def detect(A, y, block, names, reps=2000):
    """AUC per model; resampling whole quarters. A: cases x models"""
    B = 2000; q = np.column_stack([pd.qcut(pd.Series(a), B, labels=False, duplicates="drop").values for a in A.T]); bl, bi = np.unique(block, return_inverse=True); K_, m = len(bl), A.shape[1]; P_, N_ = np.zeros((m, K_, B)), np.zeros((m, K_, B))
    for j in range(m): np.add.at(P_[j], (bi, q[:, j]), y); np.add.at(N_[j], (bi, q[:, j]), 1 - y)
    def au(w): a, b = np.einsum("k,mkb->mb", w, P_), np.einsum("k,mkb->mb", w, N_); return (a * (np.cumsum(b, 1) - b / 2)).sum(1) / (a.sum(1) * b.sum(1))
    rng = np.random.default_rng(11); S = np.array([au(np.bincount(rng.integers(0, K_, K_), minlength=K_).astype(float)) for _ in range(reps)]); own = au(np.ones(K_)); o = {k: dict(auc=float(own[j]), low=float(np.quantile(S[:, j], .025)), high=float(np.quantile(S[:, j], .975)), p_chance=float((1 + (S[:, j] <= .5).sum()) / (reps + 1))) for j, k in enumerate(names)}
    for j, k in enumerate(names[1:], 1): d = S[:, j] - S[:, 0]; o[k]["gain_over_swing"] = float(own[j] - own[0]); o[k]["p_gain"] = float((1 + (d <= 0).sum()) / (reps + 1)); o[k]["gain_low"], o[k]["gain_high"] = (float(x) for x in np.quantile(d, (.025, .975)))
    return o
if __name__ == "__main__":
    SR, no, cuts = coins(); print("coins", len(SR), "excluded", len(no), sorted(no)); print("cut series", cuts); SR = {k: v for k, v in SR.items() if len(v) >= 380}; CT = {k: coin_table(v) for k, v in SR.items()}; MT = {k: market_table(v) for k, v in {**series()}.items()}; print("with a year and more", len(CT), "98 markets", len(MT), "great falls: coins", round(float(np.nanmean(np.concatenate([t["y"] for t in CT.values()]))), 3), "markets", round(float(np.nanmean(np.concatenate([t["y"] for t in MT.values()]))), 3))
    MD = fit_all([*MT.values(), *CT.values()]); print("cases per year", {y: (v["cases"], round(v["usual"], 3)) for y, v in MD.items()}); btc = coin_table(pd.Series(np.log(p.BTC.values), CAL))
    # market alarm: share of coins with a great fall, from the six stress inputs
    Y = np.full((n, len(CT) + 1), np.nan)
    for j, t in enumerate([*CT.values(), btc]): Y[t["ix"], j] = np.where((np.arange(len(t["y"])) >= 252) | (j == len(CT)), t["y"], np.nan)          # a coin counts from one year of prices on
    target = np.nanmean(Y, 1); XR = E[[c for c in E if c.startswith("RISK.")]].values; kn = (CAL + pd.Timedelta(days=30)).values; al, ub, wts = np.full(n, np.nan), np.full(n, np.nan), {}
    for y in range(2014, 2027):
        k = np.flatnonzero((kn < np.datetime64(f"{y}-01-01")) & np.isfinite(target)); z = np.flatnonzero(CAL.year == y); A, Z_, u = m6.scale(XR, k, z); w = logistic(A, target[k]); al[z] = expit(np.c_[Z_, np.ones(len(z))] @ w); ub[z] = target[k].mean(); wts[y] = w.round(3).tolist()
    print("market alarm, weights", wts[2020], wts[2026], "usual", ub[-1].round(3), "now", al[-1].round(3))
    # chances and positions per coin
    keep = [k for k, t in CT.items() if ((t["ix"] >= B0) & np.isfinite(t["X"]).all(1)).sum() >= 126]; M = len(keep); print("coins in the test", M); T = np.arange(B0, n - 1); act = np.zeros((len(T), M), bool); LP = np.full((n, M), np.nan); Q = {k: np.ones((n, M)) for k in ("Storm network", "Swing only", "Market alarm", "Storm index", "Volatility", "200-day average", "Stop-loss")}; det = []
    for j, k in enumerate(keep):
        t = CT[k]; ix = t["ix"]; a, b, u = chances(t, CAL[ix], MD); s0 = t["sg"]; idx = expit(logit(u) + (logit(a) - logit(u) + logit(al[ix]) - logit(ub[ix])) / 2); LP[ix, j] = t["lp"]; good = np.isfinite(a); i0_ = int(good.argmax()); usual_s = pd.Series(s0).expanding(60).median().values; v = {"Storm network": share(u / a), "Swing only": share(u / b), "Market alarm": share(ub[ix] / al[ix]), "Storm index": share(u / idx), "Volatility": share(usual_s / s0), "200-day average": trend(t["lp"]), "Stop-loss": stop(t["lp"], s0)}
        for x in v: Q[x][ix, j] = wait(v[x], t["fresh"])
        on = ix[i0_:]; act[(T >= on[0]) & (T < on[-1]), j] = True; g = np.flatnonzero(good & np.isfinite(t["y"]) & (ix >= B0)); det.append(np.c_[ix[g], np.full(len(g), j), b[g], a[g], al[ix[g]], idx[g], t["y"][g]])
    R_ = np.where(act, np.nan_to_num(LP[T + 1] - LP[T]), 0.); bill = BILL[T + 1] - BILL[T]; DT = np.concatenate(det); quarter = CAL[DT[:, 0].astype(int)].to_period("Q").astype(str).values; names = ["Swing only", "Storm network", "Market alarm", "Storm index"]; out = dict(coins=M, cases=len(DT), great_falls=float(DT[:, 6].mean()), detection=detect(DT[:, 2:6], DT[:, 6], quarter, names)); print("cases", len(DT), "great falls", DT[:, 6].mean().round(3)); [print(k, {a: round(b, 4) for a, b in v.items()}) for k, v in out["detection"].items()]
    # when or which: AUC of the daily mean chance against the daily share of falls, and within days
    df = pd.DataFrame(DT, columns=["t", "j", *names, "y"]); out["within_days"] = {k: float(np.average([auc(g[k].values, g.y.values) for _, g in df.groupby("t") if 0 < g.y.mean() < 1 and len(g) >= 20])) for k in ("Swing only", "Storm network")}; day = df.groupby("t").mean(); out["across_days_correlation"] = {k: float(day[k].corr(day.y)) for k in names}; print("within days", out["within_days"], "across days", out["across_days_correlation"])
    cal = df.assign(b=pd.qcut(df["Storm network"], 10, labels=False)).groupby("b")[["Storm network", "y"]].mean(); out["calibration"] = cal.values.tolist(); print(cal.round(3).to_string())
    out["protection"] = {k: test(Q[k][T - 1], R_, bill, act, CC, k) for k in Q}; out["protection_costs_0.5"] = {k: test(Q[k][T - 1], R_, bill, act, .005, k + " 0.5%") for k in ("Storm network", "Storm index")}
    pr = out["protection"]["Storm network"]; p1, p2 = out["detection"]["Storm network"]["p_gain"], pr["p_fall"]; h = holm([p1, p2]); out["primary"] = dict(detection_p=p1, protection_p=p2, holm=[float(x) for x in h], growth_not_lower=bool(pr["growth"] >= pr["growth_constant"])); print("PRIMARY", out["primary"])
    # 98 markets, 2014 to 2026
    g0_ = r.ix(p, "2014-01-02"); T2 = np.arange(g0_, n - 1); mk = list(MT); RAW = raw_series(); act2 = np.zeros((len(T2), len(mk)), bool); LP2 = np.full((n, len(mk)), np.nan); Q2 = {k: np.ones((n, len(mk))) for k in ("Storm network", "Swing only", "Volatility", "200-day average", "Stop-loss")}; d2 = []
    for j, k in enumerate(mk):
        t = MT[k]; a, b, u = chances(t, t["day"], MD); s0 = t["sg"]; us = pd.Series(s0).expanding(60).median().values; v = {"Storm network": share(u / a), "Swing only": share(u / b), "Volatility": share(us / s0), "200-day average": trend(t["lp"]), "Stop-loss": stop(t["lp"], s0)}; on = lambda x: pd.Series(x, pd.DatetimeIndex(t["day"])).reindex(CAL, method="ffill", limit=15).values; LP2[:, j] = RAW[k].reindex(CAL, method="ffill", limit=15).values; fresh = CAL.isin(pd.DatetimeIndex(t["day"]))
        for x in v: Q2[x][:, j] = wait(np.nan_to_num(on(v[x]), nan=1.), fresh)
        act2[:, j] = np.isfinite(LP2[T2, j]) & np.isfinite(LP2[T2 + 1, j]) & (np.arange(len(T2)) >= 0) & np.isfinite(on(a)[T2]); g = np.flatnonzero(np.isfinite(a) & np.isfinite(t["y"]) & (t["day"] >= np.datetime64("2014-01-01"))); d2.append(np.c_[b[g], a[g], t["y"][g]]); d2[-1] = (pd.DatetimeIndex(t["day"][g]).to_period("Q").astype(str).values, d2[-1])
    f2 = act2.argmax(0); act2 = np.array([[True] * len(mk)] * len(T2)) & (np.arange(len(T2))[:, None] >= f2); R2 = np.nan_to_num(LP2[T2 + 1] - LP2[T2]); D2 = np.concatenate([x[1] for x in d2]); q2 = np.concatenate([x[0] for x in d2]); out["markets"] = dict(markets=len(mk), detection=detect(D2[:, :2], D2[:, 2], q2, ["Swing only", "Storm network"]), protection={k: test(Q2[k][T2 - 1], R2, BILL[T2 + 1] - BILL[T2], act2, CM, k + " (98)") for k in Q2}); print(out["markets"]["detection"])
    json.dump(out, open(H11 / "eval11.json", "w"), indent=1); pd.to_pickle(dict(models=MD, alarm=al, alarm_usual=ub, keep=keep, Q=Q, act=act, T=T, LP=LP, cases=DT, btc=btc, no=no, cuts=cuts, weights=wts), H11 / "eval11.pkl")
