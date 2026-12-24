import os, sys, json, types
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, concurrent.futures as cf
import models as M, engine as e
C = e.CFG; G = C["grid"]; TH = [("points", x) for x in G["threshold_points"]] + [("relative", .5)]; EV = G["decision_every_trading_days"]
def ix(p, d, side): return int(np.searchsorted(p.index.values, np.datetime64(d), side=side)) - (side == "right")
def pick(p, F, names, lag=1):
    """choice on 2016 to 2019, result since 2020; per model and for the best of all"""
    a0, a1 = ix(p, C["development"][0], "left"), ix(p, C["development"][1], "right"); i0, i1 = ix(p, C["start"], "left"), ix(p, C["end"], "right"); RD, RT = e.returns(p, a0, a1), e.returns(p, i0, i1)
    hb, hm = e.hold(p, i0, i1, "BTC", e.COST[0])[-1] - 1e5, e.hold(p, i0, i1, "MSCI", e.COST[1])[-1] - 1e5; bl = (hb + hm) / 2; o = {}; top = (-1,)
    for m in names:
        s = max(((e.wealth(e.positions(F[m], a0, a1, x, md, k), RD)[-1], md, x, k) for md, x in TH for k in EV), key=lambda z: z[0]); g = e.wealth(e.positions(F[m], i0, i1, s[2], s[1], s[3], lag=lag), RT)[-1] - 1e5
        o[m] = dict(final=g + 1e5, blend=(g - bl) / abs(bl), btc=(g - hb) / abs(hb), setting=s[1:]); 
        if s[0] > top[0]: top = (s[0], m)
    o["chosen"] = o[top[1]] | dict(model=top[1]); return o
M.JOBS = 1
NAMES = ["trend", "momentum", "cycle", "ridge", "forest", "boosting"]
def job(a):
    kind, k, drop = a; d = pd.read_pickle("full.pkl"); p, f = d["p"].copy(), d["f"].copy()
    if kind == "placebo":
        rng = np.random.default_rng(1000 + k); r = np.diff(np.log(p.BTC.values)); n = len(r); nb = -(-n // 63); s = rng.integers(0, n - 62, nb); r = np.concatenate([r[x:x + 63] for x in s])[:n]
        p["BTC"] = np.exp(np.r_[np.log(p.BTC.values[0]), np.log(p.BTC.values[0]) + np.cumsum(r)])
        M.fc = types.SimpleNamespace(Market=lambda c: types.SimpleNamespace(days=[str(x.date()) for x in p.index], volatility=lambda h, q: {"model": np.ones(len(p))}), fall_risk=lambda *q: ({"model": np.ones(len(p))},), FIRST_FIT=0)
        f = M.features(p, p.BTC, None)
    names = [m for m in NAMES if not (m == "cycle" and "sin" in drop)]
    M.MODELS = ["mean"] + names + ["average"]; f = f.drop(columns=[c for c in drop if c in f])
    if kind == "placebo":
        R0 = M.RandomForestRegressor; M.RandomForestRegressor = lambda n, **q: R0(60, **(q | dict(n_jobs=1)))
    F = M.forecasts(p, f, first=str((pd.Timestamp("2015-07-01") + pd.Timedelta(days=9 * k if kind == "seed" else 0)).date()), seed=C["seed"] + (100 * k if kind == "seed" else 0))
    return kind, k, drop, pick(p, F, names + ["average"])
if __name__ == "__main__":
    n = int(sys.argv[1]); V = {"all inputs": [], "without cycle": ["sin", "cos"], "without long-term trend": ["power"], "without both": ["sin", "cos", "power"]}
    jobs = [("variant", 0, v) for v in V.values()] + [("seed", k, []) for k in range(1, 9)] + [("seed", k, ["sin", "cos"]) for k in range(1, 9)] + [("placebo", k, []) for k in range(n)]
    out = []
    with cf.ProcessPoolExecutor(8) as ex:
        for r in ex.map(job, jobs):
            out.append(r); json.dump(out, open("robust.json", "w"), default=float)
            if r[0] != "placebo": print(r[0], r[1], r[2], {m: f"{x['final'] / 1e6:.2f}M {x['btc']:+.0%}" for m, x in r[3].items()}, r[3]["chosen"]["model"], flush=True)
    Z = [r[3] for r in out if r[0] == "placebo"]
    for m in NAMES + ["average", "chosen"]:
        b = np.array([z[m]["blend"] for z in Z]); t = np.array([z[m]["btc"] for z in Z]); print(f"placebo {m:10s} blend>=20% {np.mean(b >= .2):.0%} >=100% {np.mean(b >= 1):.0%} | btc>=20% {np.mean(t >= .2):.0%} >=100% {np.mean(t >= 1):.0%} >=276% {np.mean(t >= 2.76):.0%} >=689% {np.mean(t >= 6.89):.1%} | both>=100% {np.mean((b >= 1) & (t >= 1)):.0%}")
