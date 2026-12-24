"""Look-ahead proof by corrupted future data, for every input path.
usage: leak.py sim|real [--fast]
1. Arrays: every input file is rebuilt after all values later than a day were replaced by
   nonsense. Every input array, level, anchor and statistical forecast up to the day must be
   identical bit by bit, for all coins (Bitcoin, Bitstamp coins, pooled Binance coins) and
   for the implied-volatility series. Outcomes must be identical where they are complete.
   Negative controls: values after the day must differ, and so must incomplete outcomes.
2. Combination layer: online level correction, the yearly choice C1 and the daily regression
   C7 are recomputed with forecasts and outcomes after the day replaced by nonsense.
3. Training: the refit of the year after a boundary day (Dec 31) is repeated on corrupted data
   for one configuration per input path; chosen epochs and all fitted weights must be equal.
   For a day inside a year, the forecasts up to that day must be equal.
   The pooled network is refitted the same way (short schedule, same code path).
"""
import json
import os
import sys
import time

import numpy as np
import torch

import combine
import nets
import prep
import run_nets
import run_pool

DAYS = ("2019-12-31", "2021-06-30", "2023-12-31")
PATHS = {"gru-16": "daily sequence", "patch-60": "hourly bars", "harconv-4": "10-minute bars", "img-s": "10-minute picture",
         "mlp-32": "daily sequence, several scales", "level-32": "level errors and day weights", "gate-16": "statistical forecasts"}


