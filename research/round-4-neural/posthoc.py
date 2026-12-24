"""Checks written after the deciding run. They explain results and change no verdict.

usage: posthoc.py TAG OUT.json
"""

import json
import sys

import numpy as np

import data
import evaluate as ev
import forecast_published as fp


def main():
    tag, path = sys.argv[1], sys.argv[2]
    coin = data.get(tag)["btc"]
    days, y, base = coin["days"], coin["target"], coin["base"]
    out = {}
    # 1. The published model against the simple rules, by the test of this lane.
    table = {}
    for target in (*ev.TARGETS, *ev.EXTRA):
        others = ev.opponents(target, coin)
        rules = {k: v for k, v in others.items() if k != "model"}
        h = ev.HORIZON[target]
        sets = {k: ev.origins(coin, *v, h) for k, v in ev.PERIOD.items()}
        both = np.concatenate(list(sets.values()))
        row = {}
        for name, chosen in (sets | {"A+B": both}).items():
            mean = {k: float(v[chosen].mean()) for k, v in others.items()}
            best = min(rules, key=mean.get)
            row[name] = {"best_rule": best, "gain_percent": 100 * (1 - mean["model"] / mean[best])}
        tests = {}
        for k, v in rules.items():
            d = (v - others["model"])[both]
            tests[k] = max(ev.newey_west(d, h)[0], ev.bootstrap(d))
        row["p_rules"] = max(tests.values())
        row["hardest_rule"] = max(tests, key=tests.get)
        row["lower_than_every_rule_in_A_and_B"] = all(
            others["model"][sets[p]].mean() < v[sets[p]].mean() for p in ("A", "B") for v in rules.values()
        )
        table[target] = row
    out["published_model_against_rules"] = table
    # 2. Level of the published forecasts: is it right on average, and when?
    level = {}
    spans = {"2017-2019": ("2017-01-01", "2019-12-31")} | ev.PERIOD
    for name, span in spans.items():
        one, week = ev.origins(coin, *span, 1), ev.origins(coin, *span, 7)
        inside = (y["r1"][one] >= base[one, 2]) & (y["r1"][one] <= base[one, 3])
        level[name] = {
            "S1_mean_outcome_over_forecast": float(np.mean(y["y1"][one] / base[one, 0])),
            "S7_mean_outcome_over_forecast": float(np.mean(y["y7"][week] / base[week, 1])),
            "Q1_coverage_percent": 100 * float(inside.mean()),
            "Q1_mean_width_points": 100 * float((base[one, 3] - base[one, 2]).mean()),
            "M1_share_of_days_below_forecast": float(np.mean(np.sqrt(y["y1"][one]) < base[one, 5])),
            "M7_share_of_days_below_forecast": float(np.mean(np.sqrt(y["y7"][week]) < base[week, 6])),
            "F7_stated_percent": 100 * float(base[week, 4].mean()),
            "F7_observed_percent": 100 * float(y["ev"][week].mean()),
        }
    out["level_of_published_forecasts"] = level
    # 3. Mean correction per year and where the seven-day swing loses.
    with open(f"{data.OUT}/{tag}/chosen.json") as source:
        chosen = json.load(source)
    names = {"N1": chosen["N1"], "N2": chosen["N2"], "N3": "N3"}
    corrections, losers = {}, {}
    for name, stored_name in names.items():
        delta, _ = ev.stored(tag, stored_name)
        mean = np.nanmean(delta, axis=1)
        corrections[name] = {}
        for year in range(2020, 2027):
            mine = np.array([i for i, d in enumerate(days) if d[:4] == str(year)])
            corrections[name][str(year)] = {
                "S1": float(np.nanmean(mean[mine, 0])),
                "S7": float(np.nanmean(mean[mine, 1])),
                "F7": float(np.nanmean(mean[mine, 4])),
            }
        f = ev.forecasts(base, mean)
        chosen_days = ev.origins(coin, *ev.PERIOD["B"], 7)
        diff = (ev.loss("S7", f["S7"], coin) - ev.opponents("S7", coin)["model"])[chosen_days]
        order = np.argsort(-diff)
        losers[name] = {
            "excess_loss_sum_in_B": float(diff.sum()),
            "of_which_worst_20_origins": float(diff[order[:20]].sum()),
            "worst_origins": [days[chosen_days[k]] for k in order[:8]],
            "mean_correction_there": float(mean[chosen_days[order[:20]], 1].mean()),
            "mean_outcome_over_published_forecast_there": float(
                (y["y7"][chosen_days] / base[chosen_days, 1])[order[:20]].mean()
            ),
        }
    out["mean_correction_per_year"] = corrections
    out["S7_in_B_where_the_loss_comes_from"] = losers
    with open(path, "w") as sink:
        json.dump(fp.rounded(out), sink, indent=1)
    print(json.dumps(fp.rounded(out["published_model_against_rules"]), indent=1))
    print(json.dumps(fp.rounded(out["level_of_published_forecasts"]), indent=1))
    print(json.dumps(fp.rounded(out["S7_in_B_where_the_loss_comes_from"]), indent=1))


if __name__ == "__main__":
    main()
