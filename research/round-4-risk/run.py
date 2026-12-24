"""python run.py sim|real|record|leak-sim|leak-real [seed]"""
import sys, json, pickle, time, warnings
import numpy as np, pandas as pd
import inputs, forecasts, evaluate
from pathlib import Path
warnings.filterwarnings("ignore"); OUT = Path(__file__).resolve().parents[1]
def clean(x):
    if isinstance(x, dict): return {(k if isinstance(k, str) else " ".join(map(str, k)) if isinstance(k, tuple) else str(k)): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)): return [clean(v) for v in x]
    if isinstance(x, (np.floating, float)): return None if not np.isfinite(x) else float(f"{x:.6g}")
    return int(x) if isinstance(x, (np.integer, np.bool_)) and not isinstance(x, np.bool_) else bool(x) if isinstance(x, np.bool_) else x
def flat(F):
    """name -> (days, array) of every forecast series"""
    P = F["prices"]; o = {}
    for k, v in F.items():
        if k[0] in ("S", "raw", "V", "B7", "F7") and isinstance(v, np.ndarray): o[k] = (F["B7", "days"] if k[0] == "B7" else P.days if k[0] != "V" or k[1] == "btc" else F["coin", k[1]]["days"], v)
    T = F["D5"]
    for c in ("Published distribution", "Past surprises", "past frequency", "last 26 epochs", "pace, yes/no", "pace with chance"): o["D5", c] = (T["day"].tolist(), T[c].to_numpy())
    return o
def summary(R):
    for t, q in R["verdicts"].items():
        r = R[t]; print(f"\n{t}: {q['verdict']}  chosen {q['candidate']}  p better {q['p_better']:.4g} (Holm {q['holm_better']:.3g})  p useful {q['p_useful']:.4g} (Holm {q['holm_useful']:.3g})  n {r['n']} dropped {r['dropped']}  best rule {r['best_rule']}")
        for k, c in r["candidates"].items(): print(f"   {'*' if k == q['candidate'] else ' '}{k:26s} rule " + " ".join(f"{p} {c['gain_rule'][p]:+6.1f}" for p in ("dev", "A", "B", "AB")) + "  present " + " ".join(f"{p} {c['gain_present'][p]:+6.1f}" for p in ("dev", "A", "B", "AB")) + f"  p_r {c['p_rules']:.3g} p_p {c['p_present']:.3g} det {c['detectable_rule'][0]:.1f}/{c['detectable_present'][0]:.1f}")
        if "six_coins" in r:
            for k, c in r["six_coins"]["candidates"].items(): print(f"    six coins {k:24s} rule " + " ".join(f"{p} {c['gain_rule'][p]:+6.1f}" for p in "AB") + "  present " + " ".join(f"{p} {c['gain_present'][p]:+6.1f}" for p in "AB") + f"  p_r {c['p_rules']:.3g} p_p {c['p_present']:.3g}")
def leak(raw, days):
    full = flat(forecasts.everything(raw)); res = {}
    for d in days:
        cut = flat(forecasts.everything(inputs.corrupt(raw, d))); worst, n, moved, bad = 0., 0, 0, []
        for k, (dd, v) in cut.items():
            D0, V0 = full[k]; a = np.array([x <= d for x in dd]); b = np.array([x <= d for x in D0]); x, y = np.asarray(v, float)[a], np.asarray(V0, float)[b]; assert x.shape == y.shape, (k, x.shape, y.shape)
            same = (x == y) | (np.isnan(x) & np.isnan(y)); n += x.size
            if not same.all(): rel = np.nanmax(np.abs(x - y) / np.maximum(np.abs(y), 1e-12)); worst = max(worst, rel); bad.append([str(k), float(rel), int((~same).sum())])
            a2 = np.array([x > d for x in dd]); moved += int(np.isfinite(np.asarray(v, float)[a2]).sum())
        res[d] = dict(series=len(cut), compared=n, not_identical=bad, largest_relative_difference=float(worst), later_values_present=moved); print(d, json.dumps(res[d])[:1500], flush=True)
    return res
if __name__ == "__main__":
    mode, t = sys.argv[1], time.time(); seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    raw = inputs.simulated(seed) if "sim" in mode else inputs.real(2.75 if mode == "record" else None); print("inputs", f"{time.time() - t:.0f}s", flush=True)
    if mode.startswith("leak"): (OUT / f"{mode}.json").write_text(json.dumps(leak(raw, ("2019-03-15", "2021-06-30", "2024-08-04")), indent=1)); sys.exit()
    name = {"sim": f"simulated-{seed}", "real": "results", "record": "results-without-record"}[mode]; target = OUT / f"{name}.json"
    if mode == "real" and target.exists(): sys.exit("results.json exists: the deciding run is over")
    F = forecasts.everything(raw); P = F["prices"]; pickle.dump({k: v for k, v in F.items() if k != "prices"}, open(OUT / "data" / f"{name}.pkl", "wb"))
    d5, o5 = inputs.bars(raw["m5"], 288); o1 = raw["daily"][[raw["days"].index(d) for d in d5]]; dev = np.abs(o5 / o1 - 1)
    R = evaluate.everything(F); R["data"] = dict(days=[P.days[0], P.days[-1], P.n], daily_vs_5min=dict(days=len(d5), days_differing_more_than_1e_6=int((dev.max(1) > 1e-6).sum()), largest=float(dev.max())), variance_above_0_1=[(d, float(v)) for d, v in zip(P.days, P.var) if v > .1], coins_variance_above_0_1={k[1]: v["big"] for k, v in F.items() if k[0] == "coin"}, floor_days_since_2015=int((P.var[P.s:] <= 1e-7).sum())); R["fits"] = {" ".join(map(str, k[1:])): v for k, v in F.items() if k[0] == "info"}
    target.write_text(json.dumps(clean(R), indent=1)); summary(R); print(f"\ntotal {time.time() - t:.0f}s")
