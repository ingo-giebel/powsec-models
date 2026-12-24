"""Train one variant for a list of years and store its corrections.

usage: train.py TAG VARIANT YEAR [YEAR ...] [--device mps|cpu]
A variant is a line of VARIANTS below. The model for the origins of year Y is fitted
on January 1 of Y with the outcomes known by then.
"""

import json
import os
import sys
import time
from datetime import date

import numpy as np
import torch

import core
import data
import nets

LEVEL_STATIC = ((0, 1, 2, 3, 9, 10), (7, 8))
SEQ_FULL, SEQ_HALF, SEQ_RETURN = (0, 2), (3, *range(5, 29)), 1

# kind, width, dropout, weight decay, channels, window, coins, extras
CONFIGS = {
    "N1-a": ("mlp", 16, 0.1, 1e-2, 0, 0),
    "N1-b": ("mlp", 16, 0.3, 1e-1, 0, 0),
    "N1-c": ("mlp", 64, 0.1, 1e-2, 0, 0),
    "N1-d": ("mlp", 64, 0.3, 1e-1, 0, 0),
    "N2-a": ("tcn", 16, 0.1, 1e-2, 16, 64),
    "N2-b": ("tcn", 16, 0.3, 1e-1, 16, 64),
    "N2-c": ("tcn", 32, 0.3, 1e-1, 32, 64),
    "N2-d": ("tcn", 8, 0.1, 1e-2, 8, 64),
    "N2-e": ("tcn", 16, 0.1, 1e-2, 16, 90),
    "N2-f": ("tcn", 16, 0.5, 1e-1, 16, 64),
}


def variant(name, chosen):
    """Settings of a variant. `chosen` maps N1 and N2 to the configuration selected
    on the development years."""
    options = {"coins": ("btc",), "scaled": False, "linear": False, "shuffle": False,
               "share": 1.0, "constant": False, "per_target": False}
    if name in CONFIGS:
        return options | {"config": name}
    head, _, tail = name.partition("+")
    if head == "N3":
        options |= {"config": chosen["N2"], "coins": core.COINS, "scaled": True}
    else:
        options |= {"config": chosen[head]}
    for extra in filter(None, tail.split("+")):
        if extra == "linear":
            options["linear"] = True
        elif extra == "shuffled":
            options["shuffle"] = True
        elif extra == "shuffledplain":  # added after the deciding run: no tenths
            options["shuffle"] = "plain"
        elif extra == "constant":  # added after the deciding run: level shift only
            options["constant"] = True
        elif extra == "pertarget":  # added after the deciding run
            options["per_target"] = True
        elif extra == "solo":
            options["coins"] = ("btc",)
        elif extra.startswith("share"):
            options["share"] = int(extra[5:]) / 100
        else:
            raise ValueError(extra)
    return options


def ordinal(day):
    return date.fromisoformat(day).toordinal()


def cases(coins, names, first, last, window, scaled, marker):
    """All origins of the named coins from `first` to `last` (ordinals) with complete
    inputs. Returns arrays and, per case, the coin, the day index and the ordinal."""
    parts = {k: [] for k in ("static", "seq", "base", "y", "coin", "t", "ordinal")}
    for number, name in enumerate(core.COINS):
        if name not in names:
            continue
        c = coins[name]
        days = np.array([ordinal(d) for d in c["days"]])
        ok = np.isfinite(c["static"]).all(1) & np.isfinite(c["base"]).all(1)
        if scaled:
            ok &= np.isfinite(c["level"])
        if window:
            full = np.isfinite(c["seq"]).all(1)
            run = np.convolve(full, np.ones(window), "full")[: len(full)] == window
            ok &= run
        t = np.flatnonzero(ok & (days >= first) & (days <= last))
        static = c["static"][t].copy()
        level = c["level"][t] if scaled else np.zeros(len(t))
        if scaled:
            static[:, LEVEL_STATIC[0]] -= level[:, None]
            static[:, LEVEL_STATIC[1]] /= np.exp(level / 2)[:, None]
        if marker:
            mark = np.zeros((len(t), len(core.COINS)))
            mark[:, number] = 1
            static = np.c_[static, mark]
        parts["static"].append(static)
        if window:
            index = t[:, None] + np.arange(-window + 1, 1)
            seq = c["seq"][index].transpose(0, 2, 1).copy()  # [N, C, L]
            if scaled:
                seq[:, SEQ_FULL, :] -= level[:, None, None]
                seq[:, SEQ_HALF, :] -= level[:, None, None] / 2
                seq[:, SEQ_RETURN, :] /= np.exp(level / 2)[:, None]
            parts["seq"].append(seq.astype("f"))
        parts["base"].append(c["base"][t])
        y = c["target"]
        parts["y"].append(np.column_stack([y["y1"][t], y["y7"][t], y["r1"][t], y["ev"][t]]))
        parts["coin"].append(np.full(len(t), number))
        parts["t"].append(t)
        parts["ordinal"].append(days[t])
    out = {k: np.concatenate(v) for k, v in parts.items() if v}
    out.setdefault("seq", None)
    return out


def known(rows, through):
    """Hide every outcome that is not complete at the end of day `through`."""
    y = rows["y"].copy()
    y[rows["ordinal"] + 1 > through, 0] = np.nan
    y[rows["ordinal"] + 1 > through, 2] = np.nan
    y[rows["ordinal"] + 7 > through, 1] = np.nan
    y[rows["ordinal"] + 7 > through, 3] = np.nan
    return rows | {"y": y}


def subset(rows, keep):
    return {k: (v if v is None else v[keep]) for k, v in rows.items()}


