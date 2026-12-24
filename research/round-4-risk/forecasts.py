"""All forecasts of the lane from raw inputs, in at most four processes."""
import os
for k in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k, "1")
import multiprocessing as mp, time, warnings
import numpy as np
import models as m, inputs, forecast as fc
RAW = None; HAR = ("HAR-RV", "HAR up/down", "HAR jumps", "HARQ")
SWING = (*HAR, "GARCH", "GJR", "Realized GARCH", "HAR two regimes", "Average")

def btc(): return m.Prices(RAW["days"], RAW["daily"], RAW["m5"])

def job(name):
    warnings.filterwarnings("ignore"); t = time.time(); kind, *arg = name.split(":"); P = btc() if kind not in ("coin", "net") else None; y = {}
    if kind == "har":
        for h in (1, 7): y["S", h, arg[0]] = m.har(P, h, m.har_inputs(P)[arg[0]])
    if kind == "regime":
        o, y["info", "regimes"] = m.regimes(P)
        for h in (1, 7): y["S", h, "HAR two regimes"] = o[h]
    if kind in ("garch", "gjr"):
        o, V, risk, y["info", kind] = m.garch(P, kind == "gjr", 731, kind == "gjr", kind == "gjr")
        for h in (1, 7): y["raw", h, "GJR" if kind == "gjr" else "GARCH"] = o[h]
        if kind == "gjr":
            y["F7", "Paths, GJR"] = risk
            for (k, c), v in V.items(): y["V", "btc", k, c] = v
    if kind == "rgarch":
        o, y["info", "rgarch"] = m.realized_garch(P, 731)
        for h in (1, 7): y["raw", h, "Realized GARCH"] = o[h]
    if kind == "limits":
        L, _ = m.limit_rules(P, 0)
        for k in L: y |= {("V", "btc", k, c): v for c, v in L[k].items()}
        for h in (1, 7):
            y |= {("S", h, k): v for k, v in m.swing_rules(P, h).items()}; y["S", h, "present model"], pub = m.present_swing(P, h)
            y["info", "same_rules", h] = float(max(np.nanmax(np.abs(np.r_[np.full(P.s, np.nan), v] / y["S", h, k.replace("all days", "all days")] - 1)) for k, v in pub.items() if k != "model"))
        pub = fc.price_range(P.close[P.s:], y["S", 1, "present model"][P.s:], P.wd[P.s:], range(250, P.n - P.s))
        y["info", "same_range"] = {k: float(np.nanmax(np.abs(v[:, 0] - y["V", "btc", "V5", "present model" if k == "model" else k][P.s:, 0]))) for k, v in pub.items()}
    if kind == "caviar":
        y["V", "btc", arg[0], "CAViaR"], y["info", name] = m.caviar(P, m.ALPHAS[arg[0]], 731)
    if kind == "fall":
        out, event = fc.fall_risk(P.long, range(500, P.n), 1); y |= {("F7", "present model" if k == "model" else k): v for k, v in out.items()}; y["event", "F7"] = event
        y["F7", "Self-exciting"], y["info", "self"] = m.self_exciting(P, event); y["F7", "Boosting"] = m.boosting(P, event)
    if kind == "coin":
        c = arg[0]; d, o = inputs.bars(RAW["coins"][c], 24); P = m.Prices(d, o); y["coin", c] = dict(days=d, ret=P.ret, big=[(a, float(v)) for a, v in zip(d, P.var) if v > .1])
        L, _ = m.limit_rules(P, 400); _, V, _, _ = m.garch(P, True, 400, True)
        for k in L: y |= {("V", c, k, q): v for q, v in L[k].items()}; y["V", c, k, "CAViaR"], _ = m.caviar(P, m.ALPHAS[k], 400)
        for (k, q), v in V.items(): y["V", c, k, q] = v
    if kind == "net":
        C = m.Chain(RAW["blocks"], RAW["adj"], RAW["anchor"])
        if arg[0] == "D5": y["D5"] = m.drop_table(C, min(k for k, v in C.epochs.items() if v[1] >= fc.seconds("2015-01-01")))
        else:
            out, event, y["info", "slow"] = m.slow_days(C, C.days.index("2014-06-01") if "2014-06-01" in C.days else 500); y |= {("B7", k): v for k, v in out.items()}; y["event", "B7"] = event; y["B7", "days"] = C.days
            y["info", "chance"] = m.chance_only()
    print(f"  {name} {time.time() - t:.0f}s", flush=True); return y

def everything(raw, workers=4):
    global RAW; RAW = raw
    jobs = ["net:B7", "gjr", "rgarch", *(f"coin:{c}" for c in raw["coins"]), "regime", "garch", "caviar:V5", "caviar:V1", "fall", "limits", *(f"har:{k}" for k in HAR), "net:D5"]
    out = {}
    with mp.get_context("fork").Pool(workers) as pool:
        for y in pool.imap_unordered(job, jobs): out |= y
    P = btc()
    for h in (1, 7):
        yv = fc.later_mean(P.var, h)
        for k in ("GARCH", "GJR", "Realized GARCH"): out["S", h, k] = m.rescale(out["raw", h, k], yv, h, P.s, P.nextkind if h == 1 else None)
        out["S", h, "Average"] = np.exp(np.mean([np.log(out["S", h, k]) for k in SWING[:-1]], 0))
        for k in SWING: out["F7", "swing", h, k] = m.fall_from_swing(P, out["S", h, k]) if h == 7 else None
    out["prices"] = P; return out