def same(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return bool(((a == b) | (np.isnan(a) & np.isnan(b))).all())


def arrays(full, cut, day):
    res = {"identical": 0, "not_identical": [], "negative_controls_that_differ": 0, "negative_controls_that_do_not": []}
    for name, c in cut.items():
        f = full[name]
        upto = np.array([d <= day for d in c["days"]])
        if not upto.any():
            continue
        n = int(upto.sum())
        items = {k: (c[k], f[k]) for k in ("gk", "rv", "ret", "a", "a_rv", "static", "seq", "hour", "anchor") if k in c}
        if "ten" in c:
            items["ten"] = (c["ten"], f["ten"])
        if "dvol_var" in c:
            items["dvol_var"] = (c["dvol_var"], f["dvol_var"])
        for tg in c.get("stat", {}):
            for k, v in c["stat"][tg].items():
                for h in v:
                    items[f"stat {tg} {k} {h}"] = (v[h], f["stat"][tg][k][h])
        for k, (x, y) in items.items():
            if same(x[:n], y[:n]):
                res["identical"] += 1
            else:
                res["not_identical"].append(f"{name} {k}")
            if len(x) > n + 40 and np.isfinite(np.asarray(y[n + 30:], float)).any():
                if same(x[n:], y[n:]):
                    res["negative_controls_that_do_not"].append(f"{name} {k}")
                else:
                    res["negative_controls_that_differ"] += 1
        for j, h in enumerate(nets.HOR):
            done = n - h  # origins whose outcome ends on or before the day
            if same(c["y"][:done, j], f["y"][:done, j]):
                res["identical"] += 1
            else:
                res["not_identical"].append(f"{name} outcome {j}")
            if n < len(c["days"]) - 10:
                if same(c["y"][done:n, j], f["y"][done:n, j]):
                    res["negative_controls_that_do_not"].append(f"{name} incomplete outcome {j}")
                else:
                    res["negative_controls_that_differ"] += 1
    return res


def layer(full, day):
    """Online level, yearly choice and DVOL regression with later forecasts and outcomes replaced."""
    c = full["btc"]
    n = int(sum(d <= day for d in c["days"]))
    rng = np.random.default_rng(3)
    out = {"identical": 0, "not_identical": []}
    for j, hname in enumerate(prep.HEADS):
        h = nets.HOR[j]
        y = c["y"][:, j]
        f = c["stat"]["gk" if j < 2 else "rv"]["HAR-RV"][h]
        y2, f2 = y.copy(), f.copy()
        y2[n - h:] = np.exp(rng.normal(-7, 2, len(y) - n + h))  # outcomes not complete by the day
        f2[n:] = np.exp(rng.normal(-7, 2, len(y) - n))
        a, b = prep.online_level(f, y, h), prep.online_level(f2, y2, h)
        ok = same(a[:n], b[:n])
        out["identical" if ok else "not_identical"] = out["identical"] + 1 if ok else out["not_identical"] + [f"online level {hname}"]
        if j < 2 and "dvol_var" in c:
            X = np.column_stack([np.log(f), np.log(c["dvol_var"])])
            X2 = X.copy()
            X2[n:] = rng.normal(0, 1, X2[n:].shape)
            first = max(int(np.argmax(np.isfinite(X[:, 1]))), n - 400)
            a = combine.expanding_ols(X[:n + 30], np.log(y)[:n + 30], h, first)
            b = combine.expanding_ols(X2[:n + 30], np.log(y2)[:n + 30], h, first)
            if not np.isfinite(a[:n]).any():
                out.setdefault("not_applicable", []).append(f"DVOL regression {hname}: no forecast exists before this day")
                continue
            ok = same(a[:n], b[:n])
            out["identical" if ok else "not_identical"] = out["identical"] + 1 if ok else out["not_identical"] + [f"DVOL regression {hname}"]
    return out


def training(full, cut, day, fast):
    """Refit on corrupted data: same epochs, same weights, same forecasts up to the day."""
    Y = int(day[:4]) + 1 if day.endswith("12-31") else int(day[:4])
    res = {}
    for name, what in PATHS.items():
        t0 = time.time()
        dev = "cpu"
        over = {"max_epochs": 6, "patience": 3} if fast or name in ("patch-60", "img-s") else None
        E = 3 if name in ("patch-60", "img-s") else 10
        a = run_nets.fit_year(full["btc"], name, Y, dev, E=E, cfg_over=over)
        b = run_nets.fit_year(cut["btc"], name, Y, dev, E=E, cfg_over=over)
        wa, wb = a["model"].state_dict(), b["model"].state_dict()
        diff = max(float((wa[k].float() - wb[k].float()).abs().max()) for k in wa)
        upto = np.array([d <= day for d in a["days"]])
        fdiff = float(np.abs(a["logf"][upto] - b["logf"][upto]).max()) if upto.any() else None
        later = float(np.abs(a["logf"][~upto] - b["logf"][~upto]).max()) if (~upto).any() else None
        res[name] = {"input_path": what, "refit_year": Y, "device": dev, "epochs_equal": bool((a["epochs"] == b["epochs"]).all()), "epochs_mean": float(a["epochs"].mean()),
                     "largest_weight_difference": diff, "forecasts_up_to_day_compared": int(upto.sum()), "largest_forecast_difference_up_to_day": fdiff,
                     "largest_forecast_difference_after_day": later, "seconds": round(time.time() - t0, 1)}
        print(day, name, res[name], flush=True)
    # pooled coins: family 1 (GRU), short schedule, on the GPU (not bit-reproducible by design)
    t0 = time.time()
    b0, a0, i0, m0 = run_pool.fit_year(full, 1, "pooled", Y, "mps", 2, maxep=3)
    b1, a1, i1, m1 = run_pool.fit_year(cut, 1, "pooled", Y, "mps", 2, maxep=3)
    upto = np.array([d <= day for d in i0["days"]])
    s0, s1 = m0.state_dict(), m1.state_dict()
    res["pooled network (GRU, short schedule, GPU)"] = {
        "refit_year": Y, "coins": i0["coins"], "train_rows": [i0["train_rows"], i1["train_rows"]], "epochs": [int(i0["epochs"][0, 0]), int(i1["epochs"][0, 0])],
        "largest_weight_difference": max(float((s0[k].float() - s1[k].float()).abs().max()) for k in s0),
        "largest_forecast_difference_up_to_day": float(np.abs(a0[upto] - a1[upto]).max()) if upto.any() else None,
        "largest_forecast_difference_after_day": float(np.abs(a0[~upto] - a1[~upto]).max()) if (~upto).any() else None, "seconds": round(time.time() - t0, 1)}
    print(day, "pooled", res["pooled network (GRU, short schedule, GPU)"], flush=True)
    return res


def main():
    mode, fast = sys.argv[1], "--fast" in sys.argv
    torch.set_num_threads(4)
    raw = prep.simulate(True) if mode == "sim" else prep.load_real()
    full = prep.get(mode)
    out = {}
    for day in DAYS:
        t0 = time.time()
        cut = prep.build(prep.corrupt(raw, day))
        out[day] = {"arrays": arrays(full, cut, day), "combination_layer": layer(full, day)}
        print(day, json.dumps(out[day]), f"{time.time() - t0:.0f}s", flush=True)
        if not fast or day == DAYS[0]:
            out[day]["training"] = training(full, cut, day, fast)
        with open(os.path.join(prep.OUT, f"leak-{mode}.json"), "w") as fh:
            json.dump(out, fh, indent=1)
    print("LEAK DONE", flush=True)


if __name__ == "__main__":
    main()
