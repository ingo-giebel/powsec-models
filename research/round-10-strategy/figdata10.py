"""Data for the figures of the paper and the table of the daily calls of the joint model."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from joint10 import *
D = pd.read_pickle(HERE / "joint10.pkl")["P"]; day = CAL[i0:i1 + 1]; c = json.load(open(R9 / "curves9.json")); pick = [int(np.searchsorted(day.values, np.datetime64(d))) for d in c["dates"]]; w = {k: e.wealth(D[k], R) for k in (J, L, S)}
for k in (J, S): c["values"][k] = [round(float(w[k][i])) for i in pick]; c["final"][k] = round(float(w[k][-1]))
json.dump(c, open(HERE / "curves10.json", "w"), indent=1)
def parts(q): ch = np.r_[np.flatnonzero(np.r_[True, np.diff(q) != 0]), len(q)]; return [[str(day[a].date()), str(day[b].date()), "BMT"[q[a]]] for a, b in zip(ch, ch[1:])]
v = json.load(open(HERE / "joint10.json"))["value"][J]; x = np.log2(chimps(max(v["changes"], 1), np.random.default_rng(3000)) / HOLD)
json.dump(dict(dates=c["dates"], price=[round(float(p.BTC.values[i0 + i])) for i in pick], held={k: parts(D[k]) for k in (L, S, J)}, fall={k: [round(100 * float((w[k] / np.maximum.accumulate(w[k]) - 1)[i]), 1) for i in pick] for k in (J, L)}, chimpanzees=dict(strategy=v["doublings_vs_bitcoin"], low=float(np.quantile(x, .05)), median=float(np.median(x)), high=float(np.quantile(x, .95)), beats=v["beats_chimps"])), open(HERE / "timeline10.json", "w"), indent=1)
T = np.arange(i0, i1); g = {}
for k in (L, S, J): g[k + " | asset"] = np.array(list("BMT"))[D[k]]; g[k + " | bits"] = np.round(np.diff(np.log2(w[k])) - np.log2(1 + R[:, 0]), 5)
pd.DataFrame({"held_from_close_of": [str(CAL[a].date()) for a in T], "bitcoin_next_day_pct": (100 * R[:, 0]).round(3), "shares_next_day_pct": (100 * R[:, 1]).round(3)} | g).to_csv(HERE / "calls10.csv", index=False)
print({k: len(parts(D[k])) for k in (L, S, J)}, c["final"])
