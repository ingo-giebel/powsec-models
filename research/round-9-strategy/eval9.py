"""Round 9: everything planned, in one table."""
from value9 import *
import models9 as m9
from concurrent.futures import ProcessPoolExecutor
def back(P, vals):
    """expected surprise from class probabilities"""
    return P @ vals
def build(f="models9.pkl", cut=False):
    M = pd.read_pickle(HERE / f); D, p_, dr, V, known, sg_, Z = m9.prepare(cut); n_ = len(p_); t0 = r.ix(p_, "2016-01-04"); S = {k: np.where(np.isfinite(v), v, 1 / m9.K) for k, v in M["experts"].items()}; seeds = sorted({s for s, pre in M["nets"] if pre}); vc, vc0 = M["nets"][0, True][1][2020], M["nets"][0, True][1][2019]
    fill = lambda q: np.where(np.isfinite(q), q, S["Usual growth"]); nets = {s: fill(M["nets"][s, True][0]) for s in seeds}; solo = {s: fill(M["nets"][s, False][0]) for s in seeds}; nets["all"], solo["all"] = np.mean([nets[s] for s in seeds], 0), np.mean([solo[s] for s in seeds], 0); m_ = pd.read_pickle(m6.HERE / "wave2.pkl")["avg"]["RISK"][:n_, 1]; o = {}; W = {}
    for s in [*seeds, "all"]:
        E9 = [S[k] for k in m9.EXPERTS[:-1]] + [nets[s]]; Pp, w = m9.pool(E9, V, known, t0); W[s] = w; R_ = S["Learned rhythm"]
        o[s] = {"Information pool": Pp, "Rhythm + bubble network": (R_ + nets[s]) / 2, "Bubble network alone": nets[s], "Rhythm, stress and bubble network": (R_ + S["Market stress"] + nets[s]) / 3, "Network without the 90 markets": solo[s], "Rhythm + network without the 90 markets": (R_ + solo[s]) / 2}
    base = {"Learned rhythm (as probabilities)": S["Learned rhythm"], "Usual growth": S["Usual growth"]}
    return dict(P=o, base=base, W=W, vc=vc, values=np.where((p_.index < pd.Timestamp("2020-01-01"))[:, None], vc0, vc), p=p_, drift=dr, sg=sg_, ms=m_, V=V, known=known, seeds=seeds)
def fore(B, P): return np.c_[np.expm1(B["drift"] + B["sg"][:, 0] * (P * B["values"]).sum(1)), B["ms"]]
def kelly(B, P, lag=1, start=None, end=None, band=.2):
    """share of Bitcoin that maximizes expected log growth; rest in shares, or bills if shares are forecast to fall -> weights (days x 3) for i0..i1-1"""
    a, b = i0 if start is None else start, i1 if end is None else end; f = np.linspace(0, 1, 11); rb = np.expm1(B["drift"][:, None] + B["sg"][:, 0:1] * B["values"]); bill = np.r_[np.zeros(21), p.TBILL.values[21:len(rb)] / p.TBILL.values[:len(rb) - 21] - 1]; W = np.zeros((b - a, 3)); cur = None; side = 1
    for n_, t in enumerate(range(a - lag, b - lag)):
        m = B["ms"][t]; alt = m if m >= 0 else bill[t]; side_new = 1 if m >= 0 else 2; g = (P[t][:, None] * np.log1p(f[None] * rb[t][:, None] + (1 - f)[None] * alt)).sum(0); x = f[g.argmax()]
        if cur is None or abs(x - cur) >= band - 1e-9 or (side_new != side and cur < 1): cur, side = x, side_new
        W[n_, 0] = cur; W[n_, side] = 1 - cur
    return W
def wealth_w(W, R_=None):
    R_ = R if R_ is None else R_; v = 1e5 * (1 - (W[0] * e.COST).sum()); out = [1e5]; held = W[0] * v
    for t in range(len(W)):
        if t and np.abs(W[t] - W[t - 1]).sum() > 1e-9: v = held.sum(); z = W[t] * v; held = z * (1 - (np.abs(z - held) * e.COST).sum() / v)
        held = held * (1 + R_[t]); out.append(held.sum())
    return np.array(out)
