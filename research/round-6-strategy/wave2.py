import os, sys, json
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import numpy as np, pandas as pd, m6, engine as e, run6 as r, models as M5
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import spearmanr
H = m6.HERE
def refit(k):
    d = pd.read_pickle(H / "full.pkl"); first = str((pd.Timestamp("2015-07-01") + pd.Timedelta(days=9 * k)).date()); P, fc, W, *_ = r.all_positions(d["p"], d["F"], d["sign"], d["drift"], d["f5"], first, m6.SEED + 100 * k, jobs=1); return fc, W
if __name__ == "__main__":
    f = H / "bags.pkl"
    if not f.exists():
        with ProcessPoolExecutor(9) as ex: pd.to_pickle(list(ex.map(refit, range(9))), f)
    B = pd.read_pickle(f); d = pd.read_pickle(H / "full.pkl"); p, a0, i1 = d["p"], d["a0"], d["i1"]; i0 = r.ix(p, "2020-01-02"); o = i0 - a0; sg = m6.swing(p); drift = d["drift"]; n = len(p); y, known = M5.outcomes(p)
    lz = lambda fc: (np.log1p(fc[:, 0]) - drift) / sg[:, 0]
    avg = {k: np.mean([b[0][k] for b in B], 0) for k in B[0][0]}; w = {k: np.nanmean([b[1][k] for b in B], 0) for k in B[0][1]}; ms = avg["RISK"][:, 1]; z = {k: lz(avg[k]) for k in avg}
    V = np.clip((y[:, 0] - drift) / sg[:, 0], -3, 3); s0 = r.ix(p, "2015-10-01")
    def scaled(q):
        out = np.array(q); 
        for t in range(s0, n):
            k = np.flatnonzero((known <= t) & (np.arange(n) >= s0) & np.isfinite(q)); pr = 250 * np.nanvar(q[s0:t + 1]) + 1e-9; out[t] = q[t] * (np.clip((q[k] @ V[k] + pr) / (q[k] @ q[k] + pr), 0, 5) if len(k) else 1)
        return out
    fr = lambda q: np.c_[np.expm1(drift + sg[:, 0] * q), ms]; pf = lambda q, every=1: e.positions(q, a0, i1, .5, "relative", every); own = np.mean([z["CHAIN"], z["ATTN"], z["PRICE"]], 0); P = {}
    for k in ("RISK", "CYCLE", "PLUS ridge", "NO CALENDAR", "WITH CALENDAR", "BOOSTING cal"): P["BAG " + k] = pf(avg[k])
    for k in w: P["BAG " + k] = r.pos_weight(w[k], a0, i1)
    for k in ("ECONOMY", "NO CALENDAR", "WITH CALENDAR"): P["SCALED " + k] = pf(fr(scaled(z[k])))
    P["ALARMS risk+calendar"] = pf(fr(np.minimum(z["RISK"], z["CYCLE"]))); P["ALARMS economy+own (no cal)"] = pf(fr(np.minimum(scaled(z["ECONOMY"]), scaled(own))))
    m = np.stack([P["BAG " + k] for k in ("RISK", "CYCLE", "PLUS ridge")]); P["MAJORITY"] = np.array([np.bincount(c, minlength=3).argmax() if np.bincount(c, minlength=3).max() > 1 else 1 for c in m.T])
    for k in ("RISK", "PLUS ridge"): P["SLOW " + k] = pf(avg[k], 5)
    R = e.returns(p, i0, i1); RD = e.returns(p, a0, i0 - 1); allP = d["P"] | P
    with ProcessPoolExecutor(10) as ex: S = dict(zip(allP, ex.map(r._sh, [(allP[k][o:], R) for k in allP])))
    mx = np.max(list(S.values()), 0); gb = e.hold(p, i0, i1, "BTC", e.COST[0])[-1] - 1e5; res = {}
    coins = {}
    for c in ("eth", "ltc", "xrp"):
        q = np.load(m6.PSM / f"round4/shared-data/{c}-1h.npz"); s = pd.Series(q["close"], pd.to_datetime(q["ts"], unit="s", utc=True)); at = (p.index[i0:] + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC") - pd.Timedelta(hours=1); v = s[~s.index.duplicated()].sort_index().reindex(at, method="ffill").values; coins[c] = v[1:] / v[:-1] - 1; print(c, "hold", round(1e5 * v[-1] / v[0]), "last bar", s.index[-1])
    for k in allP:
        q = allP[k]; ww = e.wealth(q[o:], R); late = [e.wealth(q[o - x:len(q) - x], R)[-1] for x in range(6)]; st = e.stats(ww, q[o:]); res[k] = st | dict(vs=(ww[-1] - 1e5 - gb) / gb, luck=(1 + (S[k] >= ww[-1]).sum()) / (1 + len(mx)), luck_max=(1 + (mx >= ww[-1]).sum()) / (1 + len(mx)), dev=e.wealth(q[:o - 1], RD)[-1], late=late, mean_late=float(np.mean(late)))
        for c, x in coins.items(): RR = R.copy(); RR[:, 0] = x; res[k][c] = e.wealth(q[o:], RR)[-1] / (1e5 * (1 - e.COST[0]) * np.prod(1 + x))
    print(f"{'model':30s}{'final':>9s} {'vs BTC':>7s} fall trades luck  max | delays 0..5, million        mean |  dev    | eth  ltc  xrp (factor against holding)")
    for k, v in sorted(res.items(), key=lambda x: -x[1]["mean_late"]): print(f"{k:30s}{v['final']:9.0f} {v['vs']:+7.0%} {v['maxfall']:.0%} {v['trades']:4d} {v['luck']:.3f} {v['luck_max']:.2f} |", " ".join(f"{x / 1e6:4.2f}" for x in v["late"]), f"{v['mean_late'] / 1e6:5.2f} | {v['dev'] / 1e6:5.2f} |", " ".join(f"{v[c]:4.1f}" for c in coins))
    a = np.array([[v["dev"], v["final"], v["mean_late"]] for v in res.values()]); f1 = [k for k in d["P"]]; b = np.array([[res[k]["dev"], res[k]["final"], res[k]["mean_late"]] for k in f1]); print("rank correlation money 2016-2019 against since 2020: first wave", spearmanr(b[:, 0], b[:, 1])[:], "with delays", spearmanr(b[:, 0], b[:, 2])[0]); print("best of 2016-2019 in wave 1:", max(f1, key=lambda k: res[k]["dev"]))
    print("thresholds (relative) 0.25 / 0.5 / 1.0 and decision every 1 / 5 / 21 days:"); [print(k, [[round(e.wealth(e.positions(avg[k], a0, i1, th, "relative", ev)[o:], R)[-1] / 1e6, 2) for th in (0, .25, .5, 1.)] for ev in (1, 5, 21)]) for k in ("RISK", "CYCLE", "PLUS ridge", "NO CALENDAR", "WITH CALENDAR", "BOOSTING cal")]
    pd.to_pickle(dict(P=allP, avg=avg, w=w, index=p.index[a0:i1]), H / "wave2.pkl"); json.dump(res, open(H / "wave2.json", "w"), default=float, indent=1)
