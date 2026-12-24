"""Score the stored corrections.

usage: evaluate.py TAG select-config   (development years: pick N1 and N2)
       evaluate.py TAG select-n4       (development years: best network per target)
       evaluate.py TAG verdict [OUT]   (tests, verdicts, controls, diagnostics)
"""

import glob
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

import data
import forecast_published as fp
import train

TARGETS = ("S1", "S7", "Q1", "F7")
EXTRA = ("M1", "M7")
HORIZON = {"S1": 1, "S7": 7, "Q1": 1, "F7": 7, "M1": 1, "M7": 7}
DEV = ("2017-01-01", "2019-12-31")
PERIOD = {"A": ("2020-01-01", "2022-12-31"), "B": ("2023-01-01", "2026-12-22")}
SEED, BLOCK, DRAWS = 20261224, 28, 9999
FAMILY = 16
_draws = {}


def stored(tag, name):
    """Corrections of a variant on the Bitcoin index: [days, members, heads]."""
    files = sorted(glob.glob(os.path.join(data.OUT, tag, f"{name}@*.npz")))
    if not files:
        return None, []
    n = len(data.get(tag)["btc"]["days"])
    delta = np.full((n, 10, 7), np.nan)
    fits = []
    for path in files:
        with np.load(path) as z:
            for key in z.files:
                if key.startswith("delta_"):
                    delta[z["t_" + key[6:]]] = z[key]
        with open(path[:-4] + ".json") as source:
            fits += json.load(source)["fits"]
    return delta, fits


def forecasts(base, delta):
    """Forecasts of all targets from corrections [days, heads]."""
    sd = np.sqrt(base[:, 0])
    p = np.clip(base[:, 4], 1e-4, 1 - 1e-4)
    return {
        "S1": base[:, 0] * np.exp(delta[:, 0]),
        "S7": base[:, 1] * np.exp(delta[:, 1]),
        "Q1": np.column_stack([base[:, 2] + delta[:, 2] * sd, base[:, 3] + delta[:, 3] * sd]),
        "F7": 1 / (1 + np.exp(-(np.log(p / (1 - p)) + delta[:, 4]))),
        "M1": base[:, 5] * np.exp(delta[:, 5]),
        "M7": base[:, 6] * np.exp(delta[:, 6]),
    }


def loss(target, f, coin):
    y = coin["target"]
    if target in ("S1", "S7"):
        return fp.qlike(y["y1" if target == "S1" else "y7"], f)
    if target == "Q1":
        d = y["r1"][:, None] - f
        return np.maximum(fp.TAU * d, (fp.TAU - 1) * d).mean(axis=1)
    if target == "F7":
        return (f - y["ev"]) ** 2
    actual = np.sqrt(y["y1" if target == "M1" else "y7"])
    return 100 * np.abs(actual - f)


def opponents(target, coin):
    """Loss per day of the published model and of every simple rule."""
    table = coin["forecasts"][target]
    return {k: loss(target, v, coin) for k, v in table.items()}


def origins(coin, first, last, h):
    days = coin["days"]
    a = days.index(first)
    b = days.index(last) if last in days else len(days) - 1
    return np.arange(a, b - h + 1)


def newey_west(d, h):
    """One-sided p for a positive mean, standard error and t (as in forecast.py, with
    lag max(2(h-1), 7))."""
    n, u = len(d), d - d.mean()
    lags = max(2 * (h - 1), 7)
    v = u @ u + 2 * sum((1 - k / (lags + 1)) * (u[k:] @ u[:-k]) for k in range(1, lags + 1))
    v = max(v, 1e-300)
    se = np.sqrt(v) / n
    t = d.mean() / se * np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    return float(stats.t.sf(t, n - 1)), float(se), float(t)


