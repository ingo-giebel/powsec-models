"""Round 10, parts A, B and C7: leave when either warns; the other coins in the decision; Bitcoin 2016 to 2019. Read ../PLAN.md first."""
import sys; from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(HERE.parent / "round9/code")]
import value9 as v9
from value9 import *
import models9 as m9, eval9 as e9
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parents[1]; R9 = HERE.parent / "round9"; CO = ("eth", "ltc", "xrp", "bch", "xlm"); L, S, J = "Rhythm + bubble network", "Market stress and credit", "Either alarm"
def price(c):
    q = np.load(PSM / f"round4/shared-data/{c}-1h.npz"); s = pd.Series(q["close"], q["ts"]); s = s[~s.index.duplicated()].sort_index(); s = s[s > 0]; need = np.array([int(t.timestamp()) - 3600 for t in (p.index + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC")]); i = np.searchsorted(s.index.values, need, side="right") - 1; return pd.Series(np.where(i >= 0, s.values[np.maximum(i, 0)], np.nan), p.index)
def coin_nets(s):
    X = {c: m9.features(np.log(price(c))) for c in CO}; V, known, _ = q7.target(p, drift); return s, m9.bubble(s, True, m9.features(np.log(p.BTC)), V, known, p.index, X)[2]
def either(a, b, bills=False):
    """Bitcoin only if both hold it; a: leading model, b: stress"""
    out = np.where(a != 0, a, b); return np.where((b != 0) & bills, 2, out)
FS = w2["avg"]["RISK"]
def joint(F, lag=1, start=None, end=None, bills=False, thr=.5, every=1, stress=None):
    a, b = (i0 if start is None else start), (i1 if end is None else end); P = lambda f: e.positions(f, a, b, thr, "relative", every, lag=lag); return either(P(F), P(FS if stress is None else stress), bills)
def ends(f): return [float(money(f(1 + x))) for x in range(6)]
def vjob(a): return a[0], value(a[1], seed=a[2])
def basket(q, PX, best=None, lag=1):
    """q: positions of the primary model. While it holds Bitcoin: half Bitcoin, half in equal parts the coins with a year of prices, reset monthly; or, with `best` (surprise per coin and day), one coin"""
    names = ["btc", *CO]; m = i1 - i0; RX = np.column_stack([PX[c].values[i0 + 1:i1 + 1] / PX[c].values[i0:i1] - 1 for c in names] + [R[:, 1], R[:, 2]]); cost = np.r_[np.full(6, e.COST[0]), e.COST[1:]]; first = np.array([int(np.flatnonzero(np.isfinite(PX[c].values))[0]) for c in names]); v = None; cur = 0; money_ = [1e5]; mon = CAL.month.values; turn = 0
    for k in range(m):
        t = i0 + k; w = np.zeros(8)
        if q[k]: w[5 + q[k]] = 1
        elif best is None:
            on = [j for j in range(1, 6) if t - first[j] >= 252]; w[0] = .5; w[on] = .5 / len(on)
        else:
            s = best[t - lag]; ok = np.isfinite(s) & (t - first >= 252); j = int(np.where(ok, s, -9).argmax())
            if k == 0 or q[k - 1]: cur = j
            elif j != cur and s[j] - s[cur] >= .5 * abs(s[cur]): cur = j
            w[cur] = 1
        reset = v is None or q[k] != q[k - 1] or (not q[k] and ((best is None and mon[t] != mon[t - 1]) or (best is not None and w[cur] and v[cur] == 0)))
        if reset: tot = 1e5 if v is None else v.sum(); old = np.zeros(8) if v is None else v; z = w * tot; fee = (np.abs(z - old) * cost).sum(); v = w * (tot - fee); turn += 1
        v = v * (1 + np.nan_to_num(RX[k])); money_.append(v.sum())
    return np.array(money_), turn
def shifted(a):
    kind, o, q, PX, sur = a
    if kind == "basket": return basket(np.roll(q, o), PX)[0][-1]
    z = sur.copy(); z[i0 - 1:i1 - 1] = np.roll(sur[i0 - 1:i1 - 1], o, 0); return basket(q, PX, z)[0][-1]
if __name__ == "__main__":
    B = e9.build(str(R9 / "models9.pkl")); sd = B["seeds"]; F = {s: e9.fore(B, B["P"][s][L]) for s in [*sd, "all"]}; out = {}; q = joint(F["all"]); lead = pos(F["all"]); strs = pos(FS); D9 = json.load(open(R9 / "eval9.json")); lm = D9["new"][L]["mean_later"]; lr = D9["new"][L]["runs_mean_later"]
    for name, bills in ((J, False), ("Stress to bills", True)):
        l = ends(lambda x: joint(F["all"], x, bills=bills)); runs = [ends(lambda x: joint(F[s], x, bills=bills)) for s in sd]; o = out[name] = dict(later=l, mean_later=float(np.mean(l)), runs=[x[0] for x in runs], runs_mean_later=[float(np.mean(x)) for x in runs], better_than_leading_mean=int(sum(np.mean(x) > lm for x in runs)), better_run_by_run=int(sum(np.mean(x) > y for x, y in zip(runs, lr)))); print(name, [round(x / 1e6, 2) for x in l], f"mean {o['mean_later'] / 1e6:.2f} (leading {lm / 1e6:.2f}) runs {min(o['runs']) / 1e6:.2f}-{max(o['runs']) / 1e6:.2f} better than the leading model {o['better_than_leading_mean']} of 9, run by run {o['better_run_by_run']}", flush=True)
    # the other coins
    with ProcessPoolExecutor(9) as ex: CN = dict(ex.map(coin_nets, range(9)))
    PX = {"btc": p.BTC} | {c: price(c) for c in CO}; age = {c: np.flatnonzero(np.isfinite(PX[c].values))[0] + 252 for c in CO}; rh = B["base"]["Learned rhythm (as probabilities)"]; M = pd.read_pickle(R9 / "models9.pkl")["nets"]
    def vote(ss):
        """mean of the chances for Bitcoin and all coins old enough"""
        bt = np.mean([M[s, True][0] for s in ss], 0); st = [np.where(np.isfinite(bt), bt, B["base"]["Usual growth"])]
        for c in CO: x = np.nanmean([CN[s][c] for s in ss], 0); x[:age[c]] = np.nan; st.append(x)
        return np.nanmean(np.stack(st), 0)
    FV = {s: e9.fore(B, (rh + vote([s] if s != "all" else sd)) / 2) for s in [*sd, "all"]}
    for name, f in (("Coin vote", lambda s, x: pos(FV[s], lag=x)), ("Coin vote, either alarm", lambda s, x: joint(FV[s], x))): l = ends(lambda x: f("all", x)); runs = [ends(lambda x: f(s, x)) for s in sd]; ref = lm if name == "Coin vote" else out[J]["mean_later"]; pair = lr if name == "Coin vote" else out[J]["runs_mean_later"]; out[name] = dict(later=l, mean_later=float(np.mean(l)), runs=[x[0] for x in runs], runs_mean_later=[float(np.mean(x)) for x in runs], better_than_without_coins=int(sum(np.mean(x) > ref for x in runs)), better_run_by_run=int(sum(np.mean(x) > y for x, y in zip(runs, pair)))); print(name, [round(x / 1e6, 2) for x in l], f"mean {np.mean(l) / 1e6:.2f} runs {min(out[name]['runs']) / 1e6:.2f}-{max(out[name]['runs']) / 1e6:.2f} better than without coins {out[name]['better_than_without_coins']} of 9, run by run {out[name]['better_run_by_run']}")
    sur = np.column_stack([((rh + np.where(np.isfinite(x), x, np.nan)) / 2 * B["values"]).sum(1) for x in [np.mean([M[s, True][0] for s in sd], 0)] + [np.nanmean([CN[s][c] for s in sd], 0) for c in CO]])
    hb, _ = basket(np.zeros(i1 - i0, int), PX); print("basket held without calls", round(hb[-1]))
    for name, best in (("Basket", None), ("Best coin", sur)): r_ = [basket(joint(F["all"], 1 + x), PX, best, 1 + x) for x in range(6)]; w = r_[0][0]; out[name] = dict(later=[float(x[0][-1]) for x in r_], mean_later=float(np.mean([x[0][-1] for x in r_])), turns=r_[0][1], fall=float((w / np.maximum.accumulate(w) - 1).min()), basket_held=float(hb[-1])); print(name, [round(x / 1e6, 2) for x in out[name]["later"]], "changes", out[name]["turns"], "fall", round(out[name]["fall"], 2))
    # added after the plan, descriptive: the same calls (basket) or the same order of coins (best coin) at other times
    with ProcessPoolExecutor(12) as ex: sb = np.array(list(ex.map(shifted, [("basket", o, q, PX, None) for o in range(21, i1 - i0 - 20)]))); sc = np.array(list(ex.map(shifted, [("coin", o, q, PX, sur) for o in range(21, i1 - i0 - 20)])))
    out["Basket"]["p_calls"], out["Best coin"]["p_order"], out["Best coin"]["median_other_times"] = pval(sb, out["Basket"]["later"][0]), pval(sc, out["Best coin"]["later"][0]), float(np.median(sc)); print("basket: calls against other times p", out["Basket"]["p_calls"], "| best coin: order of coins at other times p", out["Best coin"]["p_order"], "median", round(out["Best coin"]["median_other_times"]))
    coins = {}
    for c in CO:
        pr = p.copy(); pr["BTC"] = PX[c]; s_ = m6.swing(pr); x = np.nanmean([CN[s][c] for s in sd], 0); fst = int(np.flatnonzero(np.isfinite(x).all(1))[0]); f0 = int(np.flatnonzero(np.isfinite(PX[c].values))[0]); j = max(i0, f0 + 60, fst + 1); RR = e.returns(pr, j, i1); h = e.hold(pr, j, i1, "BTC", e.COST[0])[-1]; E_ = np.where(np.isfinite(x), x, 1 / 7); f = np.c_[np.expm1(drift + s_[:, 0] * ((rh + E_) / 2 * B["values"]).sum(1)), ms]; a = [e.wealth(joint(f, 1 + y, j), RR)[-1] for y in range(6)]; b = [e.wealth(e.positions(f, j, i1, .5, "relative", 1, lag=1 + y), RR)[-1] for y in range(6)]; k = joint(f, 1, j); coins[c] = dict(start=str(CAL[j].date()), held=float(h), leading=b[0] / h, either=a[0] / h, leading_late=float(np.mean(b)) / h, either_late=float(np.mean(a)) / h, p=pval(np.log2(r.shifts(k, RR)), np.log2(a[0]))); print(c, {x: (round(y, 3) if not isinstance(y, str) else y) for x, y in coins[c].items()})
    # value of the calls
    P = {J: q, "Stress to bills": joint(F["all"], bills=True), "Coin vote": pos(FV["all"]), "Coin vote, either alarm": joint(FV["all"])}
    with ProcessPoolExecutor(4) as ex: V = dict(ex.map(vjob, [(k, x, 50 + i) for i, (k, x) in enumerate(P.items())]))
    for k, v in V.items(): print(f"{k:26s}{v['final']:9.0f} dbl {v['doublings_vs_bitcoin']:+.2f} itself {v['doublings_vs_itself']:+.2f} p {v['p_itself']:.4f} | chimps {v['beats_chimps']:.4f} | score {v['score']:+.3f} p {v['p_score']:.3f} | perfect {v['perfect']:.1%} fall {v['fall']:.0%} changes {v['changes']} share {[round(x, 2) for x in v['share']]}"); print("    ", {a: (b["days"], b["episodes"], round(b["out"], 2), round(b["false_alarm"], 2), round(b["p"], 3)) for a, b in v["falls"].items()})
    T = i1 - i0; gain = lambda a, b: (float(np.log2(money(a) / money(b))), int((a != b).sum()), pval(np.array([np.log2(money(np.roll(a, o)) / money(np.roll(b, o))) for o in range(21, T - 20)]), np.log2(money(a) / money(b)))); G = {"against the leading model": gain(q, lead), "against stress": gain(q, strs)}; print("gain", G)
    st = [i0] + [r.ix(p, str(d.date())) for d in pd.date_range("2020-02-01", "2024-12-23", freq="MS")]; f_ = [float(e.wealth(q[s - i0:], R[s - i0:])[-1] / e.wealth(np.zeros(i1 - s, int), R[s - i0:])[-1]) for s in st]; EX = dict(settings={f"{th:.0%} every {ev}": float(money(joint(F["all"], thr=th, every=ev))) for th in (0, .25, .5, 1., 2.) for ev in (1, 5, 21)}, starts=dict(n=len(st), better=sum(x > 1 for x in f_), low=min(f_), median=float(np.median(f_))), costs={str(x): float(e.wealth(q, R, e.COST * x)[-1]) for x in (0, 1, 2.5, 5)}); print({k: (round(v / 1e6, 2) if not isinstance(v, dict) else v) for k, v in EX["settings"].items()}, EX["starts"], {k: round(v / 1e6, 2) for k, v in EX["costs"].items()})
    w = np.log(e.wealth(q, R)); yr = CAL[i0 + 1:i1 + 1].year; lw = np.log(e.wealth(lead, R)); g_ = [float(e.wealth(q[s - i0:], R[s - i0:])[-1] / e.wealth(lead[s - i0:], R[s - i0:])[-1]) for s in st]; EX["against_leading"] = dict(starts_better=sum(x > 1 for x in g_), of=len(g_), median=float(np.median(g_)), years={int(a): float(np.exp(np.diff(w)[CAL[i0 + 1:i1 + 1].year == a].sum() - np.diff(lw)[CAL[i0 + 1:i1 + 1].year == a].sum()) - 1) for a in range(2020, 2027)}); EX["days"] = dict(both_bitcoin=float(((lead == 0) & (strs == 0)).mean()), only_leading_warns=float(((lead != 0) & (strs == 0)).mean()), only_stress_warns=float(((lead == 0) & (strs != 0)).mean()), both_warn=float(((lead != 0) & (strs != 0)).mean())); print(EX["against_leading"], EX["days"]); EX["years"] = {int(a): float(np.expm1(np.diff(w)[yr == a].sum())) for a in range(2020, 2027)}; ch = np.flatnonzero(np.r_[True, np.diff(q) != 0]); EX["calls"] = [dict(day=str(CAL[i0 + a].date()), asset="BMT"[q[a]], bitcoin=round(float(p.BTC.values[i0 + a])), money=round(float(np.exp(w[a])))) for a in ch]; print(EX["years"], len(ch), [(x["day"], x["asset"], x["bitcoin"]) for x in EX["calls"]])
    old9 = {k: v for k, v in D9["value"].items() if "holm_chimp" in v or "holm_itself" in v}; fam = {**{k: v for k, v in old9.items()}, **V}          # round 9 and round 10 together
    for x in ("p_itself", "p_chimp", "p_score"):
        ks = [k for k in fam if fam[k].get(x) is not None]
        for k, h in zip(ks, holm([fam[k][x] for k in ks])):
            if k in V: V[k]["holm_" + x[2:]] = float(h)
    print("family", len(fam), {k: {x: round(v[x], 4) for x in ("p_itself", "holm_itself", "p_chimp", "holm_chimp", "p_score", "holm_score")} for k, v in V.items()})
    # C7: 2016 to 2019, with the class values known at the start of each year (corrected after the independent check; before, those of 2019)
    vy = np.array([M[0, True][1][min(max(y, 2016), 2026)] for y in CAL.year]); BY = dict(B, values=vy); F = dict(F, all=e9.fore(BY, B["P"]["all"][L]))
    a0_, b0_ = a0, i0 - 1; RD = e.returns(p, a0_, b0_); hd = e.hold(p, a0_, b0_, "BTC", e.COST[0])[-1]; old = models(); Q = {"Leading model": pos(F["all"], start=a0_) if False else e.positions(F["all"], a0_, b0_, .5, "relative", 1), "Market stress": e.positions(FS, a0_, b0_, .5, "relative", 1), J: joint(F["all"], 1, a0_, b0_), "Learned rhythm": e.positions(old["Learned four-year rhythm"], a0_, b0_, .5, "relative", 1), "Boosted trees": e.positions(old["Boosted trees, all data and halving"], a0_, b0_, .5, "relative", 1)}; C7 = {}; rng = np.random.default_rng(77); m_ = b0_ - a0_
    for k, x in Q.items():
        W = e.wealth(x, RD); sh = np.log2(r.shifts(x, RD)); chg = int((np.diff(x) != 0).sum()); cz = []
        for _ in range(10000): z = rng.random(m_) < max(chg, 1) / m_; z[0] = True; g = np.flatnonzero(z); y = (rng.integers(3) + np.r_[0, np.cumsum(rng.integers(1, 3, len(g) - 1))]) % 3; cz.append(e.wealth(np.repeat(y, np.diff(np.r_[g, m_])), RD)[-1])
        C7[k] = dict(final=float(W[-1]), held=float(hd), p_itself=pval(sh, np.log2(W[-1])), beats_chimps=float((np.array(cz) < W[-1]).mean()), changes=chg, fall=float((W / np.maximum.accumulate(W) - 1).min()), fall_held=float((np.cumprod(1 + RD[:, 0]) / np.maximum.accumulate(np.cumprod(1 + RD[:, 0])) - 1).min()), late=[float(e.wealth((joint(F["all"], 1 + y, a0_, b0_) if k == J else e.positions({"Leading model": F["all"], "Market stress": FS, "Learned rhythm": old["Learned four-year rhythm"], "Boosted trees": old["Boosted trees, all data and halving"]}.get(k, FS), a0_, b0_, .5, "relative", 1, lag=1 + y)), RD)[-1]) for y in range(6)]); print("2016-2019", k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in C7[k].items() if a != "late"}, [round(x / 1e6, 2) for x in C7[k]["late"]])
    json.dump(dict(models=out, coins=coins, value=V, gain={k: dict(doublings=a, days=b, p=c) for k, (a, b, c) in G.items()}, extra=EX, early=C7), open(HERE / "joint10.json", "w"), indent=1, default=float); pd.to_pickle(dict(P=P | {L: lead, S: strs}, coin_nets=CN, basket=basket(q, PX)[0], best=basket(q, PX, sur)[0]), HERE / "joint10.pkl")
