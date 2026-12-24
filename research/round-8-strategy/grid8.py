"""Part B: how arbitrary are the numbers of the rule? Horizon (refitted), threshold, rhythm of decisions; starts, costs, late trades, other assets."""
from lib8 import *
from concurrent.futures import ProcessPoolExecutor
HZ, TH, EV = (7, 14, 30, 60, 90), (0., .25, .5, 1., 2.), (1, 5, 21); MOD = ["Learned four-year rhythm", "Market stress and credit", "Boosted trees, all data and halving", "Inputs that kept their sign", "Momentum of the price"]; T0 = q7.target
def fcast(a):
    k, h = a; q7.target = lambda p_, d_, days=30: T0(p_, d_, h); Q = E.copy(); el = (p.index - M5.HALVINGS[np.searchsorted(M5.HALVINGS.values, p.index.values, side="right") - 1]).days.values * 2 * np.pi / 1461
    if k == MOD[0]: z = q7.rhythm(p, drift)[0]
    elif k == MOD[1]: z = q7.ridge(p, Q, drift, "RISK")
    elif k == MOD[2]: Q["PRICE.cyc_sin"], Q["PRICE.cyc_cos"] = np.sin(el), np.cos(el); z = q7.trees(p, Q, drift, 0, None)
    elif k == MOD[3]: z = q7.reliable(p, Q, drift)[0]
    else: z = q7.ridge(p, Q[["PRICE.b_mom21", "PRICE.b_mom63", "PRICE.b_mom252", "PRICE.b_d200"]].set_axis(["MOM.a", "MOM.b", "MOM.c", "MOM.d"], axis=1), drift, "MOM")
    return a, np.c_[np.expm1(drift * h / 30 + sg[:, 0] * (h / 30) ** .5 * z), (1 + ms) ** (h / 30) - 1]
def cell(a):
    k, h, th, ev, f = a; q = pos(f, th, ev); t, c, cls, A, _ = daily(q, h, th); s = shift_test(c, cls, A); return dict(model=k, horizon=h, threshold=th, every=ev, final=float(money(q)), changes=int((np.diff(q) != 0).sum()), **s)
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        F = dict(ex.map(fcast, [(k, h) for k in MOD[::-1] for h in HZ])); C = list(ex.map(cell, [(k, h, th, ev, F[k, h]) for k in MOD for h in HZ for th in TH for ev in EV], chunksize=8))
    G = pd.DataFrame(C); pd.to_pickle(F, HERE / "grid8.pkl"); out = {"cells": C, "summary": {}}
    for k in MOD:
        g = G[G.model == k]; o = g[(g.horizon == 30) & (g.threshold == .5) & (g.every == 1)].iloc[0]; out["summary"][k] = dict(ours=o.final, rank=int((g.final > o.final).sum() + 1), low=g.final.min(), median=g.final.median(), high=g.final.max(), above_bitcoin=int((g.final > HOLD).sum()), above_twice_bitcoin=int((g.final > 2 * HOLD).sum()), p_hit_below_5=int((g.p_hit < .05).sum()), p_adv_below_5=int((g.p_advantage < .05).sum()), median_p_hit=g.p_hit.median(), median_p_adv=g.p_advantage.median(), by_horizon={h: float(g[g.horizon == h].final.median()) for h in HZ}, by_threshold={t: float(g[g.threshold == t].final.median()) for t in TH}, by_every={v: float(g[g.every == v].final.median()) for v in EV}); print(k, json.dumps(out["summary"][k], default=float))
    # the main models: starts, costs, other assets, no bills
    M = {k: pos(f) for k, f in models().items()}; M["Halving clock (crude rule)"] = pd.read_pickle(HERE / "rules8.pkl")["Halving clock"]; st = [r.ix(p, str(d.date())) for d in pd.date_range("2020-01-02", "2024-12-23", freq="MS")]; st[0] = i0; out["starts"], out["variants"] = {}, {}
    for k, q in M.items():
        f = []
        for s in st: w = e.wealth(q[s - i0:], R[s - i0:])[-1]; f.append(float(w / e.wealth(np.zeros(i1 - s, int), R[s - i0:])[-1]))
        v = dict(ours=float(money(q)))
        for x in (0, 2.5, 5): v[f"costs x {x}"] = float(e.wealth(q, R, e.COST * x)[-1])
        risky = q.copy()
        for t in range(len(risky)):
            if risky[t] == 2: risky[t] = risky[t - 1] if t else 1
        v["without Treasury bills"] = float(money(risky))
        for name, col in (("S&P 500", "SPY"), ("Nasdaq 100", "QQQ"), ("gold", "GLD")): RR = R.copy(); x = p[col].values; RR[:, 1] = x[i0 + 1:i1 + 1] / x[i0:i1] - 1; v[name + " instead of world shares"] = float(e.wealth(q, RR)[-1])
        out["starts"][k] = dict(n=len(st), better=sum(x > 1 for x in f), twice=sum(x > 2 for x in f), low=min(f), median=float(np.median(f)), high=max(f), factors=f); out["variants"][k] = v; print(k, {a: b for a, b in out["starts"][k].items() if a != "factors"}, {a: round(b / 1e6, 2) for a, b in v.items()})
    json.dump(out, open(HERE / "grid8.json", "w"), indent=1, default=float)