def later(F): return [float(money(pos(F, lag=1 + x))) for x in range(6)]
def bits(P, U, V, sel): c = np.digitize(V[sel], m9.EDGES); return float(np.log2(P[sel, c] / U[sel, c]).mean())
def vjob(a): return a[0], value(a[1], seed=a[2])
PRIMARY = ["Information pool", "Rhythm + bubble network", "Pool with Kelly share"]
if __name__ == "__main__":
    B = build(); C = build("models9cut.pkl", True); sel = np.arange(i0 - 1, n); sel = sel[np.isfinite(B["V"][sel])]; U = B["base"]["Usual growth"]
    d = {k: float(np.abs(B["P"][0][k][:len(C["P"][0][k])] - C["P"][0][k])[:-1].max()) for k in C["P"][0]}; print("files that end on 2022-12-30, first run: largest difference of a probability before the last day", d)
    new = {}; F = {}; seeds = B["seeds"]; rh = later(fore(B, B["base"]["Learned rhythm (as probabilities)"])); rz = later(frc(Z7["RHYTHM"])); print("learned rhythm", np.round(np.array(rz) / 1e6, 2), "as probabilities", np.round(np.array(rh) / 1e6, 2), "bits per month", round(bits(B["base"]["Learned rhythm (as probabilities)"], U, B["V"], sel), 4))
    for k in B["P"]["all"]:
        F[k] = fore(B, B["P"]["all"][k]); l = later(F[k]); runs = [later(fore(B, B["P"][s][k])) for s in seeds]; new[k] = dict(later=l, mean_later=float(np.mean(l)), runs=[x[0] for x in runs], runs_mean_later=[float(np.mean(x)) for x in runs], runs_better_than_rhythm=int(sum(np.mean(x) > np.mean(rz) for x in runs)), bits_per_month=bits(B["P"]["all"][k], U, B["V"], sel), now="BMT"[pos(F[k])[-1]])
    K_ = {x: wealth_w(kelly(B, B["P"]["all"]["Information pool"], 1 + x)) for x in range(6)}; Kr = [[wealth_w(kelly(B, B["P"][s]["Information pool"], 1 + x))[-1] for x in range(6)] for s in seeds]; kw = kelly(B, B["P"]["all"]["Information pool"]); new["Pool with Kelly share"] = dict(later=[float(K_[x][-1]) for x in K_], mean_later=float(np.mean([K_[x][-1] for x in K_])), runs=[float(x[0]) for x in Kr], runs_mean_later=[float(np.mean(x)) for x in Kr], runs_better_than_rhythm=int(sum(np.mean(x) > np.mean(rz) for x in Kr)), mean_share=float(kw[:, 0].mean()), changes=int((np.abs(np.diff(kw, axis=0)).sum(1) > 1e-9).sum()), fall=float((K_[0] / np.maximum.accumulate(K_[0]) - 1).min()), now=[round(float(x), 1) for x in kw[-1]])
    # Kelly share: the same weights at other times
    T = len(kw); sh = np.array([np.log2(wealth_w(np.roll(kw, o, 0))[-1]) for o in range(21, T - 20)]); new["Pool with Kelly share"] |= dict(p_itself=pval(sh, np.log2(K_[0][-1])), doublings_vs_itself=float(np.log2(K_[0][-1]) - sh.mean()), doublings_vs_bitcoin=float(np.log2(K_[0][-1] / HOLD)), final=float(K_[0][-1]))
    P = {k: pos(f) for k, f in models().items()} | pd.read_pickle(PSM / "round8/comb8.pkl")["P_primary"]; old = list(P); P |= {k: pos(F[k]) for k in F}; RU = pd.read_pickle(PSM / "round8/rules8.pkl"); crude = {"Halving clock (crude rule)": RU["Halving clock"], "Price above its 200-day average (crude rule)": RU["Price above its average"], "Bitcoin held": np.zeros(i1 - i0, int)}
    with ProcessPoolExecutor(12) as ex: V9 = dict(ex.map(vjob, [(k, q, j) for j, (k, q) in enumerate((P | crude).items())]))
    fam = list(P) + ["Pool with Kelly share"]; get = lambda k, x: (V9.get(k) or new[k]).get(x)
    for x in ("p_itself", "p_chimp", "p_score"):
        ks = [k for k in fam if get(k, x) is not None]
        for k, h in zip(ks, holm([get(k, x) for k in ks])): (V9.get(k) or new[k])["holm_" + x[2:]] = float(h)
    json.dump(dict(classes=dict(edges=[-30, -20, -10, 0, 10, 20, 30], usual_frequency=FREQ.tolist(), bits=BITS.tolist(), days_since_2020=np.bincount(CLS(GAP[OK]), minlength=8).tolist()), perfect=float(WP), bitcoin=float(HOLD), rhythm_later=rz, value=V9, new=new, pool_weights={str(y): dict(zip(m9.EXPERTS, B["W"]["all"][r.ix(p, f"{y}-02-01")].round(4).tolist())) for y in range(2017, 2027)}, class_values=B["vc"].tolist(), difference_cut=d), open(HERE / "eval9.json", "w"), indent=1); pd.to_pickle(dict(P=P | crude, F=F, kelly=kw, W={k: e.wealth(q, R) for k, q in (P | crude).items()} | {"Pool with Kelly share": K_[0]}), HERE / "eval9.pkl")
    for k, v in new.items(): print(f"{k:42s}{v['later'][0]:9.0f} later {[round(x / 1e6, 2) for x in v['later']]} mean {v['mean_later'] / 1e6:.2f} runs {min(v['runs']) / 1e6:.2f}-{max(v['runs']) / 1e6:.2f} better than rhythm {v['runs_better_than_rhythm']} bits/month {v.get('bits_per_month', 0):+.4f} now {v['now']}")
    print({k: v for k, v in new["Pool with Kelly share"].items() if k not in ("runs", "runs_mean_later", "later")}); print("weights", json.dumps({y: B["W"]["all"][r.ix(p, f"{y}-02-01")].round(2).tolist() for y in (2017, 2020, 2022, 2024, 2026)}))
    for k, v in V9.items(): print(f"{k:42s}{v['final']:9.0f} dbl vs BTC {v['doublings_vs_bitcoin']:+.2f} itself {v['doublings_vs_itself']:+.2f} p {v['p_itself']:.4f} holm {v.get('holm_itself', 9):.3f} | chimps beaten {v['beats_chimps']:.4f} holm {v.get('holm_chimp', 9):.3f} | score {v['score']:+.3f} p {v['p_score']:.3f} holm {v.get('holm_score', 9):.2f} plain {v['plain_score']:+.3f} p {v['p_plain_score']:.3f} | w.hits {v['weighted_hits']:.2f} perfect {v['perfect']:.1%} fall {v['fall']:.0%} ch {v['changes']}")
    for k in ("Boosted trees, all data and halving", "Learned four-year rhythm", "Information pool", "Rhythm + bubble network", "Halving clock (crude rule)"): print(k, {a: (b["days"], b["episodes"], round(b["out"], 2), round(b["false_alarm"], 2), b["sedi"] and round(b["sedi"], 2), round(b["p"], 3)) for a, b in V9[k]["falls"].items()})
    # is the gain of the leading model over the learned rhythm more than chance? both paths moved together, and the days on which they differ
    a, b = P["Rhythm + bubble network"], P["Learned four-year rhythm"]; T = len(a); d = np.log2(money(a)) - np.log2(money(b)); g = np.array([np.log2(money(np.roll(a, o))) - np.log2(money(np.roll(b, o))) for o in range(21, T - 20)]); print("leading model against rhythm: doublings", round(d, 3), "days that differ", int((a != b).sum()), "p of the gain", pval(g, d)); X = json.load(open(HERE / "eval9.json")); X["lead_against_rhythm"] = dict(doublings=float(d), days=int((a != b).sum()), p=pval(g, d)); json.dump(X, open(HERE / "eval9.json", "w"), indent=1)
