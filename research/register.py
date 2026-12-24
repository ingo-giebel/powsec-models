"""Build the register of all forecast tests from the published result files.

register.py          write register.json and REGISTER.md
register.py --check  fail if the committed files differ from a fresh build
register.py --round-4  print the corrections over all tests of round 4
"""

import ast
import csv
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST, FIXED = "first run", "price of November 13, 2026 corrected"
ROWS = []

# What the kinds mean; the order is that of the summary table.
KINDS = {
    "test": "belongs to a family whose p-values are corrected together",
    "side test": "planned with a verdict, but outside the family that is corrected together",
    "candidate": "computed and reported, but not the choice that was tested",
    "repeat": "a test repeated after a correction of data or rules; the first run stays",
    "check": "follow-up or stress test, written after the result was known",
    "description": "a comparison without a test, most of them gains by horizon",
}


def load(name):
    return json.loads((HERE / name).read_text())


def number(x):
    return None if x is None or math.isnan(x) else float(f"{x:.6g}")


def result(period, n=None, gain=None, p=None, corrected=None, rule=None):
    """One period of a test. gain is a share of the error of the best simple rule."""
    row = {
        "period": period,
        "n": n,
        "gain_percent": number(None if gain is None else 100 * gain),
        "p": number(p),
        "p_corrected": number(corrected),
    }
    return row | ({"simple_rule": rule} if rule else {})


def add(
    source, round_, kind, question, horizon, candidate, rule, main, verdict, **more
):
    """more: run, family_size, other_periods, edge_points, remark, extra (further fields)."""
    if isinstance(verdict, bool):
        words = (
            ("significant", "not significant")
            if kind == "check"
            else ("passed", "failed")
        )
        verdict = words[0] if verdict else words[1]
    ROWS.append(
        {
            "round": round_,
            "run": more.get("run", FIRST),
            "kind": kind,
            "question": question,
            "horizon": horizon,
            "candidate": candidate,
            "simple_rule": rule,
            "period": main["period"],
            "n": main["n"],
            "gain_percent": main["gain_percent"],
            "edge_points": number(more.get("edge_points")),
            "p": main["p"],
            "p_corrected": main["p_corrected"],
            "family_size": more.get("family_size"),
            "verdict": verdict,
            "other_periods": more.get("other_periods", []),
            "remark": more.get("remark", ""),
            "source": source,
        }
        | more.get("extra", {})
    )


def holm(values):
    """Holm's correction: values by name."""
    order, out, worst = sorted(values, key=values.get), {}, 0.0
    for k, name in enumerate(order):
        worst = max(worst, (len(order) - k) * values[name])
        out[name] = min(1.0, worst)
    return out


def days(h):
    return h if isinstance(h, str) else f"{h} day{'s' if h != 1 else ''}"


# --- first comparison ---------------------------------------------------------


def first_comparison():
    questions = {
        "A": "size of the price change",
        "B": "price swing",
        "C": "90% range of the price change",
        "D": None,
        "E": "next difficulty change",
    }
    names = {
        "pace25": "block pace, 25% of blocks known",
        "pace50": "block pace, 50% of blocks known",
        "pace75": "block pace, 75% of blocks known",
        "mean": "mean of past changes",
        "last": "last change",
        "price": "14-day price change",
    }
    main = "2026-02-17 to 2026-12-06"
    for file, run in (("results-first-run", FIRST), ("results-corrected-price", FIXED)):
        source = f"first-comparison/{file}.json"
        data = load(source)
        for family, question in questions.items():
            rows = data[family]
            tested = [
                r for r in rows if r["period"] == "primary" and r["p"] is not None
            ]
            for r in tested:
                key = ("model", "h", "event")
                other = next(
                    s
                    for s in rows
                    if s["period"] == "second"
                    and all(s.get(k) == r.get(k) for k in key)
                )
                gain = {"A": "r2", "D": "skill"}.get(family, "gain")
                rule = {"A": "no change", "D": "past frequency", "E": "no change"}
                rule = rule.get(family) or r["best_benchmark"]
                second = "2025-01-12 to 2026-02-17"
                if family == "E":
                    second = "epochs ending 2024-01-01 to 2026-02-17"
                add(
                    source,
                    "first comparison",
                    "test" if run == FIRST else "repeat",
                    question or f"{r['event']}, after 7 days",
                    "next adjustment" if family == "E" else days(r.get("h", 7)),
                    names.get(r["model"], r["model"]),
                    rule,
                    result(main, r["n"], r[gain], r["p"], r["holm"]),
                    r["useful"],
                    run=run,
                    family_size=len(tested),
                    other_periods=[result(second, other["n"], other[gain], other["p"], None, other.get("best_benchmark"))],
                    remark="p against the best simple rule only" if family in "BC" else "",
                )  # fmt: skip


def fixed_origin():
    """Question F: one starting day and one price path, so there is no test."""
    for file, run in (("results-first-run", FIRST), ("results-corrected-price", FIXED)):
        source = f"first-comparison/{file}.json"
        a, b = (load(source)["F"][k] for k in ("resampled returns", "coupled model"))
        add(
            source, "first comparison", "description",
            "price bands for 292 days from one starting day", "292 days",
            "resampled past returns", "coupled model (the model to beat, not a simple rule)",
            result("2026-02-18 to 2026-12-06", 292, 1 - a["pinball"] / b["pinball"]),
            "no test", run=run,
            remark=f"pinball loss {a['pinball']:,.0f} against {b['pinball']:,.0f} USD; "
            f"coverage {100 * a['coverage']:.0f}% against {100 * b['coverage']:.0f}%",
        )  # fmt: skip


# --- round 1 ------------------------------------------------------------------

ROUND_1 = {
    "V": "price swing",
    "R": "90% range of the price change",
    "L": "move of 4% or more",
    "P": "size of the price change",
    "M": "miners' revenue per unit of mining power",
    "F": "net fund flow of the next session",
    "H": "mining power",
}


def development():
    """Choice on 2023-2024, then two later periods. The plan asked for Holm over the choices."""
    source = "round-1/results-development.json"
    data = load(source)
    label = {
        "validation": "2025-01-01 to 2026-02-17",
        "test": "2026-02-17 to 2026-12-06",
    }
    rows = [(r, r["chosen"]) for r in data["rows"]]
    p = {k: {} for k in label}
    for k in label:
        for r, chosen in rows:
            p[k][r["target"], r["h"]] = r[k]["p"][chosen]
        p[k]["D", 0] = data["D"][k]["p"][data["D"]["chosen"]]
    corrected = {k: holm(v) for k, v in p.items()}
    note = (
        "chosen on 2023 to 2024; the program printed only uncorrected p-values, "
        "the correction was added for this register"
    )

    def verdict(gains, key):
        lower = all(g > 0 for g in gains)
        if lower and all(corrected[k][key] < 0.05 for k in label):
            return "passed"
        return "failed"

    for r, chosen in rows:
        for candidate in r["test"]["gain"]:
            picked = candidate == chosen
            key = r["target"], r["h"]
            part = {
                k: result(
                    label[k], r[k]["n"], r[k]["gain"][candidate], r[k]["p"][candidate],
                    corrected[k][key] if picked else None, r[k]["best_bench"],
                )
                for k in label
            }  # fmt: skip
            add(
                source, "round 1, development", "test" if picked else "candidate",
                ROUND_1[r["target"][0]], days(r["h"]), candidate, part["test"].pop("simple_rule"),
                part["test"],
                verdict([r[k]["gain"][candidate] for k in label], key) if picked else "not chosen",
                family_size=len(corrected["test"]) if picked else None,
                other_periods=[part["validation"]], remark=note if picked else "",
            )  # fmt: skip
    for candidate in ("D1", "D2"):
        picked = candidate == data["D"]["chosen"]
        part, gains = {}, []
        for k, period in label.items():
            d = data["D"][k]
            rules = {n: d["mae"][f"e_{n}"] for n in ("none", "known", "pace")}
            best = min(rules, key=rules.get)
            gains.append(1 - d["mae"][f"e_{candidate}"] / rules[best])
            part[k] = result(
                period, d["epochs"], gains[-1], d["p"][candidate],
                corrected[k]["D", 0] if picked else None, best,
            )  # fmt: skip
        add(
            source, "round 1, development", "test" if picked else "candidate",
            "next difficulty change", "next adjustment", candidate, part["test"].pop("simple_rule"),
            part["test"], verdict(gains, ("D", 0)) if picked else "not chosen",
            family_size=len(corrected["test"]) if picked else None,
            other_periods=[part["validation"]], remark=note if picked else "",
        )  # fmt: skip


def confirmation():
    claims = {
        ("V", 1, "V3 +falls"): "V3 one day",
        ("V", 1, "V5 average"): "V5 one day",
        ("V", 7, "V3 +falls"): "V3 seven days",
        ("R V3 +falls", 1, "model"): "R one day",
        ("L", 1, "model"): "L one day",
        ("P", 7, "P1 momentum"): "P1 seven days",
    }
    period = "2016-07-01 to 2022-12-31"
    files = (
        (
            "confirmation-first-run",
            "test",
            FIRST,
            "with the trades at $0.06 of April 15, 2017",
        ),
        (
            "confirmation-coinbase",
            "repeat",
            "day of the $0.06 trades replaced",
            "passes only with Bitstamp",
        ),
        (
            "confirmation-bitstamp",
            "repeat",
            "Bitstamp data",
            "passes only with Coinbase",
        ),
    )
    for file, kind, run, remark in files:
        source = f"round-1/{file}.json"
        data = load(source)
        for r in data["history"]:
            for candidate, gain in r["gain"].items():
                claim = claims.get((r["target"], r["h"], candidate))
                corrected = data["holm"].get(claim)
                name = candidate
                if r["target"].startswith("R "):
                    name = f"model on {r['target'][2:]}"
                add(
                    source, "round 1, confirmation", kind if claim else "candidate",
                    ROUND_1[r["target"][0]], days(r["h"]), name, r["best"],
                    result(period, r["n"], gain, r["p"][candidate], corrected),
                    bool(gain > 0 and corrected < 0.05) if claim else "not chosen",
                    run=run, family_size=len(data["holm"]) if claim else None,
                    remark=remark if claim else "",
                )  # fmt: skip
        d = data["D"]
        rules = {n: d["mae"][f"e_{n}"] for n in ("none", "known", "pace")}
        best = min(rules, key=rules.get)
        for candidate in ("D1", "D2"):
            claim = candidate == "D2"
            corrected = data["holm"]["D2"] if claim else None
            gain = 1 - d["mae"][f"e_{candidate}"] / rules[best]
            add(
                source, "round 1, confirmation", kind if claim else "candidate",
                "next difficulty change", "next adjustment", candidate, best,
                result(period, d["epochs"], gain, d["p"][candidate], corrected),
                corrected < 0.05 if claim else "not chosen", run=run,
                family_size=len(data["holm"]) if claim else None,
                remark="same data in all three runs" if claim else "",
            )  # fmt: skip


