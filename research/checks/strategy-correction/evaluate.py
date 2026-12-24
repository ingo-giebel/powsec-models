"""Money of the refitted models (causal.py). The setting is chosen again on 2016 to 2019 for every mode, to see whether the correction would have changed the choice."""
import causal as c, json, numpy as np, pandas as pd, m6, models as M5, engine as e, run6 as r
from causal import HERE, PSM, MODES
R5, R6 = pd.read_pickle(HERE / "causal.pkl"); d5 = pd.read_pickle(PSM / "round5/strategy/full.pkl"); d6 = pd.read_pickle(PSM / "round6/full.pkl"); bags = pd.read_pickle(PSM / "round6/bags.pkl")
p = d5["p"]; n = len(p); a0, i0, i1 = r.ix(p, "2016-01-04"), r.ix(p, "2020-01-02"), n - 1; o = i0 - a0; R = e.returns(p, i0, i1); RD = e.returns(p, a0, i0 - 1); assert (d6["p"].index == p.index).all()
G = e.CFG["grid"]; NAMES = M5.MODELS; SET = [(m, "points", x, k) for m in NAMES for x in G["threshold_points"] for k in G["decision_every_trading_days"]] + [(m, "relative", x, k) for m in NAMES for x in G["threshold_relative"] for k in G["decision_every_trading_days"]]
hold = e.hold(p, i0, i1, "BTC", e.COST[0])[-1]; out = {}; ref = {}
def show(mode, name, pos):
    w = e.wealth(pos[o:], R); sh = r.shifts(pos[o:], R); late = [e.wealth(pos[o - x:len(pos) - x], R)[-1] for x in range(6)]; ref.setdefault(name, pos); st = e.stats(w, pos[o:])
    q = dict(final=float(w[-1]), vs_btc=float((w[-1] - hold) / (hold - 1e5)), fall=float(st["maxfall"]), trades=st["trades"], luck=float((1 + (sh >= w[-1]).sum()) / (1 + len(sh))), late=[float(x) for x in late], days_changed=int((pos[o:] != ref[name][o:]).sum()), now="BMT"[pos[-1]])
    out.setdefault(name, {})[mode] = q; print(f"{name:34s}{mode:8s}{q['final']:11.0f} vs BTC {q['vs_btc']:+6.0%} fall {q['fall']:.0%} trades {q['trades']:3d} luck {q['luck']:.3f} days changed {q['days_changed']:4d} now {q['now']} late", [round(x / 1e6, 2) for x in late], flush=True)
drift = d6["drift"]; sg = m6.swing(p)[:, 0]
for mode in MODES:
    F = dict(d5["F"]); 
    for k in ("cycle", "ridge", "forest", "boosting", "network"): v = np.log1p(d5["F"][k]).copy(); v[:, 0] = R5[mode, k]; F[k] = np.expm1(v); mode == "old" and print("old mode against round 5, largest difference", k, float(np.nanmax(np.abs(F[k] - d5["F"][k]))))
    F["average"] = np.expm1(np.mean([np.log1p(F[k]) for k in NAMES[1:-1]], 0)); dev = {s: e.wealth(e.positions(F[s[0]], a0, i0 - 1, s[2], s[1], s[3]), RD)[-1] for s in SET}; best = sorted(SET, key=lambda s: -dev[s])[:3]
    print(mode, "best settings of 2016 to 2019:", [(s, round(dev[s])) for s in best], "| frozen setting", round(dev["average", "relative", .5, 1]))
    show(mode, "baseline (frozen setting)", e.positions(F["average"], a0, i1, .5, "relative", 1)); s = best[0]; show(mode, "round 5, choice made again", e.positions(F[s[0]], a0, i1, s[2], s[1], s[3])); show(mode, "round 5, boosting alone", e.positions(F["boosting"], a0, i1, .5, "relative", 1))
    cyc, tre, cal = [], [], []
    for b in range(9):
        fc = bags[b][0]; z = lambda v: (np.log1p(v[:, 0]) - drift) / sg; m = fc["CYCLE"][:, 1]; back = lambda v: np.c_[np.expm1(drift + sg * v), m]; cy, tr = R6[mode, b]; cyc.append(back(cy)); tre.append(back(tr)); cal.append(back(z(fc["WITH CALENDAR"]) + (cy - z(fc["CYCLE"])) / 8))
        if mode == "old" and b == 0: print("old mode against round 6, largest difference", [float(np.nanmax(np.abs(x[-1] - fc[k]))) for x, k in ((cyc, "CYCLE"), (tre, "BOOSTING cal"), (cal, "WITH CALENDAR"))])
    for name, x in (("all data + halving (trees)", tre), ("cycle, ridge, mean of 9", cyc), ("planned with calendar", cal)): show(mode, name, e.positions(np.mean(x, 0), a0, i1, .5, "relative", 1))
    fin = [e.wealth(e.positions(x, a0, i1, .5, "relative", 1)[o:], R)[-1] for x in tre]; print(mode, "single runs of the trees, million:", [round(x / 1e6, 2) for x in sorted(fin)])
json.dump(out, open(HERE / "causal.json", "w"), indent=1)
