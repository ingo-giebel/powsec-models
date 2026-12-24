"""Checks named in PLAN.md, after the planned run: refit days and seeds, leave out groups and inputs, later trades, shuffled worlds."""
import os, sys, json
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, m6, engine as e, run6 as r
from concurrent.futures import ProcessPoolExecutor
KEY = ["LIQ", "RATES", "RISK", "GROWTH", "CHAIN", "ATTN", "PRICE", "CYCLE", "ECONOMY", "NO CALENDAR", "WITH CALENDAR", "SIGNS"]
def end(pos, p, i0, i1): return float(e.wealth(pos, e.returns(p, i0, i1))[-1])
def job(a):
    kind, k = a; d = pd.read_pickle(m6.HERE / "full.pkl"); p, F, sign, drift, f5 = d["p"].copy(), d["F"], d["sign"], d["drift"].copy(), d["f5"]; i0, i1 = r.ix(p, "2020-01-02"), len(p) - 1
    if kind == "refit":
        first = str((pd.Timestamp("2015-07-01") + pd.Timedelta(days=int(9 * k))).date()); P, *_ = r.all_positions(p, F, sign, drift, f5, first, m6.SEED + 100 * k, jobs=1); a0 = d["a0"]
        return a, {m: end(P[m][i0 - a0:], p, i0, i1) for m in P}
    if kind == "drop":
        F = F.drop(columns=[c for c in F if c == k or c.split(".")[0] == k]) if k else F
        if not any(c.startswith("MSCI") for c in F): return a, {}
        for g in m6.GROUPS:
            if not any(c.startswith(g + ".") for c in F): F[g + ".none"] = np.nan; sign = sign | {g + ".none": 0}
        fc, _ = m6.direction(p, F, sign, drift, "2015-07-01", heavy=False); o = {m: end(r.pos_forecast(v, i0, i1), p, i0, i1) for m, v in fc.items()}
        for tag, g in ((" no cal", m6.NOCAL), (" cal", m6.GROUPS)): o["MONEY" + tag] = end(r.pos_weight(m6.money_rule(p, F, "2015-07-01", g), i0, i1), p, i0, i1)
        return a, o
    if kind == "world":                                            # Bitcoin returns shuffled in blocks of 63 days inside 2011-2019 and inside 2020-2026: same money for holding, link to the inputs destroyed
        rng = np.random.default_rng(5000 + k); lr = np.diff(np.log(p.BTC.values)); q = lr.copy()
        for s, t in ((0, i0), (i0, len(lr))):
            b = [lr[x:min(x + 63, t)] for x in range(s, t, 63)]; q[s:t] = np.concatenate([b[j] for j in rng.permutation(len(b))])
        p["BTC"] = np.exp(np.r_[np.log(p.BTC.values[0]), np.log(p.BTC.values[0]) + np.cumsum(q)]); L = np.log(p.BTC); F = F.copy()
        for c, x in (("b_mom21", L - L.shift(21)), ("b_mom63", L - L.shift(63)), ("b_mom252", L - L.shift(252)), ("b_d200", L - L.rolling(200).mean()), ("b_high", L - L.rolling(252).max()), ("b_vol", np.log(L.diff().rolling(21).std())), ("power", F["PRICE.power"] * np.nan)): F["PRICE." + c] = x
        for c in F:
            if c.split(".")[0] in ("CHAIN", "ATTN"): F[c] = np.nan
        fc, _ = m6.direction(p, F, sign, drift, "2015-07-01", heavy=False); hb = float(e.hold(p, i0, i1, "BTC", e.COST[0])[-1])
        o = {m: end(r.pos_forecast(fc[m], i0, i1), p, i0, i1) for m in ("LIQ", "RATES", "RISK", "GROWTH", "PRICE", "CYCLE", "ECONOMY", "NO CALENDAR", "WITH CALENDAR")}
        for tag, g in ((" no cal", m6.NOCAL), (" cal", m6.GROUPS)): o["MONEY" + tag] = end(r.pos_weight(m6.money_rule(p, F, "2015-07-01", g), i0, i1), p, i0, i1)
        return a, o | {"hold": hb}
if __name__ == "__main__":
    F = pd.read_pickle(m6.HERE / "full.pkl")["F"]; J = [("refit", k) for k in range(1, 9)] + [("drop", g) for g in m6.GROUPS] + [("drop", c) for c in F if c.split(".")[0] not in ("MSCI",)] + [("world", k) for k in range(int(sys.argv[1]))]
    with ProcessPoolExecutor(12) as ex: out = list(ex.map(job, J))
    json.dump(out, open(m6.HERE / "robust6.json", "w")); full = json.load(open(m6.HERE / "results6.json"))["results"]; gb = 579308
    A = pd.DataFrame([o for (k, _), o in out if k == "refit"]); A.loc["plan"] = {m: full[m]["final"] for m in A}
    print("NINE REFIT DAYS AND SEEDS, million USD"); print((A / 1e6).describe().T[["min", "50%", "max"]].round(2).assign(plan=(A.loc["plan"] / 1e6).round(2), above_btc=(A > 679308).sum(), double_btc=(A - 1e5 > 2 * gb).sum()).sort_values("50%", ascending=False).to_string())
    print("LEAVE ONE GROUP OUT"); print(pd.DataFrame({k: {m: round(o[m] / 1e6, 2) for m in ("ECONOMY", "NO CALENDAR", "WITH CALENDAR", "SIGNS", "MONEY no cal", "MONEY cal")} for (z, k), o in out if z == "drop" and "." not in k}).T.to_string())
    print("LEAVE ONE INPUT OUT, own group / NO CALENDAR / MONEY no cal"); [print(f"{k:18s} {o[k.split('.')[0]] / 1e6:5.2f} {o['NO CALENDAR'] / 1e6:5.2f} {o['MONEY no cal'] / 1e6:5.2f}") for (z, k), o in out if z == "drop" and "." in k]
    Wd = pd.DataFrame([o for (z, _), o in out if z == "world"])
    if len(Wd):
        print("WORLDS", len(Wd), "hold", round(Wd.hold.min()), round(Wd.hold.max())); mx = Wd.drop(columns="hold").max(axis=1)
        for m in Wd.drop(columns="hold"): print(f"{m:15s} real {full[m]['final'] / 1e6:5.2f}  world median {Wd[m].median() / 1e6:5.2f}  share of worlds as good {(1 + (Wd[m] >= full[m]['final']).sum()) / (1 + len(Wd)):.3f}  above holding by 20% {np.mean(Wd[m] - 1e5 >= 1.2 * (Wd.hold - 1e5)):.0%} by 100% {np.mean(Wd[m] - 1e5 >= 2 * (Wd.hold - 1e5)):.0%}")
        print("best of 11 in a world: median %.2f, 95%% %.2f" % (mx.median() / 1e6, mx.quantile(.95) / 1e6)); real = np.mean([full[m]["final"] for m in Wd.drop(columns="hold")]); av = Wd.drop(columns="hold").mean(axis=1); print("mean of the 11 models: real %.2f, worlds median %.2f, share as good %.3f" % (real / 1e6, av.median() / 1e6, (1 + (av >= real).sum()) / (1 + len(Wd))))