def later_periods():
    """Printed by extend.py; the numbers have the precision of the printout."""
    source = "round-1/later-periods.txt"
    period, head = None, None
    for line in (HERE / source).read_text().splitlines():
        if line.startswith("######"):
            period = line.split()[1].replace("..", " to ")
        m = re.match(r" (\w)(?: (.+?))? h (\d+) n (\d+) best simple: (.+?)\s*$", line)
        if m:
            head = m.groups()
        m = re.match(r"\s+gain (\{.*?\}) p (\{.*?\})", line)
        if m and head:
            gains, ps = map(ast.literal_eval, m.groups())
            for candidate, gain in gains.items():
                name = f"model on {head[1]}" if head[1] else candidate
                add(
                    source, "round 1, later periods", "check", ROUND_1[head[0]],
                    days(int(head[2])), name, head[4],
                    result(period, int(head[3]), float(gain[:-1]) / 100, float(ps[candidate])),
                    "reported", remark="not corrected",
                )  # fmt: skip
        if line.startswith(" D {"):
            d = json.loads(line[3:])
            rules = {n: d["mae"][f"e_{n}"] for n in ("none", "known", "pace")}
            best = min(rules, key=rules.get)
            for candidate, p in d["p"].items():
                gain = 1 - d["mae"][f"e_{candidate}"] / rules[best]
                add(
                    source, "round 1, later periods", "check", "next difficulty change",
                    "next adjustment", candidate, best, result(period, d["epochs"], gain, p),
                    "reported", remark="not corrected",
                )  # fmt: skip


# --- round 2 ------------------------------------------------------------------


def round_2():
    questions = {
        "F fees": "total fees",
        "G mining power": "mining power",
        "S fall 10%": "fall of 10% or more within the horizon",
        "S fall 20%": "fall of 20% or more within the horizon",
        "V swing": "price swing",
        "R range": "90% range of the price change",
        "P return": "size of the price change",
    }
    a, b = "origins 2019 to 2022", "origins 2023 to December 22, 2026"
    files = (
        ("round-2/results2.json", FIRST),
        (
            "checks/price-record-2011/results2.json",
            "high of November 25, 2011 set to $2.75",
        ),
    )
    for source, run in files:
        data = load(source)
        for r in data:
            for candidate in r["gain"]["A"]:
                picked = candidate == r["chosen"]
                if run != FIRST and not picked:
                    continue
                add(
                    source, "round 2",
                    ("test" if run == FIRST else "repeat") if picked else "candidate",
                    questions[r["target"]], days(r["h"]), candidate, r["best"]["A"],
                    result(
                        "2019-01-01 to 2026-12-22", r["n"]["A"] + r["n"]["B"], None,
                        r["p"][candidate], r["holm"] if picked else None,
                    ),
                    r["confirmed"] if picked else "not chosen", run=run,
                    family_size=len(data) if picked else None,
                    other_periods=[
                        result(a, r["n"]["A"], r["gain"]["A"][candidate],
                               r["pA"] if picked else None, None, r["best"]["A"]),
                        result(b, r["n"]["B"], r["gain"]["B"][candidate],
                               r["pB"] if picked else None, None, r["best"]["B"]),
                    ],
                    remark="chosen on data up to 2018; p for both halves together" if picked else "",
                )  # fmt: skip


# --- round 3 ------------------------------------------------------------------

SIGNALS = {
    "K1": "K1 trend of 28 days",
    "K2": "K2 trend, calm and turbulent days apart",
    "K3": "K3 price gap between two exchanges",
    "K4": "K4 funding rate of futures",
    "K5": "K5 growth of dollar tokens",
    "K6": "K6 net flow to exchanges",
    "K7": "K7 swings expected by option traders",
    "K8": "K8 combination",
}


def direction():
    source = "round-3-direction/results.json"
    data = load(source)
    size = data["family_sizes"]["direction"]
    for r in data["direction"]:
        k7 = r["cand"] == "K7"
        label = {"A": "2020 to 2022", "B": "2023 to December 22, 2026"}
        if k7:
            label = {"A": "2023 to 2024", "B": "2025 to December 22, 2026"}
        both = "2023 to December 22, 2026" if k7 else "2020 to December 22, 2026"
        parts = {k: r["periods"][k] for k in "AB"}
        add(
            source, "round 3, direction", "test", "direction of the price, all days",
            days(r["h"]), SIGNALS[r["cand"]], "best constant guess",
            result(both, sum(v["n"] for v in parts.values()), None, r["p_all"], r["holm_all"]),
            r["pass_all"], family_size=size, edge_points=100 * r["lean_edge_pooled"],
            other_periods=[
                result(label[k], v["n"], v["gain_vs_best_constant"]) for k, v in parts.items()
            ],
            remark="edge: how much more often the price moved as the model leaned",
        )  # fmt: skip
        hits = []
        for k, v in parts.items():
            row = result(label[k], v["n_conf"])
            row["hit_percent"] = (
                number(100 * v["conf_hit"]) if "conf_hit" in v else None
            )
            row["best_constant_percent"] = (
                number(100 * v["conf_best_constant"]) if "conf_hit" in v else None
            )
            hits.append(row)
        edge = r.get("conf_edge_pooled")
        add(
            source, "round 3, direction", "test", "direction of the price, confident days",
            days(r["h"]), SIGNALS[r["cand"]], "best constant call",
            result(both, sum(v["n_conf"] for v in parts.values()), None, r.get("p_conf"), r["holm_conf"]),
            r["pass_conf"], family_size=size, edge_points=None if edge is None else 100 * edge,
            other_periods=hits,
            remark="" if edge is not None else "no confident days; counted with p = 1",
        )  # fmt: skip
    amended = load("round-3-direction/amend2.json")
    for r in amended["direction_1d"]:
        add(
            "round-3-direction/amend2.json", "round 3, direction", "repeat",
            "direction of the price, all days", "1 day", SIGNALS[r["cand"]], "best constant guess",
            result("two halves", r["A"]["n"] + r["B"]["n"]), r["pass_amended"],
            run="one-year weekday rule added", family_size=size,
            other_periods=[result(k, r[k]["n"], r[k]["gain_vs_best_constant"], None, None, r[k]["best"]) for k in "AB"],
            remark="the p-value does not depend on the added rule",
        )  # fmt: skip


TARGETS = {
    "T1": "span between highest and lowest price",
    "T2": "largest fall within 30 days",
    "T3": "difficulty change after the next one",
    "T4": "miners' revenue per unit of mining power",
    "T5": "trading volume on Coinbase",
}


def new_targets():
    source = "round-3-direction/results.json"
    data = load(source)
    size = data["family_sizes"]["targets"]
    periods = {"A": "2020 to 2022", "B": "2023 to December 22, 2026"}

    def question(r):
        text = TARGETS[r["target"][:2]]
        if r["target"].startswith("T4"):
            text += f" in {r['target'][-3:]}"
        return text

    for r in data["targets"]:
        horizon = "two adjustments" if r["h"] == "epoch" else days(r["h"])
        first = (
            "ranked first beforehand"
            if r["dev_winner"]
            else "not ranked first beforehand"
        )
        add(
            source, "round 3, new targets", "test", question(r), horizon, r["cand"],
            r["pooled"]["best_rule"],
            result("2020 to December 22, 2026", r["n"]["A"] + r["n"]["B"], r["pooled"]["gain"], r["p"], r["holm"]),
            r["pass"], family_size=size, remark=first,
            other_periods=[result(v, r["n"][k], r["gain"][k], None, None, r["best_rule"][k]) for k, v in periods.items()],
        )  # fmt: skip
    amended = "round-3-direction/amend2.json"
    for r in load(amended)["targets"]:
        if "gain_amended" in r:
            add(
                amended, "round 3, new targets", "repeat", question(r), "1 day", r["cand"],
                r["pooled_amended"]["best_rule"],
                result("2020 to December 22, 2026", r["n"]["A"] + r["n"]["B"],
                       r["pooled_amended"]["gain"], r["p_amended"], r["holm_amended"]),
                r["pass_amended"], run="one-year rules added", family_size=size,
                other_periods=[result(v, r["n"][k], r["gain_amended"][k], None, None, r["best_rule_amended"][k]) for k, v in periods.items()],
            )  # fmt: skip


NETWORK = {
    "swing 1 d": ("price swing", "1 day"),
    "swing 7 d": ("price swing", "7 days"),
    "range 1 d": ("90% range of the price change", "1 day"),
    "move 4% 1 d": ("move of 4% or more", "1 day"),
    "fall 10% 7 d": ("fall of 10% or more within the horizon", "7 days"),
    "fees 1 d": ("total fees", "1 day"),
    "fees 7 d": ("total fees", "7 days"),
    "Litecoin difficulty": ("next difficulty change of Litecoin", "next adjustment"),
}
UNCHANGED = "unchanged Bitcoin model"


