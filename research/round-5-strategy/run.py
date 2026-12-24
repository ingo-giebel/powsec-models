"""dev: choose settings with data cut at 2019. test: evaluate the frozen choice, luck checks, start dates, needed skill."""
import json, sys, itertools
import numpy as np, pandas as pd
import engine as e
from models import HERE, MODELS
C = e.CFG; G = C["grid"]; SETTINGS = [(m, "points", x, k) for m in MODELS for x in G["threshold_points"] for k in G["decision_every_trading_days"]] + [(m, "relative", x, k) for m in MODELS for x in G["threshold_relative"] for k in G["decision_every_trading_days"]]
name = lambda s: f"{s[0]} | {'%g points' % (100 * s[2]) if s[1] == 'points' else '%g%% relative' % (100 * s[2])} | every {s[3]}"
def ix(p, d, side): return int(np.searchsorted(p.index.values, np.datetime64(d), side=side)) - (side == "right")
def clean(x):
    if isinstance(x, dict): return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)): return [clean(v) for v in x]
    if isinstance(x, (np.integer,)): return int(x)
    if isinstance(x, (float, np.floating)): return float("%.8g" % x) if np.isfinite(x) else None
    return x
dump = lambda n, x: (HERE / n).write_text(json.dumps(clean(x), indent=1))

def dev():
    d = pd.read_pickle(HERE / "dev.pkl"); p, F = d["p"], d["F"]; i0, i1 = ix(p, C["development"][0], "left"), ix(p, C["development"][1], "right"); R = e.returns(p, i0, i1); out = {}
    for s in SETTINGS: pos = e.positions(F[s[0]], i0, i1, s[2], s[1], s[3]); out[name(s)] = e.stats(e.wealth(pos, R), pos)["final"]
    hb, hm = e.hold(p, i0, i1, "BTC", e.COST[0])[-1], e.hold(p, i0, i1, "MSCI", e.COST[1])[-1]
    best = max(SETTINGS, key=lambda s: out[name(s)]); per = {m: max((s for s in SETTINGS if s[0] == m), key=lambda s: out[name(s)]) for m in MODELS}
    dump("selection.json", dict(period=C["development"], hold_btc=hb, hold_msci=hm, primary=best, per_model=per, final=out))
    print("hold BTC %.0f MSCI %.0f" % (hb, hm)); print("PRIMARY", name(best), round(out[name(best)])); [print(f"{name(s):45s} {out[name(s)]:14.0f}") for s in per.values()]

def holm(p):
    p = np.array(p); o = np.argsort(p); z = np.empty(len(p)); z[o] = np.minimum(1, np.maximum.accumulate(p[o] * np.arange(len(p), 0, -1))); return z

