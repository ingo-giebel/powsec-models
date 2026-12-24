"""Look-ahead test: replace every price after a day by nonsense; nothing that a
forecast up to that day uses may change by a single bit.

usage: leak.py TAG   (sim-planted or real)
"""

import hashlib
import json
import os
import sys
from datetime import date

import numpy as np
import torch

import core
import data
import train

DATES = ("2019-12-31", "2021-06-30", "2024-03-15")
CHOSEN = {"N1": "N1-a", "N2": "N2-a"}


def same(a, b):
    return bool(np.array_equal(a, b, equal_nan=True))


def digest(rows):
    h = hashlib.sha256()
    for k in sorted(rows):
        if rows[k] is not None:
            h.update(np.ascontiguousarray(rows[k]).tobytes())
    return h.hexdigest()


def main():
    tag = sys.argv[1]
    raw = data.simulate(tag == "sim-planted") if tag.startswith("sim") else data.load_real()
    clean = data.get(tag)
    chosen = train.chosen_configs(tag) or CHOSEN
    report = {"dates": {}}
    for day in DATES:
        dirty = data.prepare_all(data.corrupt(raw, day))
        checks = {}
        for name in core.COINS:
            a, b = clean[name], dirty[name]
            if day not in a["days"]:
                continue
            t = a["days"].index(day) + 1
            ok = all(same(a[k][:t], b[k][:t]) for k in ("static", "seq", "base", "level", "var"))
            for target, table in a["forecasts"].items():
                ok &= all(same(v[:t], b["forecasts"][target][k][:t]) for k, v in table.items())
            # An outcome may be compared only if all its days are over.
            ok &= same(a["target"]["y1"][: t - 1], b["target"]["y1"][: t - 1])
            ok &= same(a["target"]["r1"][: t - 1], b["target"]["r1"][: t - 1])
            ok &= same(a["target"]["y7"][: t - 7], b["target"]["y7"][: t - 7])
            ok &= same(a["target"]["ev"][: t - 7], b["target"]["ev"][: t - 7])
            checks[f"inputs, forecasts and rules up to the day: {name}"] = bool(ok)
            # The test must be able to fail: the outcome of the next day does change.
            checks[f"negative control, next day's outcome differs: {name}"] = not same(
                a["target"]["y1"][:t], b["target"]["y1"][:t]
            )
        year = int(day[:4]) + (day[5:] == "12-31")
        cut = date(year, 1, 1).toordinal() - 1
        limit = date.fromisoformat(day).toordinal()
        for name in ("N1", "N2", "N3"):
            options = train.variant(name, chosen)
            window = train.CONFIGS[options["config"]][5]
            marker = len(options["coins"]) > 1 or options["scaled"]
            pair = []
            for coins in (clean, dirty):
                rows = train.cases(coins, options["coins"], 0, cut, window, options["scaled"], marker)
                rows = train.known(rows, cut)
                ahead = train.cases(coins, ("btc",), cut + 1, limit, window, options["scaled"], marker)
                ahead.pop("y")
                pair.append((digest(rows), digest(ahead), len(rows["t"]), len(ahead["t"])))
            checks[f"training cases of the {year} fit and inputs of its forecasts up to the day: {name}"] = (
                pair[0] == pair[1]
            )
            checks[f"cases compared: {name}"] = list(pair[0][2:])
        if day == DATES[1]:
            torch.set_num_threads(4)
            both = []
            for coins in (clean, dirty):
                r = train.fit_year(coins, year, train.variant("N2", chosen), "mps")
                keep = np.array([d <= day for d in r["days"]])
                both.append(r["delta"][keep] if keep.any() else r["delta"][:0])
            # Same fit of that year, forecasts for the origins up to the day.
            checks["refit and forecasts repeated, largest difference"] = float(
                np.abs(both[0] - both[1]).max()
            ) if len(both[0]) else None
        report["dates"][day] = checks
    report["all_identical"] = all(
        v for c in report["dates"].values() for k, v in c.items() if isinstance(v, bool)
    )
    path = os.path.join(data.OUT, f"leak-{tag}.json")
    with open(path, "w") as sink:
        json.dump(report, sink, indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