def networks():
    period = "from 2017 to 2020 on, to December 22, 2026"
    round_ = "round 3, other networks"
    runs = (
        ("first-run", "strict-first", "test", FIRST),
        ("amended-run", "strict-amended", "repeat", "flat reference records skipped"),
    )
    for file, strict_file, kind, run in runs:
        source = f"round-3-horizon/{file}.json"
        claims = load(source)["claims"]
        for name, r in claims.items():
            question, horizon = NETWORK[name]
            add(
                source, round_, kind, f"{question}, six coins" if "coins" in r else question,
                horizon, UNCHANGED, r["best_simple_rule"],
                result(period, r.get("days", r.get("count")), r["gain_percent"] / 100, r["p"], r["p_holm"]),
                r["passed"], run=run, family_size=len(claims),
                remark="decisive run" if run == FIRST else "corrected with the first result known",
            )  # fmt: skip
            for coin, v in r.get("coins", {}).items():
                add(
                    source, round_, "check", f"{question}, {coin}", horizon, UNCHANGED,
                    v["best_simple_rule"],
                    result(f"{v['first_day']} to 2026-12-22", v["days"], v["gain_percent"] / 100, v["p_newey_west"]),
                    "reported", run=run, remark="single coin, not corrected",
                )  # fmt: skip
        source = f"round-3-horizon/{strict_file}.json"
        strict = load(source)
        corrected = strict["holm_over_8_with_stricter_rules"]
        for name in ("range 1 d", "move 4% 1 d", "fall 10% 7 d"):
            question, horizon = NETWORK[name]
            views = strict[name]["pooled"]["with_one_year_rules"]
            v = views["all"]
            add(
                source, round_, "repeat", f"{question}, six coins", horizon, UNCHANGED,
                v["best_simple_rule"],
                result(period, v["days"], v["gain_percent"] / 100, v["p"], corrected[name]),
                bool(v["gain_percent"] > 0 and corrected[name] < 0.05),
                run=("one-year rules added" if run == FIRST else f"{run}; one-year rules added"),
                family_size=len(corrected),
                other_periods=[
                    result(k, views[k]["days"], views[k]["gain_percent"] / 100, views[k]["p"], None, views[k]["best_simple_rule"])
                    for k in ("before 2023", "since 2023")
                ],
            )  # fmt: skip


REACH = {
    "swing": "price swing",
    "range": "90% range of the price change",
    "fall A": "fall of 10% or more within the horizon",
    "fall B": "fall within the horizon, threshold grows",
    "fees": "total fees",
    "difficulty": "next difficulty change",
}


def reach():
    source = "round-3-horizon/part1.json"
    data, before = load(source), load("round-3-horizon/part1-first-run.json")
    for target, question in REACH.items():
        for period, r in data[target].items():
            curve = r.get("lead", r)["by_step"]
            old = before[target][period]
            if curve != old.get("lead", old)["by_step"]:
                raise SystemExit(f"the two runs differ: {target}, {period}")
            for step, v in curve.items():
                band = "[{:.1f}, {:.1f}]".format(*(100 * x for x in v["band95"]))
                horizon = days(int(step))
                if target == "difficulty":
                    horizon += " before the adjustment"
                add(
                    source, "round 3, horizon", "description", question, horizon,
                    "seven-day form of the model", v["best_rule"],
                    result(period, v["n"], v["gain"]), v["state"],
                    remark=f"95% band over all horizons {band}",
                )  # fmt: skip


def adaptive():
    source = "round-3-adaptive/results.json"
    data = load(source)
    questions = {
        "M": ("move of 4% or more", "1 day"),
        "R": ("90% range of the price change", "1 day"),
        "S": ("fall of 10% or more within the horizon", "7 days"),
    }
    labels = {
        "choice BTC 2016-2022": "choice: Bitcoin 2016-07 to 2022-12",
        "test 1 BTC 2023-2026": "Bitcoin 2023 to December 22, 2026",
        "test 2 ETH+LTC": "Ether and Litecoin",
    }
    for key, (question, horizon) in questions.items():
        r = data[key]
        for candidate, v in r["comparison"]["pooled"].items():
            picked = candidate == r["chosen"]
            parts = []
            for name, label in labels.items():
                x = r["comparison"][name][candidate]
                parts.append(
                    result(
                        label,
                        sum(x["origins"]),
                        x["gain_percent"] / 100,
                        x["p"],
                        None,
                        x["best_rule"],
                    )
                )
            name = (
                "present model" if candidate == "present" else f"adaptive, {candidate}"
            )
            add(
                source, "round 3, adaptive versions", "test" if picked else "candidate",
                question, horizon, name, v["best_rule"],
                result("Bitcoin, Ether and Litecoin together", sum(v["origins"]), v["gain_percent"] / 100,
                       v["p"], r["verdict"]["holm_p"] if picked else None),
                r["verdict"]["result"] == "passes" if picked else "not chosen",
                family_size=3 if picked else None, other_periods=parts,
                remark=f"corrected p with block bootstrap {r['verdict']['holm_p_bootstrap']:.4g}" if picked else "",
            )  # fmt: skip
    source = "round-3-adaptive/posthoc.json"
    for check, values in load(source).items():
        for key, v in values.items():
            question, horizon = questions[key]
            name = (
                "present model"
                if check.startswith("present")
                else f"adaptive, {data[key]['chosen']}"
            )
            add(
                source, "round 3, adaptive versions", "check", question, horizon, name,
                "best simple rule",
                result("Bitcoin, Ether and Litecoin together", None, v["gain_percent"] / 100, v["p"], v["holm_p"]),
                bool(v["gain_percent"] > 0 and v["holm_p"] < 0.05), family_size=3, remark=check,
            )  # fmt: skip


# --- checks of rounds 1 and 2, and of volume and span ---------------------------

STRESS = {
    "V1": ("price swing", "1 day", "V3 +falls"),
    "V5": ("price swing", "1 day", "V5 average"),
    "V7": ("price swing", "7 days", "V3 +falls"),
    "P": ("size of the price change", "7 days", "P1 momentum"),
    "R": ("90% range of the price change", "1 day", "model on V3 +falls"),
    "L3": ("move of 3% or more", "1 day", "model"),
    "L4": ("move of 4% or more", "1 day", "model"),
    "L5": ("move of 5% or more", "1 day", "model"),
    "D": ("next difficulty change", "next adjustment", "D2"),
    "F1": ("total fees", "1 day", "F3"),
    "F7": ("total fees", "7 days", "F1"),
    "S7": ("fall of 7% or more within the horizon", "7 days", "S1"),
    "S10": ("fall of 10% or more within the horizon", "7 days", "S1"),
    "S15": ("fall of 15% or more within the horizon", "7 days", "S1"),
}
PLACES = {"CB": "Coinbase", "BS": "Bitstamp", "raw": "Coinbase without repair"}


def stress_rounds_1_and_2():
    folder = "checks/rounds-1-and-2"
    files = (
        ("blind-scores.csv", "program written from the description alone"),
        ("matched-scores.csv", "exact formulas"),
        ("matched-loo.csv", "one year left out"),
        ("matched4y-scores.csv", "trained on four years only"),
    )
    for file, check in files:
        with (HERE / folder / file).open(newline="") as handle:
            for r in csv.DictReader(handle):
                place, _, name = r[""].rpartition(":")
                name, _, year = name.partition("-")
                half = name[-1] if name[-1] in "AB" else ""
                question, horizon, model = STRESS[
                    name.removesuffix(half) if half else name
                ]
                adjusted = {k: r[k] for k in ("pAdj", "pAdjCB", "pAdjBS") if r.get(k)}
                corrected = float(adjusted["pAdj"]) if "pAdj" in adjusted else None
                remark = f"{check} ({year})" if year else check
                if len(adjusted) == 2:
                    corrected = max(map(float, adjusted.values()))
                    remark += "; larger corrected p of the two exchanges"
                period = (
                    "2019 to December 22, 2026"
                    if name[0] in "FS"
                    else "2016-07-01 to 2022-12-31"
                )
                period = {"A": "2019 to 2022", "B": "2023 to December 22, 2026"}.get(
                    half, period
                )
                gain = float(r["gain"]) / 100
                more = {}
                if r.get("mbb"):
                    more = {
                        "other_periods": [
                            result(
                                "block bootstrap",
                                None,
                                gain,
                                float(r["mbb"]),
                                float(r["mbbAdj"]) if r.get("mbbAdj") else None,
                            )
                        ]
                    }
                add(
                    f"{folder}/{file}", "rounds 1 and 2, second program", "check",
                    question, horizon, f"{model}, {PLACES[place]}" if place else model, r["best"],
                    result(period, int(r["n"]), gain, float(r["p"]), corrected),
                    "reported" if corrected is None else bool(gain > 0 and corrected < 0.05),
                    remark=remark, **more,
                )  # fmt: skip


def one_year_rules():
    folder = "checks/one-year-rules"
    names = {"range": "90% range of the price change", "move": "move of 4% or more"}
    for key, v in load(f"{folder}/year_benchmark.json").items():
        exchange, period, target = key.split()
        if target in names:
            add(
                f"{folder}/year_benchmark.json", "rounds 1 and 2, one-year rules", "check",
                names[target], "1 day", f"published model, {exchange.capitalize()}", v["new_best"],
                result(period.replace("..", " to "), v["n"], v["new_gain"] / 100, v["new_p"]),
                "reported", remark=f"without one-year rules {v['old_gain']}%, p = {v['old_p']}",
            )  # fmt: skip
    for key, (old, new) in load(f"{folder}/year_benchmark2.json").items():
        *exchange, target, horizon, period = key.split()
        add(
            f"{folder}/year_benchmark2.json", "rounds 1 and 2, one-year rules", "check",
            {"swing": "price swing", "fees": "total fees"}[target], days(int(horizon)),
            ", ".join(["published model", *(x.capitalize() for x in exchange)]), new["best_simple_rule"],
            result(period.replace("-", " to "), new["count"], new["error_reduction_percent"] / 100, new["p_value"]),
            "reported", remark="also against 90-day and one-year averages; without them "
            f"{old['error_reduction_percent']:.2f}%, p = {old['p_value']:.2g}",
        )  # fmt: skip


