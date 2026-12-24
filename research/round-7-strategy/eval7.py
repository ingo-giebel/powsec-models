import os, sys, json
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, m7, m6, models as M5, engine as e, run6 as r
from scipy.stats import spearmanr
from concurrent.futures import ProcessPoolExecutor
H = m7.HERE
def build(fin="full7.pkl", fz="z7.pkl", fn="net7.pkl"):
    D = pd.read_pickle(H / fin)["A"]; z = pd.read_pickle(H / fz); N = pd.read_pickle(H / fn); avg = pd.read_pickle(m6.HERE / "wave2.pkl")["avg"]; full = {}
    for c, (p, E, drift) in D.items():
        n = len(p); ms = avg["RISK"][:n, 1]; sg = m6.swing(p); base = np.full(n, np.nan); y, kn = M5.outcomes(p); i0, i1 = r.ix(p, "2020-01-02"), n - 1; Z = dict(z["Z"][c]); P = {}
        for t in range(300, n): base[t] = y[kn <= t, 1].mean()
        F = {k: np.c_[np.expm1(drift + sg[:, 0] * v), ms] for k, v in Z.items()}
        for (q, k), v in N.items():
            if q != c: continue
            if k == "MONEY NET": w = v[i0 - 1:i1 - 1].argmax(1); P[k] = w; continue
            F[k] = np.c_[np.expm1(drift + sg[:, 0] * v[:, 0]), np.expm1(base + sg[:, 1] * v[:, 3])]; Z[k] = v[:, 0]
        F["TOGETHER"] = np.c_[np.expm1(drift + sg[:, 0] * np.mean([Z["RELIABLE"], Z["NET keeps learning"], Z["RHYTHM"]], 0)), ms]
        for k, f in F.items(): P[k] = e.positions(f, i0, i1, .5, "relative", 1)
        full[c] = dict(p=p, P=P, F=F, Z=Z, i0=i0, i1=i1, late={k: [e.wealth(e.positions(f, i0, i1, .5, "relative", 1, lag=1 + x), e.returns(p, i0, i1))[-1] for x in range(6)] for k, f in F.items()})
    return full
if __name__ == "__main__":
    A = build(); pd.to_pickle(A, H / "eval7.pkl"); res = {}; PR = ["RELIABLE", "NET keeps learning"]
    for c, a in A.items():
        p, i0, i1 = a["p"], a["i0"], a["i1"]; R = e.returns(p, i0, i1); h = e.hold(p, i0, i1, "BTC", e.COST[0]); hm = e.hold(p, i0, i1, "MSCI", e.COST[1]); best = max(h[-1], hm[-1]); print(f"\n{c.upper()} hold {h[-1]:.0f} fall {(h / np.maximum.accumulate(h) - 1).min():.0%} | MSCI {hm[-1]:.0f}")
        with ProcessPoolExecutor(12) as ex: S = dict(zip(a["P"], ex.map(r._sh, [(q, R) for q in a["P"].values()])))
        mx = np.max(list(S.values()), 0); res[c] = {}
        for k, q in a["P"].items():
            w = e.wealth(q, R); st = e.stats(w, q); res[c][k] = st | dict(vs=(st["gain"] - (best - 1e5)) / abs(best - 1e5), factor=w[-1] / h[-1], luck=(1 + (S[k] >= w[-1]).sum()) / (1 + len(mx)), luck_max=(1 + (mx >= w[-1]).sum()) / (1 + len(mx)), late=a["late"].get(k), now="BMT"[q[-1]])
        for k, v in sorted(res[c].items(), key=lambda x: -x[1]["final"]): print(f"{k:24s}{v['final']:10.0f} vs best {v['vs']:+7.0%} fall {v['maxfall']:.0%} trades {v['trades']:3d} share {[round(x, 2) for x in v['share']]} luck {v['luck']:.3f} max {v['luck_max']:.2f} now {v['now']} late", v["late"] and [round(x / 1e6, 2) for x in v["late"]])
        print("PRIMARY Holm", dict(zip(PR, r.holm([res[c][k]["luck"] for k in PR]).round(3))))
    K = [k for k in res["btc"] if k in res["eth"] and k in res["ltc"]]; f = lambda c: [res[c][k]["factor"] for k in K]
    print("\nmodels that beat holding the coin:", {c: f"{sum(v['factor'] > 1 for v in res[c].values())} of {len(res[c])}" for c in res}); print("rank correlation of the models' lead over holding:", {f"{a}-{b}": round(float(spearmanr(f(a), f(b))[0]), 2) for a, b in (("btc", "eth"), ("btc", "ltc"), ("eth", "ltc"))})
    print("share of days with the same position:", {k: [round(float((A['btc']["P"][k] == A[c]["P"][k]).mean()), 2) for c in ("eth", "ltc")] for k in ("RELIABLE", "RHYTHM", "RATES", "ECONOMY 7", "OWN 7", "NET keeps learning", "TREES no calendar")})
    al = sorted(K, key=lambda k: -min(res[c][k]["factor"] for c in res)); print("best worst-case factor over the three coins:"); [print(f"  {k:24s}", [round(res[c][k]["factor"], 2) for c in res]) for k in al[:12]]
    json.dump(res, open(H / "results7.json", "w"), indent=1, default=float)