def shuffle(rows, seed, tenths=10):
    """Control: within each coin and tenth of the published fall risk, pass the
    surprises (outcome relative to the published forecast) to other days."""
    rng = np.random.default_rng(seed)
    y, base = rows["y"].copy(), rows["base"]
    complete = np.isfinite(y).all(1)
    for coin in np.unique(rows["coin"]):
        mine = np.flatnonzero((rows["coin"] == coin) & complete)
        if len(mine) < 20:
            continue
        edges = np.quantile(base[mine, 4], np.arange(1, tenths) / tenths)
        group = np.searchsorted(edges, base[mine, 4])
        for g in range(tenths):
            a = mine[group == g]
            b = rng.permutation(a)
            sd = np.sqrt(base[:, 0])
            y[a, 0] = base[a, 0] * rows["y"][b, 0] / base[b, 0]
            y[a, 1] = base[a, 1] * rows["y"][b, 1] / base[b, 1]
            y[a, 2] = sd[a] * rows["y"][b, 2] / sd[b]
            y[a, 3] = rows["y"][b, 3]
    return rows | {"y": y}


def tensors(rows, device, scale=None):
    return nets.Tensors((rows["static"], rows["seq"], rows["base"], rows["y"]), device, scale)


def fit_year(coins, year, options, device, seed=20261224):
    kind, width, dropout, decay, channels, window = CONFIGS[options["config"]]
    marker = len(options["coins"]) > 1 or options["scaled"]
    cut = date(year, 1, 1).toordinal() - 1  # last day whose data are known
    everything = cases(coins, options["coins"], 0, cut, window, options["scaled"], marker)
    everything = known(everything, cut)
    own = everything["ordinal"][everything["coin"] == 0]
    own = np.unique(own)
    if options["share"] < 1:
        first = own[int(round(len(own) * (1 - options["share"])))]
        everything = subset(everything, everything["ordinal"] >= first)
        own = own[own >= first]
    if options["shuffle"]:
        everything = shuffle(
            everything, seed + year, 1 if options["shuffle"] == "plain" else 10
        )
    split = own[int(round(len(own) * 0.85))]
    early = known(subset(everything, everything["ordinal"] < split), split - 1)
    late = subset(everything, (everything["ordinal"] >= split) & (everything["coin"] == 0))
    last = date(year, 12, 31).toordinal()
    ahead = cases(coins, ("btc",), cut + 1, last, window, options["scaled"], marker)
    n_static = everything["static"].shape[1]

    def make():
        return nets.Network(kind, n_static, width, dropout, channels, options["linear"])

    t0 = time.time()
    a = tensors(early, device)
    b = tensors(late, device, a.scale)
    c = tensors(everything, device)
    d = tensors(ahead, device, c.scale)
    if options.get("constant"):
        for part in (a, b, c, d):
            part.static = part.static * 0
            if part.seq is not None:
                part.seq = part.seq * 0
    result = nets.two_stage(make, a, b, c, d, seed + year, decay, options.get("per_target", False))
    t1 = time.time()
    with torch.no_grad():
        model = make().to(device).eval()
        index = torch.zeros(1, nets.MEMBERS, dtype=torch.long, device=device)
        static, seq, *_ = d.batch(index)
        model(static, seq)
        t2 = time.time()
        for _ in range(20):
            model(static, seq)
        forward = (time.time() - t2) / 20
    return result | {
        "days": [coins["btc"]["days"][t] for t in ahead["t"]],
        "t": ahead["t"],
        "cases": int(len(everything["t"])),
        "cases_btc": int((everything["coin"] == 0).sum()),
        "first_day": date.fromordinal(int(everything["ordinal"].min())).isoformat(),
        "split_day": date.fromordinal(int(split)).isoformat(),
        "seconds": t1 - t0,
        "forward_seconds": forward,
    }


def chosen_configs(tag):
    path = os.path.join(data.OUT, tag, "chosen.json")
    if os.path.exists(path):
        with open(path) as source:
            return json.load(source)
    return {}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    device = "cpu" if "--device=cpu" in sys.argv else "mps"
    tag, name, years = args[0], args[1], [int(y) for y in args[2:]]
    torch.set_num_threads(4)
    coins = data.get(tag)
    options = variant(name, chosen_configs(tag))
    folder = os.path.join(data.OUT, tag)
    os.makedirs(folder, exist_ok=True)
    store = {}
    log = []
    for year in years:
        r = fit_year(coins, year, options, device)
        store[f"delta_{year}"] = r["delta"]
        store[f"t_{year}"] = r["t"]
        store[f"epochs_{year}"] = r["epochs"]
        store[f"curve_{year}"] = r["curve"]
        entry = {
            "year": year,
            "cases": r["cases"],
            "cases_btc": r["cases_btc"],
            "first_day": r["first_day"],
            "split_day": r["split_day"],
            "parameters": r["parameters"],
            "epochs": np.asarray(r["epochs"]).reshape(nets.MEMBERS, -1).max(axis=1).tolist(),
            "watch_score": [
                round(float(x), 5)
                for x in np.asarray(r["watch_score"]).reshape(nets.MEMBERS, -1).mean(axis=1)
            ],
            "seconds": round(r["seconds"], 2),
            "forward_seconds": round(r["forward_seconds"], 5),
        }
        log.append(entry)
        print(name, json.dumps(entry), flush=True)
    path = os.path.join(folder, f"{name}@{years[0]}-{years[-1]}")
    np.savez_compressed(path + ".npz", **store)
    with open(path + ".json", "w") as sink:
        json.dump({"variant": name, "options": options, "device": device, "fits": log}, sink, indent=1)


if __name__ == "__main__":
    main()