def stress_volume_and_span():
    source = "checks/round-3-audit/stress.txt"
    pattern = re.compile(
        r"(span|CB|BS) (\d) (\w\d) (\w+) (\w+) full \[(.+?)\] min \[(.+?)\] maxp (\S+) drop (\d+)"
    )
    for m in pattern.finditer((HERE / source).read_text()):
        where, horizon, model, short, annual, full, lowest, worst, _ = m.groups()
        a, b, p = map(float, full.split())
        question = (
            TARGETS["T1"] if where == "span" else f"trading volume on {PLACES[where]}"
        )
        remark = (
            "trained on four years only" if short == "True" else "all earlier years"
        )
        if annual == "True":
            remark += "; one-year rules added"
        if short == "False":
            low = " and ".join(f"{float(x):.1f}%" for x in lowest.split())
            remark += f"; with any one year left out at least {low}, p at most {float(worst):.2g}"
        add(
            source, "round 3, audit", "check", question, days(int(horizon)), model,
            "best simple rule", result("2020 to December 22, 2026", None, None, p), "reported",
            other_periods=[result("2020 to 2022", None, a / 100), result("2023 to December 22, 2026", None, b / 100)],
            remark=remark,
        )  # fmt: skip


# --- later checks of December 23, 2026 ----------------------------------------


def fall_one_year():
    source = "checks/one-year-rules/fall-one-year.json"
    for period, v in load(source).items():
        new = v["with_one_year_rules"]
        add(
            source, "rounds 1 and 2, one-year rules", "check",
            "fall of 10% or more within the horizon", "7 days", "published model",
            new["best_simple_rule"],
            result(period.replace("..", " to "), new["count"], new["error_reduction_percent"] / 100, new["p_value"]),
            "reported", remark=f"without one-year rules {v['error_reduction_percent']:.2f}%, p = {v['p_value']:.2g}",
        )  # fmt: skip


# --- round 4 ------------------------------------------------------------------

ROUND_4 = {
    "S1": ("price swing", "1 day"),
    "S7": ("price swing", "7 days"),
    "Q1": ("90% range of the price change", "1 day"),
    "F7": ("fall of 10% or more within the horizon", "7 days"),
    "M1": ("price swing of a typical day", "1 day"),
    "M7": ("price swing of a typical day", "7 days"),
    "V5": ("loss limit at 5% with the mean loss beyond it", "1 day"),
    "V1": ("loss limit at 1% with the mean loss beyond it, six coins", "1 day"),
    "D5": ("difficulty falls by 5% or more", "next adjustment"),
    "B7": ("a day with fewer than 115 blocks within the horizon", "7 days"),
    "C1": ("size of the price change", "1 day"),
    "C7": ("size of the price change", "7 days"),
    "C30": ("size of the price change", "30 days"),
    "D1": ("direction of the price, all days", "1 day"),
    "D7": ("direction of the price, all days", "7 days"),
    "D30": ("direction of the price, all days", "30 days"),
}
CANDIDATES_4 = {
    "N1": "N1 network on the inputs of the published models",
    "N2": "N2 network on 64 days with their hours",
    "N3": "N3 as N2, trained on six coins",
    "N4": "N4 half the correction of the best network",
    "G1": "G1 financial stress",
    "G2": "G2 interest rates and dollar",
    "G3": "G3 calendar of announcements",
    "G4": "G4 all signals, shrunk",
    "P1": "P1 liquidity",
    "P2": "P2 real interest rate and dollar",
    "P3": "P3 change of stress",
    "P4": "P4 all signals, shrunk",
}
A_4, B_4 = "2020 to 2022", "2023 to December 22, 2026"
AB_4 = "2020 to December 22, 2026"
NOT_CONFIRMED = "gain not confirmed by the rule of the plan: this network failed the control with shuffled outcomes for the range and for the typical swing over seven days"
BUILT_ON_N2 = "gain not confirmed: this is half the correction of N2, which failed the control with shuffled outcomes"
UNCONFIRMED = (
    "N N2 S1",
    "N N3 S1",
    "N N2 M1",
    "N N2 M7",
    "N N3 M1",
    "N N3 M7",
    "N N4 M7",
)
TYPICAL = "planned with a verdict, but outside the family of 16; a linear correction found afterward does as well on Bitcoin, but failed on five other coins"


def round_4_row(
    lane,
    code,
    target,
    name,
    kind,
    source,
    rule,
    n,
    gains,
    published,
    p,
    verdict,
    **more,
):
    """gains and published: (both periods, 2020-2022, since 2023); p: (rules, published, better)."""
    question, horizon = ROUND_4[target]
    unit = "hundredths of the FZ0 score" if target in ("V5", "V1") else "percent"
    share = [None] * 3 if unit != "percent" else [x / 100 for x in gains]
    fields = {
        "code": f"{lane} {code} {target}",
        "gain_unit": unit,
        "gains_over_simple_rule": [number(x) for x in gains],
        "gains_over_published_model": published and [number(x) for x in published],
        "p_against_simple_rules": number(p[0]),
        "p_against_published_model": number(p[1]),
        "p_better": number(p[2]),
    }
    part = {"N": "networks", "R": "risk models", "G": "economic data"}[lane]
    add(
        source, f"round 4, {part}", kind, question, horizon, name, rule,
        result(AB_4, n[0], share[0], p[0]), verdict, extra=fields,
        other_periods=[result(A_4, n[1], share[1]), result(B_4, n[2], share[2])], **more,
    )  # fmt: skip


def round_4_networks():
    source = "round-4-neural/results-first-run.json"
    keys = ("A+B", "A", "B")
    for code, targets in load(source)["candidates"].items():
        for target in ("S1", "S7", "Q1", "F7", "M1", "M7"):
            r = targets[target]
            loss, main = r["mean_loss"], "verdict" in r
            remark = "" if main else TYPICAL
            if f"N {code} {target}" in UNCONFIRMED:
                reason = BUILT_ON_N2 if code == "N4" else NOT_CONFIRMED
                remark = "; ".join(filter(None, (remark, reason)))
            round_4_row(
                "N", code, target, CANDIDATES_4[code], "test" if main else "side test",
                source, loss["A+B"]["best_rule"], [r["cases"][k] for k in keys],
                [loss[k]["gain_vs_best_rule_percent"] for k in keys],
                [loss[k]["gain_vs_present_percent"] for k in keys],
                (r["p_rules"], r["p_present"], r["p_better"]),
                r["verdict"] if main else r["verdict_outside_family"],
                remark=remark, family_size=16 if main else None,
            )  # fmt: skip


def round_4_risk():
    source = "round-4-risk/results.json"
    data, keys = load(source), ("AB", "A", "B")
    for target, verdict in data["verdicts"].items():
        part = data[target]["six_coins"] if target == "V1" else data[target]
        for name, r in part["candidates"].items():
            picked = name == verdict["candidate"]
            round_4_row(
                "R", name, target, name, "test" if picked else "candidate", source,
                part["best_rule"]["AB"], [part["n"][k] for k in keys],
                [r["gain_rule"][k] for k in keys], [r["gain_present"][k] for k in keys],
                (r["p_rules"], r["p_present"], r["p_better"]),
                verdict["verdict"] if picked else "not chosen",
                remark="chosen on the years up to 2019" if picked else "",
                family_size=len(data["verdicts"]) if picked else None,
            )  # fmt: skip


def round_4_economy():
    source = "round-4-global/results-first-run.json"
    keys = ("AB", "A", "B")
    for target, e in load(source)["tests"].items():
        for code, r in e["models"].items():
            published = "gain_present" in r
            round_4_row(
                "G", code, target, CANDIDATES_4[code], "test", source, e["best_rule"]["AB"],
                [e["n"][k] for k in keys], [r["gain_rule"][k] for k in keys],
                [r["gain_present"][k] for k in keys] if published else None,
                (r["p_rules"], r["test_present"]["p"] if published else None, r["p_all"]),
                r["verdict"], family_size=40,
                remark="" if published else "there is no published model for the price",
            )  # fmt: skip


def stored_corrections():
    """Corrected p-values as the programs of round 4 wrote them, to compare with ours."""
    out = {}
    for code, targets in load("round-4-neural/results-first-run.json")[
        "candidates"
    ].items():
        for target in ("S1", "S7", "Q1", "F7"):
            r = targets[target]
            out[f"N {code} {target}"] = r["holm_p_better"], r["holm_p_rules"]
    for target, v in load("round-4-risk/results.json")["verdicts"].items():
        out[f"R {v['candidate']} {target}"] = v["holm_better"], v["holm_useful"]
    for target, e in load("round-4-global/results-first-run.json")["tests"].items():
        for code, r in e["models"].items():
            out[f"G {code} {target}"] = r["holm_all"], r["holm_rules"]
    return out


def of_round_4(kind):
    return [r for r in ROWS if r["round"].startswith("round 4") and r["kind"] == kind]


def correct_round_4():
    """Both questions, corrected within each part and over all tests of the round."""
    rows, stored = of_round_4("test"), stored_corrections()
    if len(rows) != 63:
        raise SystemExit(f"round 4 has {len(rows)} tests, not 63")
    fields = (
        ("p_better", "p_better_corrected"),
        ("p_against_simple_rules", "p_against_simple_rules_corrected"),
    )
    for k, (raw, name) in enumerate(fields):
        whole = holm({r["code"]: r[raw] for r in rows})
        for part in {r["round"] for r in rows}:
            mine = [r for r in rows if r["round"] == part]
            corrected = holm({r["code"]: r[raw] for r in mine})
            for r in mine:
                r[f"{name}_in_part"] = number(corrected[r["code"]])
                r[f"{name}_over_63"] = number(whole[r["code"]])
                if abs(corrected[r["code"]] - stored[r["code"]][k]) > 2e-4:
                    raise SystemExit(f"{r['code']}: correction differs from the result")
    for r in rows:
        r["p_corrected"] = r["p_against_simple_rules_corrected_in_part"]


