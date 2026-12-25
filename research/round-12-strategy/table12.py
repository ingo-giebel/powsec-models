"""Round 12, exploratory, after the test: what the bred networks found, as a table for people. Share of weeks followed by a collapse, by the size of the swing and by the change of the correlation between industries (3 months against 1 year)."""
import sys; sys.argv = [sys.argv[0], "test"]
from run12 import *
from data12 import OWN, WIDE
def alive(best):
    """without connections that carry nothing: a unit counts only if an input reaches it and if it reaches the output"""
    E = [(i if i < 28 else f"h{i - 28}", "out" if j == 16 else f"h{j}", w) for i, j, w in best]
    while True:
        fed, use = {j for i, j, _ in E if i != j}, {i for i, j, _ in E if i != j}; K = [(i, j, w) for i, j, w in E if (isinstance(i, int) or i in fed) and (j == "out" or j in use)]
        if len(K) == len(E): return E
        E = K
def loop(E):
    """does the network contain a way from a unit back to itself, a memory?"""
    go = {}; [go.setdefault(i, set()).add(j) for i, j, _ in E if not isinstance(i, int)]
    def back(a, b, seen): return any(x == a or (x not in seen and back(a, x, seen | {x})) for x in go.get(b, ()))
    return any(back(a, a, {a}) for a in go)
if __name__ == "__main__":
    I = {**{k: v for k, v in json.load(open(HERE / "info12-val.json")).items()}, **json.load(open(HERE / "info12-test.json"))}; out = {}
    for nm, cuts in (("validation", range(1960, 1990, 5)), ("test", range(1990, 2030, 5))):
        G = [I[f"EVOLUTION|{c}|{r}"] for c in cuts for r in range(3)]; N_ = [alive(g["best"]) for g in G]; used = [{i for i, *_ in e if isinstance(i, int) and i < 27} for e in N_]; out[nm] = dict(networks=len(G), swing=sum(0 in u for u in used), change=sum(bool({18, 20} & u) for u in used), correlation=sum(bool({17, 19} & u) for u in used), far_from_high=sum(bool({5, 6, 15} & u) for u in used), connections=[min(map(len, N_)), max(map(len, N_))], neurons=[min(len({j for _, j, _ in e} - {"out"}) for e in N_), max(len({j for _, j, _ in e} - {"out"}) for e in N_)], with_memory=sum(map(loop, N_))); print(nm, out[nm])
    per = {"1928 to 1959": (1928, 1960), "1960 to 1989": (1960, 1990), "1990 to 2026": (1990, 2030)}; out["table"] = {}
    for nm, j in (("US market", [0]), ("World", [50]), ("49 industries", list(range(1, 50)))):
        for p, (a, b) in per.items():
            k = (YR >= a) & (YR < b); x, y = X[j][:, k], Y[j][:, k]; ok = np.isfinite(x).all(-1) & np.isfinite(y)
            if ok.sum() < 300: continue
            s, c, y = x[ok][:, 0], x[ok][:, 18], y[ok]; q = pd.qcut(s, 3, labels=False); d = c < np.median(c); t = [[float(y[(q == i) & (d == e)].mean()) for e in (False, True)] for i in range(3)]; m = [[int(((q == i) & (d == e)).sum()) for e in (False, True)] for i in range(3)]; out["table"][f"{nm}, {p}"] = dict(share=t, weeks=m, usual=float(y.mean())); print(f"{nm:14s}{p}", "usual", y.mean().round(3), "calm/middle/wild x (together, apart)", np.round(t, 2).tolist(), m)
    json.dump(out, open(HERE / "table12.json", "w"), indent=1)
