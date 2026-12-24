import os, sys, json
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, m7, m6, models as M5, engine as e, run6 as r, eval7, ind7
from concurrent.futures import ProcessPoolExecutor
H = m7.HERE; CO = ("btc", "eth", "ltc"); gm = lambda x: float(np.exp(np.mean(np.log(x))))
def forecasts(fin, fz, fn, fb):
    A = eval7.build(fin, fz, fn); W = pd.read_pickle(H / fb); D = pd.read_pickle(H / fin)["A"]; avg = pd.read_pickle(m6.HERE / "wave2.pkl")["avg"]; X = {}
    g = {(a[1], a[2]): v for a, v in W if a[1] != "net"}
    for c in CO:
        p, E, drift = D[c]; n = len(p); sg = m6.swing(p); ms = avg["RISK"][:n, 1]; Z = A[c]["Z"]; rb = Z["RHYTHM" if c == "btc" else "RHYTHM of Bitcoin"]; rel, dol = g["rel", c][0], g["dollar", c]; com = np.mean([Z[k] for k in ("NET frozen", "NET keeps learning", "NET similar times", "NET from scratch")], 0)
        q = {"RELIABLE ALL COINS": rel, "DOLLAR": dol, "RHYTHM B + RELIABLE ALL": (rb + rel) / 2, "RHYTHM B + DOLLAR": (rb + dol) / 2, "EITHER ALARM": np.minimum(rb, dol), "NET COMMITTEE": com, "RHYTHM B + NET COMMITTEE": (rb + com) / 2, "TREES THREE COINS": np.mean([g["pool", k][c] for k in range(9)], 0)}
        A[c]["FB"] = {k: np.c_[np.expm1(drift + sg[:, 0] * v), ms] for k, v in q.items()}
    return A, W, D
def ends(a, f): R = e.returns(a["p"], a["i0"], a["i1"]); return [e.wealth(e.positions(f, a["i0"], a["i1"], .5, "relative", 1, lag=1 + x), R)[-1] for x in range(6)]
def chance3(D, s):
    n = None; ok = None
    for c in CO:
        p, E, _ = D[c]; E = E[[x for x in E if not x.startswith("MSCI.")]]; v, known = ind7.outcome(p); q = np.full(len(v), np.nan); w = np.roll(v, s) if s else v; o = ind7.reliable(ind7.table(p, E, w, known)); ok = o if ok is None else ok & o
    return int(ok.sum()), [x for x, y in zip(E.columns, ok) if y]
