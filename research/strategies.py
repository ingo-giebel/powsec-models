"""Write STRATEGIES.md from the result files of the strategy tests.

strategies.py          write the document
strategies.py --check  stop if the document differs from the result files
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = HERE / "STRATEGIES.md"
FIRST, SECOND, THIRD = (f"round-{k}-strategy" for k in (5, 6, 7))
COINS = {"btc": "Bitcoin", "eth": "Ether", "ltc": "Litecoin"}
# What each model decides by. Names in capitals are those of plans, programs and results.
MODELS_1 = {
    "PRIMARY": "Average of the nine models below: chosen on 2016 to 2019 (baseline)",
    "mean": "Average past return",
    "trend": "Price against its 200-day average",
    "momentum": "Returns of the last one, three and twelve months",
    "power law": "Distance from the long-term price trend",
    "cycle": "Time since the last halving",
    "published risk": "Our published forecasts of swings and falls",
    "ridge": "Linear regression on all inputs",
    "forest": "Random forest on all inputs",
    "boosting": "Boosted trees on all inputs",
    "network": "Small neural network on all inputs",
    "adaptive": "Setting chosen again each January by past money",
}
HALVING_1 = {"PRIMARY", "cycle", "ridge", "forest", "boosting", "network", "adaptive"}
GROUPS = {
    "LIQ": "Money: central banks, money supply, stablecoins",
    "RATES": "Interest rates and the dollar",
    "RISK": "Market stress and credit",
    "GROWTH": "Growth: copper, small and foreign shares, banks, chips",
    "CHAIN": "Bitcoin network data",
    "ATTN": "Attention: Wikipedia, fear and greed, funding rates",
    "PRICE": "Bitcoin's own price",
    "CYCLE": "Time since the last halving",
}
MODELS_2 = GROUPS | {
    "ECONOMY": "Average of money, rates, stress and growth",
    "NO CALENDAR": "Main model 1: average of all groups without the halving",
    "WITH CALENDAR": "Main model 2: average of all groups",
    "SIGNS": "All inputs with the sign expected in the plan",
    "FOREST no cal": "Random forest without the halving",
    "FOREST cal": "Random forest on all inputs",
    "BOOSTING no cal": "Boosted trees without the halving",
    "BOOSTING cal": "Boosted trees on all inputs",
    "MONEY no cal": "Trained directly on money, without the halving",
    "MONEY cal": "Trained directly on money, all inputs",
    "EXPERTS no cal": "Weighted vote of the models without the halving",
    "EXPERTS cal": "Weighted vote of all models",
    "PLUS ridge": "First test with economic data: linear regression",
    "PLUS forest": "First test with economic data: random forest",
    "PLUS boosting": "First test with economic data: boosted trees",
    "PLUS network": "First test with economic data: neural network",
    "PLUS average": "First test with economic data: average",
    "RULE 200 days": "Bitcoin while it is above its 200-day average",
    "SCALED ECONOMY": "Economy, size corrected by its own record",
    "SCALED NO CALENDAR": "Main model 1, size corrected by its own record",
    "SCALED WITH CALENDAR": "Main model 2, size corrected by its own record",
    "ALARMS risk+calendar": "One alarm is enough: stress or halving",
    "ALARMS economy+own (no cal)": "One alarm is enough: economy or Bitcoin's own data",
    "MAJORITY": "Majority of stress, halving and linear regression",
    "SLOW RISK": "Market stress and credit, decided weekly",
    "SLOW PLUS ridge": "First test with economic data: linear regression, decided weekly",
}
HALVING_2 = ("CYCLE", "WITH CALENDAR", "PLUS ridge", "PLUS forest", "PLUS boosting")
HALVING_2 += ("PLUS network", "PLUS average", "EXPERTS cal", "MONEY cal", "MAJORITY")
HALVING_2 += ("FOREST cal", "BOOSTING cal", "risk+calendar")
MODELS_3 = {
    "RELIABLE": "Main model 1: inputs with the same sign across available parts of the past (at least 3 of 4)",
    "NET keeps learning": "Main model 2: network, then trained further by fixed rules",
    "NET frozen": "The same network, never trained again",
    "NET similar times": "Trained further on times with a similar economy",
    "NET from scratch": "Trained anew each January",
    "NET 4 units": "Smaller network, trained further",
    "NET 64+32": "Larger network, trained further",
    "NET recurrent": "Recurrent network, trained further",
    "NET three coins": "One network for three coins, trained further",
    "MONEY NET": "Network trained directly on money",
    "NET COMMITTEE": "Average of the first four ways of training",
    "RHYTHM": "Learned rhythm: period of about four years, found in the coin's past prices",
    "RHYTHM of Bitcoin": "Learned rhythm of Bitcoin, used for the coin",
    "DOLLAR": "Dollar, US yield and yield gap to Japan",
    "RHYTHM B + DOLLAR": "Learned rhythm of Bitcoin and dollar",
    "RHYTHM B + RELIABLE ALL": "Learned rhythm of Bitcoin and inputs reliable on all coins",
    "RHYTHM B + NET COMMITTEE": "Learned rhythm of Bitcoin and four networks",
    "RELIABLE ALL COINS": "Inputs with the same sign on all coins",
    "EITHER ALARM": "One alarm is enough: rhythm or dollar",
    "TREES THREE COINS": "Boosted trees trained on three coins, with the rhythm",
    "TREES no calendar": "Boosted trees without rhythm",
    "TREES rhythm": "Boosted trees with the coin's learned rhythm",
    "TREES rhythm of Bitcoin": "Boosted trees with the learned rhythm of Bitcoin",
    "TOGETHER": "Average of main model 1, main model 2 and rhythm",
    "ECONOMY 7": "Average of eleven groups of economic data",
    "OWN 7": "Average of six groups of data on the coin",
    "BOTH": "Average of the two averages",
    "VALUE": "Share prices against interest rates",
    "CARRY": "Carry trade: yen, yield gap, currencies",
    "ENERGY": "Energy prices and mining income",
    "JOBS": "Labor market",
    "WEALTH": "Distribution of wealth",
    "AI": "Artificial intelligence: chip and software shares, Wikipedia",
    "UNCERTAINTY": "Political and market uncertainty",
    "SECURITY": "Security worries: thefts, quantum computers, Tether",
    "CSTOCKS": "Shares of crypto companies",
    "ALTCOINS": "Ether and litecoin against Bitcoin",
} | {k: GROUPS[k] for k in ("LIQ", "RATES", "RISK", "GROWTH", "CHAIN", "ATTN")}
MODELS_3["PRICE"] = "The coin's own price"
FRONT = """---
title: "PoW Security Models overview of all strategies"
document_type: "evidence"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models overview of all strategies
"""


def load(name):
    return json.loads((HERE / name).read_bytes())


def k(x):
    """Thousands of dollars."""
    return f"{x / 1000:,.0f}"


def fall(x):
    return f"−{abs(x):.0%}" if abs(x) >= 0.005 else "under 1%"


def later(values):
    """Mean end value if every trade comes 0 to 5 trading days later."""
    return k(sum(values) / len(values))


def table(number, title, head, rows):
    align = "|---" + "|---:" * (head.count("|") - 2) + "|"
    return ["", f"**Table {number}.** {title}", "", head, align, *rows]


def first():
    data, rows = load(f"{FIRST}/results.json"), []
    family = {q: v for q, v in data["family"].items() if q != "average"}
    for q, v in sorted(
        family.items(), key=lambda x: (x[0] != "PRIMARY", -x[1]["final"])
    ):
        mark = " †" if q in HALVING_1 else ""
        rows.append(
            f"| {MODELS_1[q]}{mark} | {k(v['final'])} | {fall(v['maxfall'])} | {v['trades']} |"
        )
    held = data["hold"]
    names = {
        "BTC": "Bitcoin",
        "BLEND": "Half Bitcoin, half world shares",
        "QQQ": "Nasdaq 100",
    }
    names |= {"SPY": "S&P 500", "GLD": "Gold", "MSCI": "World shares (MSCI World)"}
    names |= {
        "ACWI": "World shares with emerging markets",
        "TBILL": "US Treasury bills",
    }
    holds = [
        f"| {names[a]} | {k(v['final'])} | {fall(v['maxfall'])} |"
        for a, v in sorted(held.items(), key=lambda x: -x[1]["final"])
    ]
    return rows, holds


def correction():
    names = {
        "baseline (frozen setting)": "Baseline: average of nine models",
        "all data + halving (trees)": "Boosted trees on all data, mean of nine runs",
        "cycle, ridge, mean of 9": "Time since the halving only, mean of nine runs",
        "planned with calendar": "Main model 2 of the second test, mean of nine runs",
        "round 5, choice made again": "First test, setting chosen again on 2016 to 2019",
    }
    data = load("checks/strategy-correction/causal.json")
    return [
        f"| {name} | {k(data[q]['old']['final'])} | **{k(data[q]['fixed']['final'])}** | {k(data[q]['live']['final'])} | {k(data[q]['blocks']['final'])} |"
        for q, name in names.items()
    ]


def second():
    data, rows = load(f"{SECOND}/wave2.json"), {1: [], 2: []}
    planned = set(load(f"{SECOND}/results6.json")["results"])
    for q, v in sorted(data.items(), key=lambda x: -x[1]["final"]):
        name = q.removeprefix("BAG ")
        words = MODELS_2[name] + (", mean of nine runs" if q != name else "")
        halving = name.endswith(HALVING_2) and not name.endswith("no cal")
        rows[1 if q in planned else 2].append(
            f"| {words}{' †' if halving else ''} | {k(v['final'])} | {later(v['late'])} | {fall(v['maxfall'])} | {v['trades']} |"
        )
    return rows


def third():
    data, more = load(f"{THIRD}/results7.json"), load(f"{THIRD}/resultsb.json")["waveb"]
    held = {c: next(iter(v.values())) for c, v in data.items()}
    held = {c: v["final"] / v["factor"] for c, v in held.items()}
    rows = {1: [], 2: []}
    models = {q for c in COINS for q in data[c]}
    for part, names, get in (
        (1, models, lambda q, c: data[c].get(q)),
        (2, set(more), lambda q, c: more[q][c]),
    ):
        lines = {}
        for q in names:
            cells = [get(q, c) for c in COINS]
            shown = [
                f"{v['final'] / held[c]:.1f}" if v else ""
                for v, c in zip(cells, COINS, strict=True)
            ]
            b = cells[0]
            money = k(b["final"]) if b else ""
            late = later(b["late"]) if b and b["late"] else ""
            order = b["final"] if b else cells[1]["final"] / held["eth"] * held["btc"]
            lines[f"| {MODELS_3[q]} | {money} | {late} | {' | '.join(shown)} |"] = order
        rows[part] = sorted(lines, key=lambda x: -lines[x])
    return rows, held


def more_coins():
    text = (HERE / f"{THIRD}/newcoins.txt").read_text()
    own, copied = text.split("BITCOIN'S POSITIONS ON OTHER COINS")
    copied = copied.split("OTHER REFIT DAYS")[0]
    names = {
        "RHYTHM B": "Learned rhythm of Bitcoin",
        "RHYTHM B + DOLLAR": "Rhythm and dollar",
    }
    names["TREES THREE COINS"] = "Trees trained on three coins"
    rows = []
    for part, coin, words in (
        (own, "xrp", "XRP, own data"),
        (copied, "bch", "Bitcoin Cash, positions of Bitcoin"),
        (copied, "xlm", "Stellar since May 28, 2020, positions of Bitcoin"),
    ):
        cells = [words]
        for q in names:
            hit = re.search(
                rf"^ *{re.escape(q)} +{coin} +end +\d+ +x *([\d.]+) +with delays x *([\d.]+)",
                part,
                re.MULTILINE,
            )
            cells.append(f"{float(hit[1]):.1f} / {float(hit[2]):.1f}")
        rows.append("| " + " | ".join(cells) + " |")
    return rows


def document():
    rows1, holds = first()
    rows2 = second()
    rows3, held = third()
    head2 = "| Model | End value | Later trades | Largest fall | Trades |"
    head3 = "| Model | End value | Later trades | Bitcoin | Ether | Litecoin |"
    out = [
        FRONT.rstrip("\n"),
        "",
        "This document lists every strategy of our first three tests on December 24, 2026, including every failure. The [fourth test](round-8-strategy/README.md) compares daily calls with chance and with crude rules and adds combined networks. The program [strategies.py](strategies.py) writes it from the result files; nobody edits it by hand.",
        "",
        "## 1. How to read it",
        "",
        "A strategy starts with $100,000 on January 2, 2020. A model forecasts the return of Bitcoin and of world shares over the next 30 days. The strategy holds whichever is forecast to do clearly better, and US Treasury bills if both are forecast to fall. It trades one trading day after the forecast. A purchase or sale costs 0.20% for Bitcoin, 0.05% for the share fund and 0.02% for Treasury bills. Taxes are left out. All values are in thousands of dollars on December 23, 2026.",
        "",
        "**These numbers describe the past and prove no skill.** Every year was known to us when we built the models, and we tried many. Most of the lead over holding comes from two falls, in 2022 and since autumn 2025. The end values are also rough: rounding one input differently, in the 15th digit, moved one of them from 2,280 to 2,750.",
        "",
        "**Models marked † knew too much.** They used the date of the next halving, which nobody knew at the time. Section 2 gives corrected values for the most important ones; the others are shown as they were calculated.",
        "",
        "The column `Later trades` gives the average end value if every trade comes 0 to 5 trading days later. A model whose lead shrinks there depended on the exact day.",
        "",
        "## 2. Holding, and the corrected models",
        "",
        f"Holding Bitcoin was the best simple choice: $100,000 became ${load(f'{FIRST}/results.json')['hold']['BTC']['final']:,.0f}. Table 1 shows what holding other assets would have given.",
        *table(
            1,
            "Holding without trading. `Asset` names what is held, `End value` is in thousands of dollars, and `Largest fall` is the deepest drop from an earlier high.",
            "| Asset | End value | Largest fall |",
            holds,
        ),
        "",
        "A model of the halving cycle needs the length of the present cycle. Table 2 compares three ways to do without the date that nobody knew. We count the first one, because it is the simplest. In each case, another setting than ours would have won on 2016 to 2019; the last row shows what choosing again would have given.",
        *table(
            2,
            "Corrected models. `As run` contains the error, `1,461 days` takes four years for every cycle, `Known cycles` uses the true length of finished cycles only, and `Blocks` estimates the rest of a cycle from the missing blocks. End values are in thousands of dollars.",
            "| Model | As run | 1,461 days | Known cycles | Blocks |",
            correction(),
        ),
        "",
        "## 3. First test: prices and the halving",
        "",
        "Eleven kinds of model with 21 settings each were compared on 2016 to 2019. The best of these 231 was then run from 2020 on. Table 3 shows it, the best setting of each kind, and a version that chooses again each January. Table 2 has the corrected value of the first row.",
        *table(
            3,
            "First test. `Model` says what decides, `End value` is in thousands of dollars as calculated, then come the deepest drop from an earlier high and the number of switches.",
            "| Model | End value | Largest fall | Trades |",
            rows1,
        ),
        "",
        "Three models never left Bitcoin. A stricter reading of our rule, a lead of 50 percentage points within 30 days, triggers almost no trade; no model beat holding Bitcoin with it.",
        "",
        "## 4. Second test: economic data",
        "",
        "The plan named 26 models and two main models among them. Both main models earned more than holding Bitcoin, but no more than chance could explain. Table 4 shows all 26.",
        *table(
            4,
            "Second test, planned models. `Model` says what decides; the two end values are in thousands of dollars, then come the deepest drop from an earlier high and the number of switches.",
            head2,
            rows2[1],
        ),
        "",
        "Table 5 shows 16 more models. We thought of them after seeing Table 4, so they prove less.",
        *table(
            5,
            "Second test, models added after the results. Columns as in Table 4.",
            head2,
            rows2[2],
        ),
        "",
        "Not in the tables is the learned rhythm of this round: a period of about four years, found only in past prices each January. It ended at 2,698 and does not contain the error marked †.",
        "",
        "## 5. Third test: more indicators, networks and other coins",
        "",
        f"The same models were run on three coins. Holding ether gave {k(held['eth'])}, holding litecoin {k(held['ltc'])}. Both main models beat holding Bitcoin and holding litecoin; on ether, only the first one did. For main model 1 (`RELIABLE`), the plan wrote the same sign in all four equal parts of the past, whereas `run7.py` set `need=3` (accepting an input without an estimate in one of the four parts if the remaining three share the same sign; the strict 4-of-4 variant was not run). Table 6 shows all planned models.",
        *table(
            6,
            "Third test, planned models. `Model` says what decides, the two end values for Bitcoin are in thousands of dollars, and the last three columns divide the end value by that of holding the coin. An empty field means that the model was not run there or that the value was not calculated.",
            head3,
            rows3[1],
        ),
        "",
        "Table 7 shows eight models that we thought of after seeing Table 6.",
        *table(
            7,
            "Third test, models added after the results. Columns as in Table 6.",
            head3,
            rows3[2],
        ),
        "",
        "Three of these rules were then tried on more coins. Table 8 shows the result. All coins fell in the same two periods, so this is not independent evidence.",
        *table(
            8,
            "Further coins. Each field gives the end value divided by that of holding the coin, without delay and as the geometric mean over trades 0 to 5 days later.",
            "| Coin | Learned rhythm of Bitcoin | Rhythm and dollar | Trees trained on three coins |",
            more_coins(),
        ),
        "",
    ]
    return "\n".join(out)


def main():
    text = document()
    if sys.argv[1:] == ["--check"]:
        if TARGET.read_text() != text:
            sys.exit("STRATEGIES.md differs from the result files")
        print("STRATEGIES.md agrees with the result files")
    else:
        TARGET.write_text(text)
        print("written", TARGET.name)


if __name__ == "__main__":
    main()