def other_coins():
    """The follow-up: the linear correction on five coins, two tests with their own correction."""
    source = "round-4-coins/results.json"
    round_ = "follow-up to round 4, other coins"
    name, base = "linear correction", "published model aimed at the typical day"
    tests = load(source)["tests"]
    corrected = holm({k: v["largest_p"] for k, v in tests.items()})
    for (horizon, r), target in zip(tests.items(), ("M1", "M7"), strict=True):
        question = ROUND_4[target][0]
        gains_ = r["gain_of_uncorrected_loss_percent"]
        rules = [k for k in r["p"] if k != "uncorrected"]
        best = min(rules, key=lambda k: gains_[k]["both"])
        periods = {"to 2022": "2021 to 2022", "since 2023": B_4}
        if corrected[horizon] != r["p_corrected_2"]:
            raise SystemExit("the correction of the follow-up differs from the result")

        def three(key, table=gains_):
            return [table[key][k] for k in ("both", "to 2022", "since 2023")]

        add(
            source, round_, "test", f"{question}, five coins", horizon, name, best,
            result("2021 to December 2026", r["days"], None, r["largest_p"], corrected[horizon]),
            r["verdict"] == "passed", family_size=len(tests),
            other_periods=[result(v, None) for v in periods.values()],
            remark="found on Bitcoin after the tests of round 4; this plan was written before it was tried on other coins",
            extra={
                "gain_unit": "percent of the error without the correction",
                "gains_over_simple_rule": three(best),
                "gains_over_published_model": three("uncorrected"),
                "p_against_simple_rules": number(max(r["p"][k] for k in rules)),
                "p_against_published_model": number(r["p"]["uncorrected"]),
                "p_better": number(r["largest_p"]),
            },
        )  # fmt: skip
        for coin, v in r["coins"].items():
            add(
                source, round_, "check", f"{question}, {coin.upper()}", horizon, name, base,
                result(f"{v['first_day']} to December 2026", v["days"], v["gain_percent"]["both"] / 100, v["p_uncorrected"]),
                "reported", remark="single coin, not corrected; here the opponent is the published model",
            )  # fmt: skip
        add(
            source, round_, "check", f"{question}, five coins", horizon,
            "linear correction with the coefficients of Bitcoin", base,
            result("2021 to December 2026", r["days"], gains_["bitcoin coefficients"]["both"] / 100, r["p_bitcoin_coefficients"]),
            "reported", remark="planned without a verdict; here the opponent is the published model",
        )  # fmt: skip


def linear_correction():
    """Found after the results: a linear correction of the published forecast of a typical day."""
    source = "checks/round-4-second-program/explore_median2.txt"
    pattern = re.compile(
        r"^(M\d) (.+?)\s+\{'A': (\S+), 'B': (\S+), 'A\+B': (\S+)\} p (\S+)", re.M
    )
    for target, inputs, a, b, both, p in pattern.findall((HERE / source).read_text()):
        question, horizon = ROUND_4[target]
        add(
            source, "round 4, second program", "check", question, horizon,
            f"linear correction, {inputs}", "published model aimed at the typical day",
            result(AB_4, None, float(both) / 100, float(p)), "reported",
            other_periods=[result(A_4, None, float(a) / 100), result(B_4, None, float(b) / 100)],
            remark="found after the results; here the opponent is the published model",
        )  # fmt: skip


def print_round_4():
    """The same lines as checks/round-4-second-program/check_all.txt, from the register."""
    tests, side = of_round_4("test"), of_round_4("side test")
    better = {r["code"]: r["p_better"] for r in tests}
    useful = {r["code"]: r["p_against_simple_rules"] for r in tests}
    typical = {r["code"]: r["p_better"] for r in side}

    def show(p, corrected, names):
        return [(k, f"raw {p[k]:.4f}", f"Holm {corrected[k]:.3f}") for k in names]

    # Earlier tests count as tests with p = 1, which is the mildest case for round 4.
    earlier = {f"earlier {i}": 1.0 for i in range(190)}
    print("tests", len(better), len(useful))
    for name, p in (("better", better), ("useful", useful)):
        for more in ({}, earlier):
            h = holm(p | more)
            order = sorted(p, key=p.get)
            low = [k for k in order if h[k] < 0.05]
            print(
                f"{name}, {len(h)} tests: smallest {show(p, h, order[:8])} | below 0.05: {low}"
            )
    for more in ({}, earlier):
        h = holm(better | typical | more)
        order = sorted(typical, key=typical.get)
        print(f"with the 8 typical-day tests, {len(h)}: {show(typical, h, order)}")


# --- round 5 --------------------------------------------------------------------

CANDIDATES_5 = {
    "C1": "C1 best single network, chosen again every year",
    "C2": "C2 average of six networks",
    "C3": "C3 average of six networks and nine statistical models",
    "C4": "C4 small network that weights nine statistical models",
    "C5": "C5 like C3, with its level corrected every day",
    "C6": "C6 large network, trained on 17 coins",
}
SWING_5, FINE_5 = "price swing", "price swing, measured from five-minute prices"
MIX_5, FINE_ROUND_5 = "round 5, swings", "round 5, swings from five-minute prices"
INDEX_5, VALUE_5 = "round 5, option index", "round 5, value of a better forecast"
MEMORY_5 = "follow-up to round 5, shorter memory"
NOT_THE_NETWORKS = "the nine statistical models alone gain 7.6%, so the gain is not due to the networks"


def round_5_networks():
    """24 tests in two families, and two tests with the option index since 2023."""
    source, keys = "round-5-networks/results-first-run.json", ("A+B", "A", "B")
    data = load(source)
    for name, round_, question in (
        ("gk", MIX_5, SWING_5),
        ("rv", FINE_ROUND_5, FINE_5),
    ):
        rows = data["verdicts"][name]
        better = holm({(r["procedure"], r["head"]): r["p_better"] for r in rows})
        useful = holm({(r["procedure"], r["head"]): r["p_rules"] for r in rows})
        for r in rows:
            key, published = (r["procedure"], r["head"]), r["vs_present"]
            if abs(better[key] - r["holm_better"]) > 2e-4:
                raise SystemExit(f"{key}: correction differs from the result")
            over_rule = [r["vs_best_rule"][k] for k in keys]
            extra = {
                "code": f"{r['procedure']} {r['head']}",
                "gain_unit": "percent",
                "gains_over_simple_rule": [number(x) for x in over_rule],
                "gains_over_published_model": [
                    number(published["gain"][k]) for k in keys
                ],
                "p_against_simple_rules": number(r["p_rules"]),
                "p_against_published_model": number(published["p"]),
                "p_better": number(r["p_better"]),
                "p_better_corrected_in_family": number(better[key]),
            }
            if name == "rv":
                har = r["vs_HAR-RV"]
                extra["gains_over_regression"] = [number(har["gain"][k]) for k in keys]
                extra["p_against_regression"] = number(har["p"])
            horizon = days(int(r["head"][2:]))
            add(
                source, round_, "test", question, horizon, CANDIDATES_5[r["procedure"]],
                r["best_rule"]["A+B"].removeprefix("rule: "),
                result(AB_4, r["cases"]["A+B"], over_rule[0] / 100, r["p_rules"], useful[key]),
                r["verdict"], family_size=len(rows), extra=extra,
                other_periods=[result(w, r["cases"][k], r["vs_best_rule"][k] / 100) for w, k in ((A_4, "A"), (B_4, "B"))],
                remark=NOT_THE_NETWORKS if r["verdict"] == "better" else "",
            )  # fmt: skip
    corrected = holm({r["head"]: r["p_better"] for r in data["C7"]})
    for r in data["C7"]:
        rules = {k: v for k, v in r.items() if k.startswith("vs rule: ")}
        best = min(rules, key=lambda k: rules[k]["gain_B"])
        largest = max(v["p"] for v in rules.values())
        add(
            source, INDEX_5, "test", SWING_5, days(int(r["head"][2:])),
            "C7 C3 combined with the option index", best.removeprefix("vs rule: "),
            result(B_4, r["cases"], rules[best]["gain_B"] / 100, largest), r["verdict"],
            family_size=len(data["C7"]), remark="failed against a regression with the same index",
            extra={
                "code": f"C7 {r['head']}",
                "gain_unit": "percent",
                "gains_over_published_model": [number(r["vs published formula"]["gain_B"])],
                "p_against_published_model": number(r["vs published formula"]["p"]),
                "gains_over_regression": [number(r["vs HAR + DVOL"]["gain_B"])],
                "p_against_regression": number(r["vs HAR + DVOL"]["p"]),
                "p_better": number(r["p_better"]),
                "p_better_corrected_in_family": number(corrected[r["head"]]),
            },
        )  # fmt: skip


def round_5_value():
    """Four tests of money: how much bitcoin to hold, decided by a swing forecast."""
    source = "round-5-value/decision.json"
    tests = load(source)["tests"]
    corrected = holm({k: t["raw"] for k, t in enumerate(tests)})
    names = {
        "synthetic5": "artificial forecast with a 5% lower error",
        "HAR two regimes": "regression with two market states",
        "Average": "average of eight statistical models",
    }
    for k, t in enumerate(tests):
        rule, more = t["best_rule"]["AB"], t["comparisons"]
        if abs(corrected[k] - t["holm"]) > 1e-9:
            raise SystemExit(
                "the correction of the value tests differs from the result"
            )
        add(
            source, VALUE_5, "test", "yearly return of a rule that holds bitcoin by the swing forecast",
            days(t["h"]), names[t["candidate"]], rule,
            result(AB_4, None, None, t["raw"], t["holm"]), bool(t["pass"]), family_size=len(tests),
            remark="simple yearly return after costs of 0.10% per trade; 40% risk target, no borrowing",
            extra={
                "code": f"V {t['candidate']} {t['h']}",
                "gain_unit": "percentage points of yearly return",
                "net_return_percent": [number(100 * t["net"][x]) for x in ("AB", "A", "B")],
                "gains_over_simple_rule": [number(100 * more[rule][y]) if y == "gain" else number(100 * more[rule]["periods"][y]) for y in ("gain", "A", "B")],
                "gains_over_published_model": [number(100 * more["model"][y]) if y == "gain" else number(100 * more["model"]["periods"][y]) for y in ("gain", "A", "B")],
                "p_against_published_model": number(more["model"]["p"]),
                "p_against_cash": number(more["cash"]["p"]),
                "p_better": number(t["raw"]),
            },
        )  # fmt: skip


