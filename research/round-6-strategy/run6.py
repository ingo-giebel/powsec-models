"""One run of the plan: python3.14 run6.py forecasts | evaluate"""
import sys, json, time, numpy as np, pandas as pd
import m6, engine as e, models as M5
from concurrent.futures import ProcessPoolExecutor
H = m6.HERE; CAP = 1e5; PRIM = ["NO CALENDAR", "WITH CALENDAR"]
def ix(p, d, side="left"): return int(np.searchsorted(p.index.values, np.datetime64(d), side=side)) - (side == "right")
def pos_forecast(F, i0, i1): return e.positions(F, i0, i1, .5, "relative", 1)
def pos_weight(w, i0, i1): return np.where(w[i0 - 1:i1 - 1] > .5, 0, 1)
def pos_rule(p, i0, i1):
    up = {a: (p[a] > p[a].rolling(200).mean()).values for a in ("BTC", "MSCI")}; t = np.arange(i0 - 1, i1 - 1); return np.where(up["BTC"][t], 0, np.where(up["MSCI"][t], 1, 2))
def baseline_plus(p, f5, F, first="2015-07-01", seed=m6.SEED):
    """round 5 pipeline, economic and on-chain inputs added to the learners that take many inputs"""
    f = f5.copy(); new = [c for c in F if c.split(".")[0] in ("LIQ", "RATES", "RISK", "GROWTH", "CHAIN")]
    late = [c for c in new if F[c].first_valid_index() > pd.Timestamp("2012-08-21")]                       # needs full history there
    for c in new:
        if c not in late: f[("m_" if c.split(".")[0] != "CHAIN" else "x_") + c] = F[c]
    M5.JOBS = 8; return M5.forecasts(p, f, first=first, seed=seed), late
def all_positions(p, F, sign, drift, f5, first="2015-07-01", seed=m6.SEED, plus=True, drop=(), jobs=8):
    fc, t0 = m6.direction(p, F, sign, drift, first, seed, jobs, True, drop); a0, i1 = ix(p, "2016-01-04"), len(p) - 1
    P = {k: pos_forecast(v, a0, i1) for k, v in fc.items()}; W = {}
    for tag, g in ((" no cal", m6.NOCAL), (" cal", m6.GROUPS)): W["MONEY" + tag] = m6.money_rule(p, F, first, g, drop=drop); P["MONEY" + tag] = pos_weight(W["MONEY" + tag], a0, i1)
    R = e.returns(p, a0, i1); cal = lambda k: k in ("CYCLE", "WITH CALENDAR") or (k.endswith(" cal") and not k.endswith("no cal"))
    P["EXPERTS no cal"] = m6.vote(np.c_[tuple(P[k] for k in P if not cal(k))], R); P["EXPERTS cal"] = m6.vote(np.c_[tuple(P[k] for k in P if not k.startswith("EXPERTS"))], R)
    if plus:
        b, late = baseline_plus(p, f5, F, first, seed)
        for k in ("ridge", "forest", "boosting", "network", "average"): fc["PLUS " + k] = b[k]; P["PLUS " + k] = pos_forecast(b[k], a0, i1)
    P["RULE 200 days"] = pos_rule(p, a0, i1); return P, fc, W, a0, i1
def holm(p):
    p = np.array(p); o = np.argsort(p); z = np.empty(len(p)); z[o] = np.minimum(1, np.maximum.accumulate(p[o] * np.arange(len(p), 0, -1))); return z
def shifts(pos, R):
    """end value for every circular shift of the positions, fast in log space"""
    T = len(pos); offs = np.arange(21, T - 20); return np.array([e.wealth(np.roll(pos, o), R)[-1] for o in offs])
def holds(p, i0, i1):
    c = {"BTC": 0, "MSCI": 1, "TBILL": 2}; h = {a: e.hold(p, i0, i1, a, e.COST[c.get(a, 1)]) for a in ("BTC", "MSCI", "SPY", "QQQ", "ACWI", "GLD", "TBILL")}; h["50:50"] = (h["BTC"] + h["MSCI"]) / 2; return h
def _sh(a): return shifts(*a)
if __name__ == "__main__":
    if sys.argv[1] == "forecasts":
        for tag, cut in (("dev", "2019-12-31"), ("full", "2026-12-23")):
            t = time.time(); p, F, sign, drift, f5 = m6.inputs(cut); P, fc, W, a0, i1 = all_positions(p, F, sign, drift, f5); pd.to_pickle(dict(p=p, F=F, sign=sign, drift=drift, f5=f5, P=P, fc=fc, W=W, a0=a0, i1=i1), H / f"{tag}.pkl"); print(tag, len(P), "models", round(time.time() - t), "s", flush=True)
    else:
        d, dv = pd.read_pickle(H / "full.pkl"), pd.read_pickle(H / "dev.pkl"); p, P, a0, i1 = d["p"], d["P"], d["a0"], d["i1"]; n0 = dv["i1"] - dv["a0"]
        look = {k: int((P[k][:n0] != dv["P"][k]).sum()) for k in P}; print("positions that differ when the files end in 2019:", {k: v for k, v in look.items() if v} or "none")
        i0 = ix(p, "2020-01-02"); o = i0 - a0; R = e.returns(p, i0, i1); RD = e.returns(p, a0, i0 - 1); h = holds(p, i0, i1); best = max(h, key=lambda k: h[k][-1]); gb = h[best][-1] - CAP
        print("best buy and hold:", best, round(h[best][-1]), {k: round(v[-1]) for k, v in h.items()}); old = pd.read_pickle(m6.S5 / "curves.pkl"); print("baseline round 5", round(old["W"]["PRIMARY"][-1]))
        with ProcessPoolExecutor(8) as ex: S = dict(zip(P, ex.map(_sh, [(P[k][o:], R) for k in P])))
        mx = np.max(list(S.values()), 0); res = {}
        for k in P:
            w = e.wealth(P[k][o:], R); s = e.stats(w, P[k][o:]); q = S[k]; res[k] = s | dict(vs_best=(s["gain"] - gb) / gb, dev=e.wealth(P[k][:o - 1], RD)[-1], luck=(1 + (q >= w[-1]).sum()) / (1 + len(q)), luck_max=(1 + (mx >= w[-1]).sum()) / (1 + len(q)), luck_median=float(np.median(q)))
        for fam in (PRIM, [k for k in P if k not in PRIM]):
            for k, v in zip(fam, holm([res[k]["luck"] for k in fam])): res[k]["holm"] = float(v)
        dh = e.hold(p, a0, i0 - 1, "BTC", e.COST[0])[-1]; print(f"development 2016 to 2019: Bitcoin held {dh:.0f}")
        for k, r in sorted(res.items(), key=lambda x: -x[1]["final"]): print(f"{k:20s}{r['final']:10.0f}  vs best {r['vs_best']:+7.0%}  fall {r['maxfall']:.0%}  trades {r['trades']:3d}  share {[round(x, 2) for x in r['share']]}  luck {r['luck']:.3f} holm {r['holm']:.2f} max {r['luck_max']:.2f}  dev {r['dev']:9.0f}")
        json.dump(dict(best_hold=best, hold={k: v[-1] for k, v in h.items()}, results=res, lookahead=look), open(H / "results6.json", "w"), indent=1, default=float)
