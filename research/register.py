"""Build the register of all forecast tests from the published result files.

register.py          write register.json and REGISTER.md
register.py --check  fail if the committed files differ from a fresh build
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
    """more: run, family_size, other_periods, edge_points, remark."""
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


def line(r, rule=True):
    first = f"{r['question']}, {r['horizon']}: {r['candidate']}"
    p = f"{small(r['p'])} / {small(r['p_corrected'])}"
    return f"| {first} | {r['simple_rule'] if rule else r['run']} | {gains(r)} | {p} | {r['verdict']} |"


HEAD = "| {} | {} | Gain | p / corrected | Verdict |\n|---|---|---|---|---|"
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


def overview():
    """Totals that the paper and the forecast README state."""

    def pick(round_, run=None, kind=None):
        return [
            r for r in ROWS
            if r["round"] == round_ and (run is None or r["run"] == run) and (kind is None or r["kind"] == kind)
        ]  # fmt: skip

    def count(rows):
        return len(rows), sum(r["verdict"] == "passed" for r in rows)

    size = "size of the price change"
    models = {
        (r["round"], r["candidate"])
        for r in ROWS
        if r["question"] == size
        and r["run"] == FIRST
        and r["round"] in ("first comparison", "round 1, development", "round 2")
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
    ]  # fmt: skip
    runs = [
        r for r in ROWS if r["question"] == size and r["kind"] in ("test", "repeat")
    ]
    if any(r["verdict"] == "passed" for r in runs):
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


def markdown():
    rows, models = overview()
    kinds = Counter(r["kind"] for r in ROWS)
    text = [
        "---",
        'title: "PoW Security Models register of forecast tests"',
        'document_type: "evidence"',
        'status: "current"',
        'version: "0.1.0"',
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
        "A gain is the reduction in error against the best simple rule of the same period; a negative gain means that the simple rule was better. The first p-value is the chance of such a gain if the model were no better than one of the rules. The second is corrected for the number of tests in its family with Holm's method. No correction covers all rounds together. The development of round 1 and all later work used years that we had already seen in part. A dash means that the result files hold no value.",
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
        "**Table 2.** Tests and passes. `Tests` counts the entries whose p-values were corrected, `Passed` those that met the rule of their plan.",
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
    k = len(SECTIONS) + 3
    text += [
        "",
        f"## {k}. Horizon",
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
        f"## {k}. Checks after the results",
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
        stress_volume_and_span,
    ):  # fmt: skip
        part()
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