def correct_round_5():
    """One correction over all 30 planned tests of the round."""
    rows = [r for r in ROWS if r["round"] in (MIX_5, FINE_ROUND_5, INDEX_5, VALUE_5)]
    if len(rows) != 30:
        raise SystemExit(f"round 5 has {len(rows)} tests, not 30")
    whole = holm({r["code"]: r["p_better"] for r in rows})
    for r in rows:
        r["p_better_corrected_over_30"] = number(whole[r["code"]])


def shorter_memory():
    """The follow-up: the published formula, but fitted to recent years only."""
    source = "round-5-memory/run-log.txt"
    text = (HERE / source).read_text()
    for head, horizon in (("gk1", "1 day"), ("gk7", "7 days")):

        def find(pattern, head=head):
            return re.search(pattern.format(head), text, re.M).groups()

        a, b, both, p = map(
            float, find(r"^BTC {} short: A (\S+) B (\S+) A\+B (\S+) p (\S+)$")
        )
        gain, p_coins, positive = map(
            float, find(r"^five coins together {}: (\S+)% p (\S+), positive (\d) of 5$")
        )
        verdict, holm_bitcoin, holm_coins = find(
            r"^VERDICT {} (\w+) Holm Bitcoin (\S+), coins (\S+)$"
        )
        coins = re.findall(rf"^(\w{{3}}) {head}: (\S+)% p (\S+) days (\d+)", text, re.M)
        name, base = (
            "published formula, fitted to the last one, two and four years",
            "published formula, fitted to all years",
        )
        add(
            source, MEMORY_5, "test", f"{SWING_5}, Bitcoin and five coins", horizon, name, base,
            result("2020 to December 2026", None, None, p_coins, float(holm_coins)), verdict, family_size=2,
            remark="had to pass on Bitcoin and on the five coins together; p is that of the coins",
            extra={
                "gain_unit": "percent of the error of the published formula",
                "gains_on_bitcoin": [both, a, b],
                "p_on_bitcoin": p,
                "p_on_bitcoin_corrected": float(holm_bitcoin),
                "gain_on_five_coins": gain,
                "coins_with_a_gain": int(positive),
            },
        )  # fmt: skip
        for coin, g, q, n in coins:
            add(
                source, MEMORY_5, "check", f"{SWING_5}, {coin.upper()}", horizon, name, base,
                result("to December 2026", int(n), float(g) / 100, float(q)), "reported",
                remark="single coin, not corrected; here the opponent is the published formula",
            )  # fmt: skip


# --- output -------------------------------------------------------------------


def percent(x):
    return "–" if x is None else f"{x:+.1f}%".replace("-", "−")


def small(p):
    if p is None:
        return "–"
    return "< 0.001" if p < 0.001 else f"{p:.3f}" if p < 0.1 else f"{p:.2f}"


def gains(r):
    """Gain of the main period, then the others; hit rates for the confident days."""
    if any("hit_percent" in x for x in r["other_periods"]):
        return (
            "edge –"
            if r["edge_points"] is None
            else f"edge {r['edge_points']:+.1f} points".replace("-", "−")
        )
    parts = [r["gain_percent"], *(x["gain_percent"] for x in r["other_periods"])]
    text = " / ".join(percent(x) for x in parts if x is not None)
    if r["edge_points"] is not None:
        text += f"; edge {r['edge_points']:+.1f} points".replace("-", "−")
    return text or "–"


def triple(r, name):
    """Gain over both periods, then 2020 to 2022, then since 2023."""
    values = r[name]
    if values is None:
        return "–"
    if r["gain_unit"].startswith("percent"):
        return " / ".join(percent(x) for x in values)
    return " / ".join(f"{x:+.1f}".replace("-", "−") for x in values)


def fine(r, name):
    """As triple(), with the two decimals that the result file of the follow-up holds."""
    return " / ".join(f"{x:+.2f}%".replace("-", "−") for x in r[name])


def line_4(r):
    """One test of round 4. The published model is the opponent that decides."""
    star = "\\*" if r["code"] in UNCONFIRMED else ""
    p = [r["p_against_simple_rules"], r["p_against_published_model"], r["p_better"]]
    if r["kind"] == "test":
        p += [r["p_better_corrected_in_part"], r["p_better_corrected_over_63"]]
    cells = [
        f"{r['question']}, {r['horizon']}: {r['candidate']}",
        triple(r, "gains_over_simple_rule"),
        triple(r, "gains_over_published_model"),
        " / ".join(small(x) for x in p[:2]),
        " / ".join(small(x) for x in p[2:]),
        r["verdict"] + star,
    ]
    return "| " + " | ".join(cells) + " |"


def line(r, rule=True):
    first = f"{r['question']}, {r['horizon']}: {r['candidate']}"
    p = f"{small(r['p'])} / {small(r['p_corrected'])}"
    return f"| {first} | {r['simple_rule'] if rule else r['run']} | {gains(r)} | {p} | {r['verdict']} |"


HEAD = "| {} | {} | Gain | p / corrected | Verdict |\n|---|---|---|---|---|"
HEAD_4 = "| Test | Against the best simple rule | Against the published model | p: rules / published | {} | Verdict |\n|---|---|---|---|---|---|"
PARTS_4 = (
    ("round 4, networks", "Four neural networks that correct the published forecasts, for four questions. N4 contains N1 for the one-day swing and N2 for the others. The corrections are for 16 and for 63 tests. The star marks two verdicts that the plan calls not confirmed, because a control failed ([KNOWN-ISSUES](KNOWN-ISSUES.md))."),
    ("round 4, risk models", "One candidate per question, chosen on the years up to 2019; the others are in the JSON file. The corrections are for 7 and for 63 tests. For the two loss limits, the gain is a difference of the score in hundredths, not a percentage. “Published model” means our present approach. For the loss limits, it is the swing forecast combined with past surprises. For difficulty, it is the block pace read as yes or no; for slow days, it is chance at 144 blocks a day."),
    ("round 4, economic data", "Four sets of data for the four questions of the networks, and four sets for the price. We publish no model for the price, so the price is compared with constant guesses only. The corrections are for 40 and for 63 tests."),
)  # fmt: skip
SECTIONS = (
    ("first comparison", FIXED, "repeat", "Gains: February 17 to December 6, 2026, then the earlier period. The numbers use the corrected price of November 13, 2026, as the paper does. The first run gave the same verdicts; its rows are in the JSON file. The p-values are corrected within each question: 15 tests of the price change, nine of swings, two of ranges, four of large moves and six of difficulty. The comparison of price bands from one starting day has no test; it is in the JSON file only."),
    ("round 1, development", FIRST, "test", "One candidate per target, chosen on 2023 and 2024. Gains: February 17 to December 6, 2026, then January 2025 to February 17, 2026. p is that of the last period. The plan asked for significance in both periods. The program did not correct its p-values; the correction for 12 tests was added for this register."),
    ("round 1, confirmation", None, None, "Seven claims on July 2016 to December 2022, in three runs. The first run contained two tiny trades at $0.06 on one day of 2017, which decided the swing and range tests. A claim counts as confirmed only if it passed both later runs. V5 and V1 had been chosen before; V3 had not."),
    ("round 2", FIRST, "test", "One candidate per target, chosen on data up to 2018. Gains: 2019 to 2022, then 2023 to December 22, 2026. p covers both halves and is corrected for 12 tests."),
    ("round 3, direction", FIRST, "test", "Eight signals, three horizons, two questions. Gains: Brier score against the best constant guess in 2020 to 2022 and in 2023 to December 22, 2026 (K7: 2023 to 2024 and from 2025). The edge says how many points more often the price moved as the model leaned than past frequencies imply. All 48 p-values are corrected together."),
    ("round 3, new targets", FIRST, "test", "Gains: both halves together, then 2020 to 2022 and 2023 to December 22, 2026. All 16 p-values are corrected together."),
    ("round 3, other networks", None, None, "The unchanged Bitcoin models on Ether, Litecoin, XRP, Bitcoin Cash, Ethereum Classic and Stellar. Eight claims, corrected together. The first run decides. The other runs were made with its result known."),
    ("round 3, adaptive versions", FIRST, "test", "One of five versions per target, chosen on Bitcoin 2016 to 2022. Gains: Bitcoin, Ether and Litecoin together, then the years of the choice, Bitcoin since 2023, and the two other coins. Corrected for three tests. A pass means better than the simple rules, not better than the present model."),
)  # fmt: skip


def line_5(r, regression):
    """One test of round 5: gains against the opponents, then the p-values."""
    cells = [f"{r['question']}, {r['horizon']}: {r['candidate']}"]
    if not regression:
        cells.append(triple(r, "gains_over_simple_rule"))
    cells.append(triple(r, "gains_over_published_model"))
    if regression:
        cells.append(triple(r, "gains_over_regression"))
        cells.append(
            f"{small(r['p_against_published_model'])} / {small(r['p_against_regression'])}"
        )
    else:
        cells.append(
            f"{small(r['p_against_simple_rules'])} / {small(r['p_against_published_model'])}"
        )
    p = (
        r["p_better"],
        r["p_better_corrected_in_family"],
        r["p_better_corrected_over_30"],
    )
    return "| " + " | ".join([*cells, " / ".join(map(small, p)), r["verdict"]]) + " |"