def test():
    d = pd.read_pickle(HERE / "full.pkl"); p, F = d["p"], d["F"]; dv = pd.read_pickle(HERE / "dev.pkl"); k = len(dv["p"])
    look = max(float(np.nanmax(np.abs(F[m][:k] - dv["F"][m]))) for m in MODELS); assert (p.index[:k] == dv["p"].index).all()
    sel = json.load(open(HERE / "selection.json")); i0, i1 = ix(p, C["start"], "left"), ix(p, C["end"], "right"); R = e.returns(p, i0, i1); T = i1 - i0; cap = C["start_capital_usd"]
    H = {"BTC": e.hold(p, i0, i1, "BTC", e.COST[0]), "MSCI": e.hold(p, i0, i1, "MSCI", e.COST[1]), "TBILL": e.hold(p, i0, i1, "TBILL", e.COST[2])} | {q: e.hold(p, i0, i1, q, e.COST[1]) for q in ("SPY", "QQQ", "ACWI", "GLD")}
    w = C["benchmark_weights"]; H["BLEND"] = sum(w[a] * H[a] for a in w); g = {a: v[-1] - cap for a, v in H.items()}
    P = {s: e.positions(F[s[0]], i0, i1, s[2], s[1], s[3]) for s in SETTINGS}; W = {s: e.wealth(P[s], R) for s in SETTINGS}
    # adaptive: each January the setting with the most money since 2016
    j0 = ix(p, C["development"][0], "left"); RL = e.returns(p, j0, i1); full = {s: e.positions(F[s[0]], j0, i1, s[2], s[1], s[3]) for s in SETTINGS}; WL = {s: e.wealth(full[s], RL) for s in SETTINGS}
    ad = np.empty(T, int); chosen = {}; yr = p.index[i0:i1].year
    for y in np.unique(yr):
        a = np.flatnonzero(yr == y); b = max(SETTINGS, key=lambda s: WL[s][i0 + a[0] - j0]); chosen[int(y)] = name(b); ad[a] = full[b][i0 - j0 + a]
    def row(pos, wl):
        o = e.stats(wl, pos)
        for a in ("BLEND", "BTC", "MSCI"): o["vs_" + a], o["verdict_" + a] = e.verdict(o["gain"], g[a])
        return o
    offs = np.arange(21, T - 20)
    def shift(pos): return np.array([e.wealth(np.roll(pos, o), R)[-1] for o in offs])
    rng = np.random.default_rng(C["seed"]); nb = -(-T // 63); st = rng.integers(0, T - 62, (4999, nb)); idx = (st[:, :, None] + np.arange(63)).reshape(4999, -1)[:, :T]
    def boot(wl, b): x = np.diff(np.log(wl)) - np.diff(np.log(b)); z = x[idx].sum(1); return dict(ratio=float(np.exp(x.sum())), interval=np.exp(np.percentile(z, [2.5, 97.5])), p=(1 + (z - x.sum() >= x.sum()).sum()) / 5000)
    fam = {"PRIMARY": tuple(sel["primary"])} | {m: tuple(s) for m, s in sel["per_model"].items()}; res = {}
    for q, s in fam.items():
        sh = shift(P[s]); res[q] = row(P[s], W[s]) | dict(setting=name(s), luck_p=(1 + (sh >= W[s][-1]).sum()) / (1 + len(sh)), luck_median=np.median(sh), vs_blend=boot(W[s], H["BLEND"]), vs_btc=boot(W[s], H["BTC"]))
    wa = e.wealth(ad, R); sh = shift(ad); res["adaptive"] = row(ad, wa) | dict(setting="chosen each January", chosen=chosen, luck_p=(1 + (sh >= wa[-1]).sum()) / (1 + len(sh)), luck_median=np.median(sh), vs_blend=boot(wa, H["BLEND"]), vs_btc=boot(wa, H["BTC"]))
    sec = [q for q in res if q != "PRIMARY"]
    for q, h in zip(sec, holm([res[q]["luck_p"] for q in sec])): res[q]["luck_holm"] = h
    lit = {m: row(P[(m, "points", .5, 1)], W[(m, "points", .5, 1)]) for m in MODELS}
    lit_btc = {}
    for m in MODELS: q = e.positions(F[m], i0, i1, .5, "points", 1, initial="BTC"); lit_btc[m] = row(q, e.wealth(q, R))
    allr = {name(s): row(P[s], W[s]) for s in SETTINGS}; best = max(SETTINGS, key=lambda s: W[s][-1])
    mx = np.max([shift(P[s]) for s in SETTINGS], 0); hind = allr[name(best)] | dict(setting=name(best), luck_p=(1 + (shift(P[best]) >= W[best][-1]).sum()) / (1 + len(offs)), luck_p_max=(1 + (mx >= W[best][-1]).sum()) / (1 + len(offs)))
    # forecasts: size, hits and events
    from models import outcomes
    y, _ = outcomes(p, C["horizon_calendar_days"]); y = np.expm1(y); rel = y[:, 0] - y[:, 1]; ok = np.arange(i0, i1)[np.isfinite(rel[i0:i1])]; q = {}
    for m in MODELS:
        f = F[m]; fr = f[:, 0] - f[:, 1]; base = F["mean"]
        q[m] = dict(largest=np.nanmax(fr[i0:i1]), smallest=np.nanmin(fr[i0:i1]), hit=np.mean(np.sign(fr[ok]) == np.sign(rel[ok])), corr=np.corrcoef(fr[ok], rel[ok])[0, 1] if np.std(fr[ok]) > 0 else None, r2_btc=1 - ((y[ok, 0] - f[ok, 0]) ** 2).sum() / ((y[ok, 0] - base[ok, 0]) ** 2).sum(), r2_msci=1 - ((y[ok, 1] - f[ok, 1]) ** 2).sum() / ((y[ok, 1] - base[ok, 1]) ** 2).sum(), both_negative=np.mean((f[i0:i1] < 0).all(1)))
    ev = lambda a, b, x: dict(days=int((rel[a:b] >= x).sum()), below=int((rel[a:b] <= -x).sum()), n=int(np.isfinite(rel[a:b]).sum()))
    a0 = ix(p, "2012-01-12", "left"); events = {str(x): {"since2012": ev(a0, i1, x), "test": ev(i0, i1, x)} for x in (.05, .1, .2, .3, .5)}
    episodes = []
    for t in np.flatnonzero(np.abs(np.nan_to_num(rel)) >= .5):
        if t < a0: continue
        if not episodes or (p.index[t] - pd.Timestamp(episodes[-1][1])).days > 30: episodes.append([str(p.index[t].date()), str(p.index[t].date()), float(rel[t])])
        else: episodes[-1][1] = str(p.index[t].date()); episodes[-1][2] = max(episodes[-1][2], float(rel[t]), key=abs)
    # needed skill
    dec = np.arange(0, T, 21); seg = [slice(x, min(x + 21, T)) for x in dec]; sr = np.array([np.prod(1 + R[s], 0) for s in seg]); better = np.where(sr[:, 0] > sr[:, 1], 0, 1); skill = {}
    ub, um = g["BLEND"], g["BTC"]
    for h in (.5, .55, .6, .65, .7, .75, .8, .9, 1.0):
        fin = np.empty(2000)
        for r in range(2000 if h < 1 else 1): c = np.where(rng.random(len(dec)) < h, better, 1 - better); fin[r] = e.wealth(np.repeat(c, 21)[:T], R)[-1]
        fin = fin[: 2000 if h < 1 else 1] - cap; skill[h] = dict(median=np.median(fin) + cap, q10=np.percentile(fin, 10) + cap, q90=np.percentile(fin, 90) + cap, blend20=np.mean(fin >= 1.2 * ub), blend100=np.mean(fin >= 2 * ub), btc20=np.mean(fin >= 1.2 * um), btc100=np.mean(fin >= 2 * um))
    per = {}
    PF = np.nan_to_num(y, nan=0.0)
    for x in (0, .1, .2, .5): z = e.positions(PF, i0, i1, x, "points", 1, lag=0); per[x] = row(z, e.wealth(z, R))
    # every monthly start
    starts = {}
    for s0 in pd.date_range(C["start"][:7], "2025-12", freq="MS"):
        a = ix(p, s0, "left"); r = R[a - i0:]; hb, hm = e.hold(p, a, i1, "BTC", e.COST[0])[-1], e.hold(p, a, i1, "MSCI", e.COST[1])[-1]; B = w["BTC"] * hb + w["MSCI"] * hm - cap; o = dict(btc=hb - cap, msci=hm - cap, blend=B)
        for z, s in fam.items():
            v = e.wealth(e.positions(F[s[0]], a, i1, s[2], s[1], s[3]), r)[-1] - cap; o[z] = v
        starts[str(s0.date())] = o
    cost = {str(k_): e.wealth(P[fam["PRIMARY"]], R, e.COST * k_)[-1] for k_ in (0, 1, 2, 5)}
    cnt = lambda b, x: int(sum(r["vs_" + b] >= x for r in allr.values()))
    counts = {b: {"20": cnt(b, .2), "100": cnt(b, 1.0)} for b in ("BLEND", "BTC", "MSCI")}
    dump("results.json", dict(first=str(p.index[i0].date()), last=str(p.index[i1].date()), lookahead_max_difference=look, hold={a: e.stats(v) for a, v in H.items()}, family=res, literal=lit, literal_start_btc=lit_btc, hindsight=hind, counts=counts | {"n": len(SETTINGS)}, forecasts=q, events=events, episodes=episodes, skill=skill, foresight=per, cost=cost, starts=starts, all=allr))
    pd.to_pickle({"index": p.index[i0:i1 + 1], "H": H, "W": {q: W[s] for q, s in fam.items()} | {"adaptive": wa, "hindsight": W[best]}, "P": {q: P[s] for q, s in fam.items()} | {"adaptive": ad}}, HERE / "curves.pkl")
    print("look-ahead", look); print("HOLD", {a: round(v[-1]) for a, v in H.items()})
    for q_, r in res.items(): print(f"{q_:15s}{r['setting']:42s}{r['final']:10.0f} blend {r['vs_BLEND']:+.0%} btc {r['vs_BTC']:+.0%} fall {r['maxfall']:.0%} trades {r['trades']:3d} luck {r['luck_p']:.3f} holm {r.get('luck_holm', float('nan')):.2f}")
    print("LITERAL", {m: (round(r["final"]), r["trades"]) for m, r in lit.items()}); print("HINDSIGHT", name(best), hind["final"], hind["luck_p"], hind["luck_p_max"]); print("COUNTS", counts, len(SETTINGS))
globals()[sys.argv[1]]()