def ch(a): return chance3(pd.read_pickle(H / "full7.pkl")["A"], a)
if __name__ == "__main__":
    A, W, D = forecasts("full7.pkl", "z7.pkl", "net7.pkl", "waveb.pkl"); B, _, _ = forecasts("cut7.pkl", "z7cut.pkl", "net7cut.pkl", "wavebcut.pkl")
    bad = {}; m = 0
    for c in CO:
        a, b = A[c], B[c]; k = b["i1"] - b["i0"]
        for n, q in b["P"].items(): m += 1; d = int((a["P"][n][:k] != q).sum()); d and bad.update({(c, n): d})
        for n, f in b["FB"].items(): m += 1; d = int((e.positions(a["FB"][n], a["i0"], a["i0"] + k, .5, "relative", 1) != e.positions(f, b["i0"], b["i1"], .5, "relative", 1)).sum()); d and bad.update({(c, n): d})
    print(f"files end on 2022-12-30: {m} position series compared, different days:", bad or "none")
    res7 = json.load(open(H / "results7.json")); out = {}; score = {}
    for c in CO:
        a = A[c]; R = e.returns(a["p"], a["i0"], a["i1"]); h = e.hold(a["p"], a["i0"], a["i1"], "BTC", e.COST[0])[-1]; a["hold"] = h
        P = {k: e.positions(f, a["i0"], a["i1"], .5, "relative", 1) for k, f in a["FB"].items()}
        with ProcessPoolExecutor(12) as ex: S = dict(zip(P, ex.map(r._sh, [(q, R) for q in P.values()])))
        print(f"\n{c.upper()} hold {h:.0f}")
        for k, q in P.items():
            w = e.wealth(q, R); st = e.stats(w, q); l = ends(a, a["FB"][k]); out.setdefault(k, {})[c] = dict(final=w[-1], luck=(1 + (S[k] >= w[-1]).sum()) / (1 + len(S[k])), late=l, trades=st["trades"], fall=st["maxfall"], now="BMT"[q[-1]]); print(f"{k:26s}{w[-1]:10.0f} x{w[-1] / h:4.1f} fall {st['maxfall']:.0%} trades {st['trades']:3d} luck {out[k][c]['luck']:.3f} now {'BMT'[q[-1]]} late {[round(x / 1e6, 2) for x in l]}")
        for k, f in (a["F"] | a["FB"]).items(): score.setdefault(k if k != "RHYTHM of Bitcoin" else "RHYTHM B", {})[c] = gm([x / h for x in ends(a, f)])
        if c == "btc":
            score.setdefault("RHYTHM B", {})[c] = score["RHYTHM"][c]; w2 = pd.read_pickle(m6.HERE / "wave2.pkl")["avg"]
            for k in ("BOOSTING cal", "RISK"): score[f"round 6 {k}"] = {c: gm([x / h for x in ends(a, w2[k])])}
    print("\nSCORE: lead over holding, geometric mean over trades 0 to 5 days late; last column over the three coins"); T = pd.DataFrame(score).T; T["all"] = np.exp(np.log(T).mean(axis=1, skipna=False)); print(T.sort_values("all", ascending=False).round(2).to_string())
    print("\nNETWORKS, nine runs each (first run + eight): end value today's rule, factor against holding; median [min, max] and geometric mean incl. delays"); N = pd.read_pickle(H / "net7.pkl"); fz = {}
    for n in ("NET frozen", "NET keeps learning", "NET similar times", "NET from scratch"):
        for c in CO:
            a = A[c]; p, E, drift = D[c]; sg = m6.swing(p); base = np.full(len(p), np.nan); y, kn = M5.outcomes(p)
            for t in range(300, len(p)): base[t] = y[kn <= t, 1].mean()
            f = [ends(a, np.c_[np.expm1(drift + sg[:, 0] * v[:, 0]), np.expm1(base + sg[:, 1] * v[:, 3])]) for v in [N[c, n]] + [v for (_, kind, x), v in W if kind == "net" and x[0] == c and x[1] == n]]; q = [x[0] / a["hold"] for x in f]; fz[n, c] = [gm([z / a["hold"] for z in x]) for x in f]; print(f"{n:20s} {c} {np.median(q):5.2f} [{min(q):.2f}, {max(q):.2f}]  above holding {sum(x > 1 for x in q)} of {len(q)} | with delays {gm(fz[n, c]):.2f}")
    print("keeps learning against frozen, better in", {c: f"{sum(a > b for a, b in zip(fz['NET keeps learning', c], fz['NET frozen', c]))} of 9" for c in CO})
    real = chance3(D, 0); fin = len(D["btc"][0])
    with ProcessPoolExecutor(12) as ex: q = np.array([x[0] for x in ex.map(ch, list(np.random.default_rng(11).integers(250, fin - 250, 300)))])
    print("\nreliable for all three coins:", real, "| by chance on average", q.mean().round(2), "| share of shifts with as many", (1 + (q >= real[0]).sum()) / 301)
    kept = {str(x[0][2]): x[1][1] for x in W if x[0][1] == "rel"}; print("inputs in RELIABLE ALL COINS (Bitcoin), last refit:", list(kept["btc"].items())[-1]); from collections import Counter; k = kept["btc"]; print("how often kept since 2020:", Counter(i for d, v in k.items() if d >= "2020" for i in v).most_common(14), "of", sum(d >= "2020" for d in k))
    json.dump(dict(waveb=out, score=score), open(H / "resultsb.json", "w"), indent=1, default=float); pd.to_pickle(A, H / "evalb.pkl")