def round_5_text(number_, table):
    """The section on round 5 with its five tables."""

    def rows(round_):
        return [r for r in ROWS if r["round"] == round_ and r["kind"] == "test"]

    passed = [
        r
        for part in (MIX_5, FINE_ROUND_5, INDEX_5, VALUE_5)
        for r in rows(part)
        if r["verdict"] in ("better", "passed")
    ]
    if [r["code"] for r in passed] != ["C3 gk7"] or passed[0][
        "p_better_corrected_over_30"
    ] < 0.05:
        raise SystemExit("the result of round 5 changed; correct the text")
    whole = passed[0]["p_better_corrected_over_30"]
    points = lambda values: " / ".join(f"{x:+.1f}".replace("-", "−") for x in values)  # noqa: E731
    head = "| Test | {} | {} | {} | p for “better”: raw / corrected in this part / over 30 | Verdict |\n|---|---|---|---|---|---|"
    return [
        "",
        f"## {number_}. Round 5",
        "",
        f"**One of 30 tests met its rule, and we do not count it as an improvement.** The average of six networks and nine statistical models (C3) had a 7.3% lower error than the published model for seven days. But the nine statistical models alone reach 7.6%, and with one correction over all 30 tests, the gain is not significant (p = {whole:.2f}). The words of the verdicts are those of round 4. All prices are from Bitstamp. Every cell with three gains gives 2020 to December 22, 2026, then 2020 to 2022, then the time since 2023.",
        "",
        f"### {number_}.1. Swings",
        "",
        f"The published model decides, as in round 4. The corrections are for 12 and for 30 tests. Table {table} shows the result.",
        "",
        f"**Table {table}.** Round 5, swings. `Test` names question, horizon and candidate, the next two columns give the gains, then come the p-values against each opponent, and for “better” the raw p-value and both corrections.",
        "",
        head.format(
            "Against the best simple rule",
            "Against the published model",
            "p: rules / published",
        ),
        *(line_5(r, False) for r in rows(MIX_5)),
        "",
        f"### {number_}.2. Swings from five-minute prices",
        "",
        f"Here the swing of a day is measured from its five-minute prices, which is more exact. The published formula was fitted to this measure. The stronger opponent is a regression on the same five-minute prices (HAR). No candidate beats it reliably. Table {table + 1} shows the result.",
        "",
        f"**Table {table + 1}.** Round 5, swings from five-minute prices. Columns as before, with the regression in place of the simple rules; every candidate beats every simple rule.",
        "",
        head.format(
            "Against the published formula",
            "Against the regression",
            "p: published / regression",
        ),
        *(line_5(r, True) for r in rows(FINE_ROUND_5)),
        "",
        f"### {number_}.3. With the index of option traders",
        "",
        f"C7 adds the swings that option traders expect. The index starts in March 2021, so the gains cover 2023 to December 22, 2026 only. Here the opponent is a regression with the same index. Table {table + 2} shows the result.",
        "",
        f"**Table {table + 2}.** Round 5, option index. Columns as in Table {table + 1}.",
        "",
        head.format(
            "Against the published model",
            "Against the regression with the index",
            "p: published / regression",
        ),
        *(line_5(r, True) for r in rows(INDEX_5)),
        "",
        f"### {number_}.4. Value of a better forecast",
        "",
        f"A rule holds more bitcoin when the forecast swing is small and less when it is large. Does a better forecast earn more than cash, holding bitcoin, a fixed share, the published forecast and every simple rule? **All four tests failed.** Two candidates are artificial: they know part of the outcome, so that their error is exactly 5% lower. Table {table + 3} shows the result.",
        "",
        f"**Table {table + 3}.** Round 5, value. All returns are per year after costs of 0.10% per trade, without interest on interest: `Return` in percent, the next two columns in percentage points. `p / corrected` refers to the hardest opponent, which is holding bitcoin.",
        "",
        "| Test | Return | Against the published forecast | Against the best simple rule | p / corrected | Verdict |",
        "|---|---|---|---|---|---|",
        *(
            f"| {r['horizon']}: {r['candidate']} | {points(r['net_return_percent'])} | {points(r['gains_over_published_model'])} | {points(r['gains_over_simple_rule'])} ({r['simple_rule']}) | {small(r['p'])} / {small(r['p_corrected'])} | {r['verdict']} |"
            for r in rows(VALUE_5)
        ),
        "",
        f"### {number_}.5. Follow-up: shorter memory",
        "",
        f"This follow-up does not belong to the 30 tests. On Bitcoin, models that learn only from recent years had done better. We saw this after the tests, so a new plan tried it on Bitcoin and on five other coins. **Both tests failed**, because the gain does not carry over to the other coins. Table {table + 4} shows the tests.",
        "",
        f"**Table {table + 4}.** Shorter memory: gains against the published formula fitted to all years. For Bitcoin, the three gains cover the periods named above; `Coins` counts those with a gain. The p-values are corrected for the two horizons.",
        "",
        "| Horizon | Gain on Bitcoin | p / corrected | Gain on five coins | Coins | p / corrected | Verdict |",
        "|---|---|---|---|---|---|---|",
        *(
            f"| {r['horizon']} | {triple(r, 'gains_on_bitcoin')} | {small(r['p_on_bitcoin'])} / {small(r['p_on_bitcoin_corrected'])} | {percent(r['gain_on_five_coins'])} | {r['coins_with_a_gain']} of 5 | {small(r['p'])} / {small(r['p_corrected'])} | {r['verdict']} |"
            for r in rows(MEMORY_5)
        ),
    ]


def overview():
    """Totals that the paper and the forecast README state."""

    def pick(round_, run=None, kind=None):
        return [
            r for r in ROWS
            if r["round"] == round_ and (run is None or r["run"] == run) and (kind is None or r["kind"] == kind)
        ]  # fmt: skip

    def count(rows):
        return len(rows), sum(r["verdict"] == "passed" for r in rows)

    def better(rows):
        useful = sum(r["verdict"] == "useful, not better" for r in rows)
        words = f"none; {useful} “useful, not better”" if useful else "none"
        return len(rows), sum(r["verdict"] == "better" for r in rows), words

    size = "size of the price change"
    models = {
        (r["round"], r["candidate"])
        for r in ROWS
        if r["question"] == size
        and r["run"] == FIRST
        and r["round"]
        in (
            "first comparison",
            "round 1, development",
            "round 2",
            "round 4, economic data",
        )
    }
    both = {}
    for run in ("day of the $0.06 trades replaced", "Bitstamp data"):
        for r in pick("round 1, confirmation", run, "repeat"):
            both.setdefault((r["question"], r["horizon"], r["candidate"]), []).append(
                r["verdict"]
            )
    second = sum(v == ["passed"] * 2 for v in both.values())
    out = [
        ("First comparison", *count(pick("first comparison", FIXED)), "difficulty with 50% and 75% of the blocks known"),
        ("Round 1, development", *count(pick("round 1, development", FIRST, "test")), "none; this includes the first five published targets"),
        ("Round 1, confirmation, first run", *count(pick("round 1, confirmation", FIRST, "test")), "4% move, difficulty; one day decided the swings and the range"),
        ("Round 1, confirmation, both later runs", len(both), second, "five published forecasts, plus the first choice V5"),
        ("Round 2", *count(pick("round 2", FIRST, "test")), "three published forecasts"),
        ("Round 3, direction of the price", *count(pick("round 3, direction", FIRST, "test")), "none"),
        ("Round 3, new targets", *count(pick("round 3, new targets", FIRST, "test")), "volume for one and seven days, span"),
        ("Round 3, other networks, first run", *count(pick("round 3, other networks", FIRST, "test")), "fees, range, 4% move"),
        ("Round 3, other networks, corrected", *count([r for r in pick("round 3, other networks", "flat reference records skipped", "repeat")]), "also both swings; corrected with the result known"),
        ("Round 3, adaptive versions", *count(pick("round 3, adaptive versions", FIRST, "test")), "better than the simple rules, not reliably than the present model"),
        *((part[0].upper() + part[1:], *better(pick(part, FIRST, "test"))) for part, _ in PARTS_4),
        ("Follow-up to round 4, other coins", *count(pick("follow-up to round 4, other coins", FIRST, "test")), "none; the linear correction made the forecasts worse"),
        ("Round 5, swings", *better(pick(MIX_5, FIRST, "test"))[:2], "C3 for seven days, but not because of its networks, and not with one correction over the round"),
        ("Round 5, swings from five-minute prices", *better(pick(FINE_ROUND_5, FIRST, "test"))),
        ("Round 5, option index", *better(pick(INDEX_5, FIRST, "test"))),
        ("Round 5, value of a better forecast", *count(pick(VALUE_5, FIRST, "test")), "none; a better swing forecast did not earn reliably more"),
        ("Follow-up to round 5, shorter memory", *count(pick(MEMORY_5, FIRST, "test")), "none; the gain on Bitcoin did not carry over to other coins"),
    ]  # fmt: skip
    runs = [
        r for r in ROWS if r["question"] == size and r["kind"] in ("test", "repeat")
    ]
    if any(r["verdict"] in ("passed", "better") for r in runs):
        raise SystemExit(
            "a model for the size of the price change passed; correct the text"
        )
    first, fixed = (
        [
            r["verdict"]
            for r in ROWS
            if r["round"] == "first comparison" and r["run"] == run
        ]
        for run in (FIRST, FIXED)
    )
    if first != fixed:
        raise SystemExit("the corrected price changed a verdict; correct the text")
    return out, len(models)


