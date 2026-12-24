"""Fairer opponent for the leading model: the learned rhythm alone, turned into class probabilities in the same way. Run after eval9.py."""
import json, sys
from pathlib import Path
R9 = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R9 / "code"))
from eval9 import *
if __name__ == "__main__":
    B = build(); f = fore(B, B["base"]["Learned rhythm (as probabilities)"]); q = pos(f); l = later(f); N = json.load(open(R9 / "eval9.json")); runs = N["new"]["Rhythm + bubble network"]["runs_mean_later"]
    a = pd.read_pickle(R9 / "eval9.pkl")["P"]["Rhythm + bubble network"]; T = len(a); d = np.log2(money(a)) - np.log2(money(q)); g = np.array([np.log2(money(np.roll(a, o))) - np.log2(money(np.roll(q, o))) for o in range(21, T - 20)])
    ch = np.flatnonzero(np.r_[True, np.diff(q) != 0]); print("rhythm as probabilities: end values with trades 0 to 5 days late", [round(x) for x in l], "mean", round(float(np.mean(l)))); print("its calls", [(str(CAL[i0 + c].date()), "BMT"[q[c]]) for c in ch])
    print("leading model: means of the nine runs", [round(x) for x in runs], "better than this rhythm", sum(x > np.mean(l) for x in runs)); print("leading model against it: doublings", round(float(d), 3), "days that differ", int((a != q).sum()), "p of the gain, both moved together", round(pval(g, d), 4))
