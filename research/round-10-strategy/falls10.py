"""Largest fall and end value of the joint and the leading model: runs, delays, settings, coins, 2016 to 2019."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from joint10 import *
B = e9.build(str(R9 / "models9.pkl")); sd = B["seeds"]; F = {s: e9.fore(B, B["P"][s][L]) for s in [*sd, "all"]}
def fv(q, RR=R): w = e.wealth(q, RR); return float((w / np.maximum.accumulate(w) - 1).min()), float(w[-1])
P2 = lambda f, th=.5, ev=1, lag=1: e.positions(f, i0, i1, th, "relative", ev, lag=lag)
rows = {"runs": [(f"run {s}", F[s], {}) for s in sd], "days late": [(f"{x} days late", F["all"], dict(lag=1 + x)) for x in range(6)], "settings": [(f"{th:.0%}, every {ev}", F["all"], dict(thr=th, every=ev)) for th in (0, .25, .5, 1., 2.) for ev in (1, 5, 21)]}; out = {}
for k, v in rows.items():
    a = [(n_, fv(joint(f, **o)), fv(P2(f, o.get("thr", .5), o.get("every", 1), o.get("lag", 1)))) for n_, f, o in v]; out[k] = [dict(name=n_, joint_fall=j[0], leading_fall=l[0], joint=j[1], leading=l[1]) for n_, j, l in a]; print(k, len(a), "smaller fall", sum(j[0] > l[0] for _, j, l in a), "more money", sum(j[1] > l[1] for _, j, l in a), "| joint fall", [round(j[0], 2) for _, j, _ in a], "leading", [round(l[0], 2) for _, _, l in a])
CN = pd.read_pickle(HERE / "joint10.pkl")["coin_nets"]; rh = B["base"]["Learned rhythm (as probabilities)"]; out["coins"] = []
for c in CO:
    pr = p.copy(); pr["BTC"] = price(c); s_ = m6.swing(pr); x = np.nanmean([CN[s][c] for s in sd], 0); j = max(i0, int(np.flatnonzero(np.isfinite(pr.BTC.values))[0]) + 60, int(np.flatnonzero(np.isfinite(x).all(1))[0]) + 1); RR = e.returns(pr, j, i1); f = np.c_[np.expm1(drift + s_[:, 0] * ((rh + np.where(np.isfinite(x), x, 1 / 7)) / 2 * B["values"]).sum(1)), ms]; a, b, h = fv(joint(f, 1, j), RR), fv(e.positions(f, j, i1, .5, "relative", 1), RR), fv(np.zeros(i1 - j, int), RR); out["coins"].append(dict(name=c, joint_fall=a[0], leading_fall=b[0], held_fall=h[0], joint=a[1] / h[1], leading=b[1] / h[1])); print(c, {k: round(v, 2) for k, v in out["coins"][-1].items() if k != "name"})
json.dump(out, open(HERE / "falls10.json", "w"), indent=1)