def round_4_text(number_):
    """The section on round 4: what "better" means, three tables and the tests outside."""
    tests, side = of_round_4("test"), of_round_4("side test")
    verdicts = Counter(r["verdict"] for r in tests)
    lowest = min(tests, key=lambda r: r["p_better_corrected_over_63"])
    kept = [r for r in tests if r["p_against_simple_rules_corrected_over_63"] < 0.05]
    if {r["question"] for r in kept} != {"price swing"} or any(
        r["horizon"] != "1 day" for r in kept
    ):
        raise SystemExit("the useful tests over all 63 changed; correct the text")
    text = [
        "",
        f"## {number_}. Round 4",
        "",
        f"**{verdicts['better']} of {len(tests)} tests are “better”.** In this round, the simple rules are not enough: the published model is the opponent that decides. “Better” means a lower error than the published model and than every simple rule, in 2020 to 2022 and since 2023, and significance after correction. “Useful, not better” means the same against the simple rules only. “Failed” is everything else. The result: {verdicts['better']} better, {verdicts['useful, not better']} useful, {verdicts['failed']} failed.",
        "",
        f"With one correction over all {len(tests)} tests, the smallest p-value for “better” is {lowest['p_better_corrected_over_63']:.2f}. Then only {len(kept)} tests are still useful, all for the one-day swing. All networks contain the published model, so beating the simple rules is not their own merit.",
        "",
        "All prices are from Bitstamp. Every cell with three gains gives 2020 to December 22, 2026, then 2020 to 2022, then the time since 2023.",
    ]
    for k, (part, words) in enumerate(PARTS_4, 1):
        rows = [r for r in tests if r["round"] == part]
        text += [
            "",
            f"### {number_}.{k}. {part.split(', ')[1].capitalize()}",
            "",
            f"{words} Table {number_ + k - 1} shows the result.",
            "",
            f"**Table {number_ + k - 1}.** Round 4, {part.split(', ')[1]}. `Test` names question, horizon and candidate, the next two columns give the gains, then come the p-values against each opponent, and for “better” the raw p-value and both corrections.",
            "",
            HEAD_4.format("p for “better”: raw / corrected in this part / over 63"),
            *map(line_4, rows),
        ]
    seven = sum(r["verdict"] == "better" for r in side)
    unconfirmed = sum(
        r["verdict"] == "better" and r["code"] in UNCONFIRMED for r in side
    )
    if (seven, unconfirmed) != (7, 5):
        raise SystemExit("the tests of the typical day changed; correct the text")
    text += [
        "",
        f"### {number_}.4. The typical day, outside the count",
        "",
        f"The networks were also asked to forecast the swing of a typical day instead of the average swing. The plan gave these {len(side)} tests a verdict but kept them out of the family of 16. {seven} of them met the numerical rule for “better”. Three facts limit this. First, by the rule of the plan, only {seven - unconfirmed} of the {seven} stand: N1 for seven days and N4 for one day. The other {unconfirmed}, marked with a star, are not confirmed, because N2 and N3 failed the control with shuffled outcomes, for the range and for the typical swing over seven days, and N4 is half of N2 for seven days. Second, a plain linear correction, found afterward, does as well on Bitcoin ([explore_median2.txt](checks/round-4-second-program/explore_median2.txt)), but it failed on five other coins (section {number_}.5). Third, since 2023 the gain is only 0.01 to 0.03 percentage points of daily swing. Table {number_ + 3} shows the tests.",
        "",
        f"**Table {number_ + 3}.** Round 4, the typical day. Columns as before; the p-values are not corrected.",
        "",
        HEAD_4.format("p for “better”, not corrected"),
        *map(line_4, side),
        "",
        f"### {number_}.5. Follow-up: the linear correction on other coins",
        "",
        "This follow-up belongs neither to the 63 tests nor to their correction. The linear correction had been found on Bitcoin after the tests. So a new plan tried it on Ether, Litecoin, XRP, Bitcoin Cash and Stellar, each with coefficients from its own past. **Both tests failed.** The corrected forecast had a lower error than the simple rules, but so does the forecast without the correction. Compared with that, the correction raised the error in both periods. "
        f"Table {number_ + 4} shows the tests.",
        "",
        f"**Table {number_ + 4}.** Follow-up on five coins. The gains cover 2021 to December 2026, then 2021 to 2022, then the time since 2023, all in percent of the error without the correction. The p-values are corrected for these two tests.",
        "",
        "| Test | Against the best simple rule | Against no correction | p: rules / no correction | p for “better”: raw / corrected | Verdict |",
        "|---|---|---|---|---|---|",
        *(
            f"| {r['question']}, {r['horizon']}: {r['candidate']} | {fine(r, 'gains_over_simple_rule')} | {fine(r, 'gains_over_published_model')} | {small(r['p_against_simple_rules'])} / {small(r['p_against_published_model'])} | {small(r['p_better'])} / {small(r['p_corrected'])} | {r['verdict']} |"
            for r in ROWS
            if r["round"] == "follow-up to round 4, other coins" and r["kind"] == "test"
        ),
    ]
    return text


def markdown():
    rows, models = overview()
    kinds = Counter(r["kind"] for r in ROWS)
    text = [
        "---",
        'title: "PoW Security Models register of forecast tests"',
        'document_type: "evidence"',
        'status: "current"',
        'version: "0.2.0"',
        'language: "en-US"',
        'author: "Ingo Giebel"',
        'owner: "PoW Security Models"',
        'last_updated: "2026-12-24"',
        'design_authority: "Ingo Giebel"',
        'parent: "README.md"',
        "---",
        "# PoW Security Models register of forecast tests",
        "",
        "This document lists the forecast tests behind the paper, including every failure. The program [register.py](register.py) writes it from the result files; nobody edits it by hand. The file [register.json](register.json) holds every entry with all fields: also the candidates that were not chosen, the follow-up checks, single coins and all periods.",
        "",
        "## 1. How to read it",
        "",
        "A gain is the reduction in error against the best simple rule of the same period; a negative gain means that the simple rule was better. The first p-value is the chance of such a gain if the model were no better than one of the rules. The second is corrected for the number of tests in its family with Holm's method. No correction covers all rounds together. Rounds 4 and 5 have two kinds of opponents and therefore their own sections. The development of round 1 and all later work used years that we had already seen in part. A dash means that the result files hold no value.",
        "",
        "Table 1 counts the entries by kind.",
        "",
        "**Table 1.** Entries of the register. `Kind` is the field in the JSON file, `Entries` the number, and `Meaning` explains it.",
        "",
        "| Kind | Entries | Meaning |",
        "|---|---:|---|",
        *(f"| {k} | {kinds[k]:,} | {v} |" for k, v in KINDS.items()),
        "",
        "## 2. Totals",
        "",
        f"Table 2 gives the result of each group. In all rounds together, {models} models for the size of the price change were tested; none passed.",
        "",
        "**Table 2.** Tests and passes. `Tests` counts the entries whose p-values were corrected, `Passed` those that met the rule of their plan; in rounds 4 and 5, this rule is “better” for all forecasts.",
        "",
        "| Group | Tests | Passed | What passed |",
        "|---|---:|---:|---|",
        *(f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows),
    ]
    for k, (round_, run, kind, words) in enumerate(SECTIONS, 3):
        chosen = [
            r for r in ROWS if r["round"] == round_ and r["kind"] in ("test", "repeat")
        ]
        if run:
            chosen = [r for r in chosen if r["run"] == run and r["kind"] == kind]
        title = round_[0].upper() + round_[1:]
        middle = "Simple rule" if run else "Run"
        text += [
            "",
            f"## {k}. {title}",
            "",
            f"{words} Table {k} shows the result.",
            "",
            f"**Table {k}.** {title}. `Test` names question, horizon and candidate, `{middle}` "
            + ("the best simple rule" if run else "the data or rules used")
            + ", `Gain` the periods named above, and `p / corrected` both p-values.",
            "",
            HEAD.format("Test", middle),
            *(line(r, bool(run)) for r in chosen),
        ]
    text += round_4_text(len(SECTIONS) + 3)
    text += round_5_text(len(SECTIONS) + 4, len(SECTIONS) + 8)
    section, k = len(SECTIONS) + 5, len(SECTIONS) + 13
    text += [
        "",
        f"## {section}. Horizon",
        "",
        "Here only the horizon changes, from one to 60 days, and for difficulty the number of days before the adjustment. These years had been used before, so this part describes and does not test. A gain is shown if the 95% band over all horizons stays above zero against every rule. The band is somewhat too narrow; see [KNOWN-ISSUES](KNOWN-ISSUES.md). "
        + f"Table {k} lists the horizons.",
        "",
        f"**Table {k}.** Horizons with a visible gain. `Forecast` names the question, `Period` the years, `Shown` the horizons in days with a gain, and `Range of gains` the lowest and highest gain over all horizons.",
        "",
        "| Forecast | Period | Shown | Range of gains |",
        "|---|---|---|---|",
    ]
    groups = {}
    for r in ROWS:
        if r["kind"] == "description" and r["round"] == "round 3, horizon":
            groups.setdefault((r["question"], r["period"]), []).append(r)
    for (question, period), rs in groups.items():
        shown = ", ".join(
            r["horizon"].split()[0] for r in rs if r["verdict"] == "shown"
        )
        values = [r["gain_percent"] for r in rs]
        text.append(
            f"| {question} | {period} | {shown or 'none'} | {percent(min(values))} to {percent(max(values))} |"
        )
    k += 1
    text += [
        "",
        f"## {section + 1}. Checks after the results",
        "",
        "These entries were computed after the results were known. They can weaken a result but not turn a failure into a pass. "
        + f"Table {k} counts them; the single entries are in the JSON file.",
        "",
        f"**Table {k}.** Follow-up checks. `Check` names the group and file, `Entries` their number, and `Not significant` those with a corrected p of 0.05 or more or, if none was corrected, with p of 0.05 or more.",
        "",
        "| Check | Entries | Not significant |",
        "|---|---:|---:|",
    ]
    checks = {}
    for r in ROWS:
        if r["kind"] == "check":
            checks.setdefault((r["round"], r["source"]), []).append(r)
    for (round_, source), rs in checks.items():
        weak = sum(
            (r["p"] if r["p_corrected"] is None else r["p_corrected"]) >= 0.05
            for r in rs
        )
        text.append(
            f"| {round_} ([{Path(source).name}]({source})) | {len(rs)} | {weak} |"
        )
    return "\n".join(text) + "\n"


def main():
    for part in (
        first_comparison, fixed_origin, development, confirmation, later_periods, round_2, direction,
        new_targets, networks, reach, adaptive, stress_rounds_1_and_2, one_year_rules,
        stress_volume_and_span, fall_one_year, round_4_networks, round_4_risk, round_4_economy,
        correct_round_4, linear_correction, other_coins, round_5_networks, round_5_value,
        correct_round_5, shorter_memory,
    ):  # fmt: skip
        part()
    if "--round-4" in sys.argv[1:]:
        print_round_4()
        return False
    for k, r in enumerate(ROWS, 1):
        ROWS[k - 1] = {"id": f"T{k:04d}"} | r
    head = {
        "description": "Every forecast test behind the paper. Written by register.py.",
        "kinds": KINDS,
        "entries": ROWS,
    }
    new = {
        "register.json": json.dumps(head, indent=2, ensure_ascii=False) + "\n",
        "REGISTER.md": markdown(),
    }
    if "--check" in sys.argv[1:]:
        old = [n for n, t in new.items() if (HERE / n).read_text() != t]
        print(
            "differs: " + ", ".join(old) if old else f"{len(ROWS)} entries, up to date"
        )
        return bool(old)
    for name, content in new.items():
        (HERE / name).write_text(content)
    print(f"{len(ROWS)} entries")
    return False


if __name__ == "__main__":
    sys.exit(main())