def bootstrap(d):
    """One-sided p from a moving-block bootstrap of the centered differences."""
    n = len(d)
    if n not in _draws:
        rng = np.random.default_rng(SEED)
        blocks = -(-n // BLOCK)
        start = rng.integers(0, n - BLOCK + 1, (DRAWS, blocks))
        index = (start[:, :, None] + np.arange(BLOCK)).reshape(DRAWS, -1)[:, :n]
        _draws[n] = index.astype(np.int32)
    means = d[_draws[n]].mean(axis=1) - d.mean()
    return float((1 + (means >= d.mean()).sum()) / (DRAWS + 1))


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    out, running = np.empty(len(p)), 0
    for k, i in enumerate(order):
        running = max(running, (len(p) - k) * p[i])
        out[i] = min(1, running)
    return out


def compare(target, mine, others, coin):
    """One candidate against the published model and every simple rule."""
    h = HORIZON[target]
    sets = {k: origins(coin, *v, h) for k, v in PERIOD.items()}
    sets["A+B"] = np.concatenate([sets["A"], sets["B"]])
    rules = [k for k in others if k != "model"]
    mean = {
        p: {k: float(np.mean(v[days])) for k, v in (others | {"candidate": mine}).items()}
        for p, days in sets.items()
    }
    out = {"cases": {p: len(d) for p, d in sets.items()}, "mean_loss": {}}
    for p in sets:
        best = min(rules, key=mean[p].get)
        out["mean_loss"][p] = {
            "candidate": mean[p]["candidate"],
            "present": mean[p]["model"],
            "best_rule": best,
            "best_rule_loss": mean[p][best],
            "gain_vs_present_percent": 100 * (1 - mean[p]["candidate"] / mean[p]["model"]),
            "gain_vs_best_rule_percent": 100 * (1 - mean[p]["candidate"] / mean[p][best]),
        }
    tests = {}
    for k in others:
        d = (others[k] - mine)[sets["A+B"]]
        p_nw, se, t = newey_west(d, h)
        tests[k] = {"p_newey_west": p_nw, "p_bootstrap": bootstrap(d), "se": se, "t": t}
        tests[k]["p"] = max(tests[k]["p_newey_west"], tests[k]["p_bootstrap"])
    out["tests"] = tests
    out["p_rules"] = max(tests[k]["p"] for k in rules)
    out["p_present"] = tests["model"]["p"]
    out["p_better"] = max(out["p_rules"], out["p_present"])
    out["beats_rules_in_A_and_B"] = all(
        mean[p]["candidate"] < mean[p][k] for p in ("A", "B") for k in rules
    )
    out["beats_present_in_A_and_B"] = all(
        mean[p]["candidate"] < mean[p]["model"] for p in ("A", "B")
    )
    best = out["mean_loss"]["A+B"]["best_rule"]
    for name, k, level in (
        ("present", "model", mean["A+B"]["model"]),
        ("best_rule", best, mean["A+B"][best]),
    ):
        for label, alpha in (("5_percent", 0.05), ("holm_strictest", 0.05 / FAMILY)):
            z = stats.norm.isf(alpha) + stats.norm.isf(0.2)
            out[f"smallest_detectable_gain_vs_{name}_percent_{label}"] = (
                100 * z * tests[k]["se"] / level
            )
    return out


def plain(target, f, coin, others):
    """The result in plain units for periods A and B."""
    out = {}
    y = coin["target"]
    h = HORIZON[target]
    for p, span in PERIOD.items():
        days = origins(coin, *span, h)
        if target in ("S1", "S7", "M1", "M7"):
            actual = 100 * np.sqrt(y["y1" if h == 1 else "y7"])
            table = coin["forecasts"][target]
            scale = 100 if target.startswith("M") else None
            miss = {
                k: np.abs(actual - (scale * v if scale else 100 * np.sqrt(v)))[days]
                for k, v in (table | {"candidate": f}).items()
            }
            rules = [k for k in miss if k not in ("model", "candidate")]
            by_mean = min(rules, key=lambda k: miss[k].mean())
            by_median = min(rules, key=lambda k: np.median(miss[k]))
            out[p] = {
                "mean_miss_points": {
                    "candidate": float(miss["candidate"].mean()),
                    "present": float(miss["model"].mean()),
                    "best_rule": float(miss[by_mean].mean()),
                    "best_rule_name": by_mean,
                },
                "median_miss_points": {
                    "candidate": float(np.median(miss["candidate"])),
                    "present": float(np.median(miss["model"])),
                    "best_rule": float(np.median(miss[by_median])),
                    "best_rule_name": by_median,
                },
            }
        elif target == "Q1":
            out[p] = {}
            for k, q in (("candidate", f), ("present", coin["forecasts"]["Q1"]["model"])):
                r = y["r1"][days]
                inside = (r >= q[days, 0]) & (r <= q[days, 1])
                out[p][k] = {
                    "coverage_percent": 100 * float(inside.mean()),
                    "mean_width_points": 100 * float((q[days, 1] - q[days, 0]).mean()),
                }
        else:
            out[p] = {}
            for k, q in (("candidate", f), ("present", coin["forecasts"]["F7"]["model"])):
                order = days[np.argsort(q[days], kind="stable")]
                fifths = np.array_split(order, 5)
                out[p][k] = {
                    "observed_percent_per_fifth": [
                        100 * float(y["ev"][g].mean()) for g in fifths
                    ],
                    "stated_percent_per_fifth": [100 * float(q[g].mean()) for g in fifths],
                }
    return out


def dev_scores(coin, delta):
    """Loss relative to the published model on the development years, per target."""
    f = forecasts(coin["base"], np.nanmean(delta, axis=1))
    out = {}
    for target in TARGETS:
        days = origins(coin, *DEV, HORIZON[target])
        mine = loss(target, f[target], coin)[days]
        present = opponents(target, coin)["model"][days]
        if not np.isfinite(mine).all():
            return None
        out[target] = float(mine.mean() / present.mean())
    return out


def select_config(tag):
    coin = data.get(tag)["btc"]
    table, chosen = {}, {}
    for name in train.CONFIGS:
        delta, _ = stored(tag, name)
        if delta is None:
            continue
        scores = dev_scores(coin, delta)
        table[name] = scores | {"mean": float(np.mean(list(scores.values())))}
    for head in ("N1", "N2"):
        mine = {k: v["mean"] for k, v in table.items() if k.startswith(head)}
        chosen[head] = min(mine, key=mine.get)
    with open(os.path.join(data.OUT, tag, "chosen.json"), "w") as sink:
        json.dump(chosen, sink)
    with open(os.path.join(data.OUT, tag, "tuning.json"), "w") as sink:
        json.dump({"relative_loss_2017_2019": table, "chosen": chosen}, sink, indent=1)
    print(json.dumps({"table": table, "chosen": chosen}, indent=1))


def select_n4(tag):
    """Per target, the network with the lowest loss on the development years."""
    coin = data.get(tag)["btc"]
    with open(os.path.join(data.OUT, tag, "chosen.json")) as source:
        chosen = json.load(source)
    names = {"N1": chosen["N1"], "N2": chosen["N2"], "N3": "N3"}
    table = {k: dev_scores(coin, stored(tag, v)[0]) for k, v in names.items()}
    chosen["N4"] = {t: min(table, key=lambda k: table[k][t]) for t in TARGETS}
    for t, source_target in (("M1", "S1"), ("M7", "S7")):
        chosen["N4"][t] = chosen["N4"][source_target]
    with open(os.path.join(data.OUT, tag, "chosen.json"), "w") as sink:
        json.dump(chosen, sink)
    with open(os.path.join(data.OUT, tag, "n4.json"), "w") as sink:
        json.dump({"relative_loss_2017_2019": table, "chosen": chosen["N4"]}, sink, indent=1)
    print(json.dumps({"table": table, "chosen": chosen["N4"]}, indent=1))


def verdicts(rows):
    """Holm over the family and the three verdicts. rows: (candidate, target) -> compare."""
    keys = list(rows)
    if len(keys) != FAMILY:
        raise ValueError(f"The family has {len(keys)} tests, not {FAMILY}")
    better = holm([rows[k]["p_better"] for k in keys])
    useful = holm([rows[k]["p_rules"] for k in keys])
    out = {}
    for k, pb, pu in zip(keys, better, useful, strict=True):
        r = rows[k]
        if r["beats_rules_in_A_and_B"] and r["beats_present_in_A_and_B"] and pb < 0.05:
            verdict = "better"
        elif r["beats_rules_in_A_and_B"] and pu < 0.05:
            verdict = "useful, not better"
        else:
            verdict = "failed"
        out[k] = {"holm_p_better": float(pb), "holm_p_rules": float(pu), "verdict": verdict}
    return out


def months(coin, target, mine, present):
    """Gain against the published model in calm and in wild months of A+B."""
    h = HORIZON[target]
    days = np.concatenate([origins(coin, *v, h) for v in PERIOD.values()])
    month = pd.Series([coin["days"][t][:7] for t in days])
    level = pd.Series(coin["var"][days]).groupby(month.values).mean()
    wild = month.map(level > level.median()).to_numpy()
    out = {}
    for name, part in (("calm", ~wild), ("wild", wild)):
        d = days[part]
        out[name] = 100 * (1 - float(mine[d].mean() / present[d].mean()))
    return out


def realized(coin, f, others):
    """Secondary: the swing forecasts scored against 5-minute realized variance.
    Every forecast is multiplied by the same past-only factor: mean realized variance
    over mean Garman-Klass variance of the 365 days up to the origin."""
    rv = coin["rv5"]
    factor = (pd.Series(rv).rolling(365).mean() / pd.Series(coin["var"]).rolling(365).mean()).to_numpy()
    out = {}
    for target, h in (("S1", 1), ("S7", 7)):
        actual = pd.Series(rv).rolling(h).mean().shift(-h).to_numpy()
        days = np.concatenate([origins(coin, *v, h) for v in PERIOD.values()])
        days = days[np.isfinite(actual[days]) & (actual[days] > 0)]
        table = {k: fp.qlike(actual, factor * v) for k, v in others[target].items()}
        mine = fp.qlike(actual, factor * f[target])
        rules = [k for k in table if k != "model"]
        best = min(rules, key=lambda k: table[k][days].mean())
        row = {"cases": len(days), "best_rule": best}
        for name, k in (("present", "model"), ("best_rule", best)):
            d = (table[k] - mine)[days]
            p, se, _ = newey_west(d, h)
            row[f"gain_vs_{name}_percent"] = 100 * (1 - float(mine[days].mean() / table[k][days].mean()))
            row[f"p_vs_{name}"] = max(p, bootstrap(d))
            row[f"smallest_detectable_gain_vs_{name}_percent"] = (
                100 * (stats.norm.isf(0.05) + stats.norm.isf(0.2)) * se / float(table[k][days].mean())
            )
        out[target] = row
    return out


def verdict(tag, out_folder):
    coin = data.get(tag)["btc"]
    with open(os.path.join(data.OUT, tag, "chosen.json")) as source:
        chosen = json.load(source)
    names = {"N1": chosen["N1"], "N2": chosen["N2"], "N3": "N3"}
    delta = {k: stored(tag, v) for k, v in names.items()}
    fits = {k: v[1] for k, v in delta.items()}
    delta = {k: v[0] for k, v in delta.items()}
    mean = {k: np.nanmean(v, axis=1) for k, v in delta.items()}
    heads = {"S1": [0], "S7": [1], "Q1": [2, 3], "F7": [4], "M1": [5], "M7": [6]}
    n4 = np.full_like(mean["N1"], np.nan)
    for target, columns in heads.items():
        n4[:, columns] = mean[chosen["N4"][target]][:, columns] / 2
    mean["N4"] = n4
    others = {t: opponents(t, coin) for t in (*TARGETS, *EXTRA)}
    raw_rules = {t: coin["forecasts"][t] for t in ("S1", "S7")}
    result = {"chosen": chosen, "candidates": {}, "fits": fits}
    rows, extra_rows = {}, {}
    for name, d in mean.items():
        f = forecasts(coin["base"], d)
        entry = {}
        for target in (*TARGETS, *EXTRA):
            mine = loss(target, f[target], coin)
            c = compare(target, mine, others[target], coin)
            c["plain_units"] = plain(target, f[target], coin, others[target])
            c["calm_and_wild_months_gain_vs_present_percent"] = months(
                coin, target, mine, others[target]["model"]
            )
            entry[target] = c
            (rows if target in TARGETS else extra_rows)[(name, target)] = c
        entry["realized_variance_secondary"] = realized(coin, f, raw_rules)
        days = np.concatenate([origins(coin, *v, 1) for v in PERIOD.values()])
        entry["mean_absolute_correction"] = {
            h: float(np.abs(d[days][:, c]).mean()) for h, c in heads.items()
        }
        result["candidates"][name] = entry
    for (name, target), v in verdicts(rows).items():
        result["candidates"][name][target] |= v
    for (name, target), c in extra_rows.items():
        c["verdict_outside_family"] = (
            "better" if c["beats_rules_in_A_and_B"] and c["beats_present_in_A_and_B"] and c["p_better"] < 0.05
            else "useful, not better" if c["beats_rules_in_A_and_B"] and c["p_rules"] < 0.05
            else "failed"
        )
    # Single members: spread and how often one alone would change a verdict.
    seeds = {}
    for name in ("N1", "N2", "N3"):
        seeds[name] = {t: {"gain_vs_present_percent": [], "verdict": []} for t in TARGETS}
        for m in range(10):
            f = forecasts(coin["base"], delta[name][:, m])
            swapped = dict(rows)
            for target in TARGETS:
                c = compare(target, loss(target, f[target], coin), others[target], coin)
                swapped[(name, target)] = c
                seeds[name][target]["gain_vs_present_percent"].append(
                    c["mean_loss"]["A+B"]["gain_vs_present_percent"]
                )
            single = verdicts(swapped)
            for target in TARGETS:
                seeds[name][target]["verdict"].append(single[(name, target)]["verdict"])
        for target in TARGETS:
            s = seeds[name][target]
            final = result["candidates"][name][target]["verdict"]
            s["members_with_other_verdict"] = int(sum(v != final for v in s["verdict"]))
            g = np.array(s["gain_vs_present_percent"])
            s["spread"] = {"min": float(g.min()), "max": float(g.max()), "sd": float(g.std(ddof=1))}
    result["single_members"] = seeds
    # Controls and diagnostics: every other stored variant, against the published model.
    controls = {}
    for path in sorted(glob.glob(os.path.join(data.OUT, tag, "*@*.npz"))):
        name = os.path.basename(path).split("@")[0]
        if name in names.values() or name in controls or name in train.CONFIGS:
            continue
        d, fit_log = stored(tag, name)
        days = np.concatenate([origins(coin, *v, 7) for v in PERIOD.values()])
        if not np.isfinite(d[days]).all():
            continue
        f = forecasts(coin["base"], np.nanmean(d, axis=1))
        entry = {}
        parent = name.split("+")[0]
        for target in (*TARGETS, *EXTRA):
            mine = loss(target, f[target], coin)
            c = compare(target, mine, others[target], coin)
            # The candidate itself against this control (for the linear control:
            # is the gain the network's or the inputs'?).
            own = loss(target, forecasts(coin["base"], mean[parent])[target], coin)
            h = HORIZON[target]
            sets = {k: origins(coin, *v, h) for k, v in PERIOD.items()}
            both = np.concatenate(list(sets.values()))
            d = (mine - own)[both]
            versus = {
                "candidate_gain_vs_control_percent": {
                    k: 100 * (1 - float(own[v].mean() / mine[v].mean()))
                    for k, v in (sets | {"A+B": both}).items()
                },
                "p_candidate_better": max(newey_west(d, h)[0], bootstrap(d)),
            }
            entry[target] = versus | {
                "gain_vs_present_percent": {p: v["gain_vs_present_percent"] for p, v in c["mean_loss"].items()},
                "gain_vs_best_rule_percent": {p: v["gain_vs_best_rule_percent"] for p, v in c["mean_loss"].items()},
                "p_present": c["p_present"],
                "p_rules": c["p_rules"],
            }
        entry["zero_epoch_share"] = float(np.mean([e == 0 for fit in fit_log for e in fit["epochs"]]))
        controls[name] = entry
    result["controls"] = controls
    for name, log in fits.items():
        result["candidates"][name]["zero_epoch_share"] = float(
            np.mean([e == 0 for fit in log if fit["year"] >= 2020 for e in fit["epochs"]])
        )
    result["present_and_rules"] = {
        t: {
            p: {k: float(np.mean(v[origins(coin, *span, HORIZON[t])])) for k, v in others[t].items()}
            for p, span in PERIOD.items()
        }
        for t in (*TARGETS, *EXTRA)
    }
    result["wild_days"] = {k: v["wild"] for k, v in data.get(tag).items()}
    result["daily_file_check"] = coin["daily_file_check"]
    os.makedirs(out_folder, exist_ok=True)
    with open(os.path.join(out_folder, "results.json"), "w") as sink:
        json.dump(fp.rounded(result), sink, indent=1)
    return result


def summary(result):
    lines = []
    for name, entry in result["candidates"].items():
        for target in (*TARGETS, *EXTRA):
            c = entry[target]
            m = c["mean_loss"]
            lines.append(
                f"{name} {target}: vs rule A {m['A']['gain_vs_best_rule_percent']:+.2f} B {m['B']['gain_vs_best_rule_percent']:+.2f} "
                f"A+B {m['A+B']['gain_vs_best_rule_percent']:+.2f} | vs present A {m['A']['gain_vs_present_percent']:+.2f} "
                f"B {m['B']['gain_vs_present_percent']:+.2f} A+B {m['A+B']['gain_vs_present_percent']:+.2f} | "
                f"p rules {c['p_rules']:.4f} p present {c['p_present']:.4f} | holm better {c.get('holm_p_better', float('nan')):.3f} "
                f"rules {c.get('holm_p_rules', float('nan')):.3f} | detectable {c['smallest_detectable_gain_vs_present_percent_5_percent']:.2f}% "
                f"| {c.get('verdict', c.get('verdict_outside_family'))}"
            )
    for name, entry in result["controls"].items():
        lines.append(
            f"control {name}: "
            + " ".join(
                f"{t} {entry[t]['gain_vs_present_percent']['A+B']:+.2f}% (p {entry[t]['p_present']:.3f})"
                for t in (*TARGETS, *EXTRA)
            )
            + f" zero epochs {entry['zero_epoch_share']:.2f}"
        )
    return "\n".join(lines)


def main():
    tag, command = sys.argv[1], sys.argv[2]
    if command == "select-config":
        select_config(tag)
    elif command == "select-n4":
        select_n4(tag)
    else:
        folder = sys.argv[3] if len(sys.argv) > 3 else os.path.join(data.OUT, tag)
        result = verdict(tag, folder)
        text = summary(result)
        with open(os.path.join(folder, "summary.txt"), "w") as sink:
            sink.write(text + "\n")
        print(text)


if __name__ == "__main__":
    main()
