"""Round 11, part A: is the smaller largest fall more than the effect of being out of the market? The same calls at other times."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "round10/code")]
from joint10 import *
H11 = Path(__file__).resolve().parents[1]; D = pd.read_pickle(HERE / "joint10.pkl")["P"]; LR = np.log1p(R); T = len(R); C2 = np.log1p(-e.COST)
def path(q): ch = np.r_[True, q[1:] != q[:-1]]; c = np.where(ch, C2[q], 0); c[1:] += np.where(ch[1:], C2[q[:-1]], 0); return np.r_[0, np.cumsum(LR[np.arange(T), q] + c)]
def worst(w): d = w - np.maximum.accumulate(w); m = w[21:] - w[:-21]; k = max(1, int(.05 * len(m))); return dict(largest_fall=float(np.expm1(d.min())), mean_depth=float(np.expm1(d).mean()), worst_months=float(np.expm1(np.sort(m)[:k]).mean()), end=float(1e5 * np.exp(w[-1])))
out = {}
for k in (J, L, S):
    q = D[k]; a = worst(path(q)); b = [worst(path(np.roll(q, o))) for o in range(21, T - 20)]; o = {x: dict(own=a[x], median_at_other_times=float(np.median([z[x] for z in b])), p=float((1 + sum(z[x] >= a[x] - 1e-12 for z in b)) / (1 + len(b)))) for x in a}; share = [(q == i).mean() for i in range(3)]; w = np.log1p((np.expm1(LR) * share).sum(1)); o["constant shares"] = worst(np.r_[0, np.cumsum(w)]); out[k] = o; print(k, "in bitcoin", round(share[0], 2)); [print("   ", x, {i: round(j, 4) for i, j in o[x].items()}) for x in o]
out["Bitcoin held"] = worst(path(np.zeros(T, int))); print(out["Bitcoin held"]); json.dump(out, open(H11 / "claim11.json", "w"), indent=1)
