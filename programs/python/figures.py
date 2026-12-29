"""Render disposable, vector-only views of the frozen study. No simulation or fitting."""

import argparse
import csv
import hashlib
import json
import re
from datetime import date, timedelta
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "paper/figures"
ROUND_8 = ROOT / "research/round-8-strategy"
ROUND_9 = ROOT / "research/round-9-strategy"
ROUND_10 = ROOT / "research/round-10-strategy"
ROUND_11 = ROOT / "research/round-11-strategy"
ROUND_12 = ROOT / "research/round-12-strategy"
ROUND_13 = ROOT / "research/round-13-strategy"
ROUND_14 = ROOT / "research/round-14-simrepair"
ROUND_14_CHECK = ROOT / "research/checks/round-14-second-program"
INK = "#163045"
BLUE = "#0069a6"
RED = "#b64613"
TEAL = "#007564"
PALE = "#e8f3f8"
GRAY = "#496174"
GRID = "#cedce4"
PURPLE = "#7b4a9c"
# Display metadata from the paper and the frozen February scenario; see README.
CUTOFF = "2026-02-17"
DAY = 86400
TARGET = 14 * DAY
MARGINAL = [
    ("Hydro", 20.856),
    ("AI sites", 22.2144),
    ("Grid", 23.4624),
    ("Legacy", 39.168),
]
POWER_ONLY = [("Hydro", 13.6512), ("AI sites", 19.6512)]


# Tables replaced in the corrected evaluation vintage; see data/README.md, section 5.
REVISED = {"btc-spot-and-ai-index-daily-2023", "public-miners-filings-2023"}

# Engine-ablation inputs regenerated after review 20261227-01 with the remediated
# switched-off counterfactuals (`powsec-cli` `2.2.0-alpha.1`); see paper/figures/README.md.
# The frozen `v2.1.0` manifest keeps authenticating every all-links-on input.
REMEDIATED = {
    "engine-ablation-shapley.csv": (
        "85c545e71b74e959cffdbe3096b950b6910b758ac4b7ccc744cbfa4624b725ed"
    ),
    "engine-ablation-coalitions.csv": (
        "0562878c81ae6961128e25a2e27d53926a220cf143625e3bcc87b45166f90e3d"
    ),
}


def data(name, key):
    name += "-2026-r2" if name in REVISED else "-2026"
    return json.loads((ROOT / "data" / f"{name}.json").read_bytes())[key]


def series(records, key):
    return np.array([float(r[key]) for r in records])


def sealed(folder):
    manifest = json.loads((folder / "backtest-manifest.json").read_bytes())
    hashes = {r["file"]: r["sha256"] for r in manifest["artifacts"]}
    out = {}
    for name in [
        "hindcast-daily-summary.csv",
        "early-warning-indicators.csv",
        "engine-ablation-shapley.csv",
        "engine-ablation-coalitions.csv",
        "table3-scorecard.json",
    ]:
        raw = (folder / name).read_bytes()
        expected = REMEDIATED.get(name, hashes.get(name))
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch: {name}")
        out[name] = (
            json.loads(raw)["rows"]
            if name.endswith(".json")
            else list(csv.DictReader(raw.decode().splitlines()))
        )
    return out


def paper_sections(qmd_path=None):
    """Derive exact section and appendix numbers for every labeled heading in paper.qmd."""
    path = ROOT / "paper/paper.qmd" if qmd_path is None else Path(qmd_path)
    in_app = False
    sec = 0
    sub = 0
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() == "\\appendix":
            in_app = True
            sec = 0
            sub = 0
            continue
        m = re.match(
            r"^(#{2,3})\s+(.+?)(?:\s+\{#([a-z0-9-]+)(?:\s+[^\}]*)?\})?\s*$",
            line,
        )
        if not m or ".unnumbered" in line:
            continue
        lvl = len(m.group(1))
        label = m.group(3)
        if lvl == 2:
            sec += 1
            sub = 0
            num = chr(ord("A") + sec - 1) if in_app else str(sec)
        else:
            sub += 1
            prefix = chr(ord("A") + sec - 1) if in_app else str(sec)
            num = f"{prefix}.{sub}"
        if label:
            out[label] = num
    return out


class Study:
    def __init__(self, folder):
        files = sealed(folder)
        self.rows = files["table3-scorecard.json"]
        sc_doc = json.loads((folder / "table3-scorecard.json").read_bytes())
        self.scorecard_meta = {
            "evaluation_as_of_utc": sc_doc["evaluation_as_of_utc"],
            "report_sha256": sc_doc["report_sha256"],
        }
        self.shapley = files["engine-ablation-shapley.csv"]
        self.warnings = files["early-warning-indicators.csv"]
        self.daily = files["hindcast-daily-summary.csv"]
        self.days = [date.fromisoformat(r["date_utc"]) for r in self.daily]
        self.chain = data("btc-consensus-epochs-2023", "daily_chain_stats")
        self.epochs = data("btc-consensus-epochs-2023", "epochs")
        self.prices = data("btc-spot-and-ai-index-daily-2023", "daily_observations")
        self.cut = next(r for r in self.chain if r["date_utc"] == CUTOFF)
        self.start = next(
            r["btc_close_usd"] for r in self.prices if r["date_utc"] == CUTOFF
        )
        self.spot = series(self.daily, "realized_spot_btc_usd")
        self.diff = series(self.daily, "realized_difficulty")
        self.hp = series(self.daily, "realized_hashprice_usd_ph_day")
        self.hr = series(self.daily, "realized_hashrate_ehs")
        r = self.rows["row3_epoch_duration"]
        self.completed = [
            e
            for e in self.epochs
            if r["first_post_cutoff_epoch_index"]
            <= e["epoch_index"]
            <= r["last_completed_epoch_index"]
        ]


def chart(height=2.8, rows=1, **kwargs):
    fig, axs = plt.subplots(rows, figsize=(6.5, height), layout="constrained", **kwargs)
    for a in fig.axes:
        a.grid(axis="y", color=GRID, lw=0.6)
        a.tick_params(length=0, pad=5)
    return fig, axs


def timeline(a, s):
    ticks = [date(2026, m, 1) for m in range(3, 13)]
    a.set_xticks(
        ticks, ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    )
    a.set_xlim(date.fromisoformat(CUTOFF), s.days[-1])


def key(a, n=3):
    a.legend(
        loc="lower left",
        bbox_to_anchor=(0, 1.005),
        ncols=n,
        frameon=False,
        borderaxespad=0,
        columnspacing=1.3,
        handlelength=2.4,
    )


def note(a, x, y, text, dx, dy, color=INK):
    a.annotate(
        text,
        (x, y),
        xytext=(dx, dy),
        textcoords="offset points",
        color=color,
        ha="left" if dx > 0 else "right",
        va="center",
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
        arrowprops={"arrowstyle": "-", "lw": 0.85, "color": color},
    )


def panel(h, label="Schematic"):
    fig = plt.figure(figsize=(6.5, h))
    a = fig.add_axes([0, 0, 1, 1], xlim=(0, 100), ylim=(0, 100))
    a.axis("off")
    a.text(1, 96, label.upper(), color=GRAY, va="top", weight="bold", size=8)
    return fig, a


def box(a, x, y, w, h, title, body="", color=BLUE):
    a.add_patch(
        Rectangle((x, y), w, h, facecolor=PALE if color != RED else "#fff0e8", lw=0)
    )
    a.plot([x, x], [y, y + h], color=color, lw=2, solid_capstyle="butt")
    a.text(
        x + 1.6,
        y + h * (0.68 if body else 0.5),
        title,
        va="center",
        color=color,
        weight="bold",
    )
    if body:
        a.text(x + 1.6, y + h * 0.29, body, va="center", size=8.5)


def arrow(a, x, y, u, v):
    a.annotate(
        "",
        (u, v),
        (x, y),
        arrowprops={
            "arrowstyle": "-|>",
            "color": GRAY,
            "lw": 1.2,
            "shrinkA": 0,
            "shrinkB": 0,
        },
    )


def overview(s):
    fig, a = chart(3)
    c = s.cut
    subsidy = s.completed[0]["block_subsidy_btc"]
    base = (
        s.start
        * (subsidy + c["total_fee_btc"] / c["blocks_mined"])
        * DAY
        * 1e15
        / (c["difficulty_close"] * 2**32)
    )
    a.axhline(100, lw=1, color=GRAY)
    for y, start, col, style, name in [
        (s.diff, c["difficulty_close"], TEAL, "--", "Difficulty"),
        (s.spot, s.start, BLUE, "-", "Bitcoin price"),
        (s.hp, base, RED, ":", "Hashprice"),
    ]:
        a.plot(
            [date.fromisoformat(CUTOFF), *s.days],
            np.r_[100, 100 * y / start],
            style,
            lw=1.6,
            color=col,
            label=name,
        )
    a.set_ylabel("Index  ·  Feb 17, 2026 = 100")
    a.set_ylim(46, 145)
    for i, dx, dy, event in [
        (s.spot.argmax(), -24, 12, "Sep 21   Peak close"),
        (s.spot.argmin(), -38, -9, "Dec 5   Low close"),
    ]:
        note(a, s.days[i], 100 * s.spot[i] / s.start, event, dx, dy, BLUE)
    i = s.hr.argmin()
    a.axvline(s.days[i], color=GRAY, lw=0.9, ls=":")
    a.text(
        s.days[i] + timedelta(days=3),
        50,
        "Jul 22   Lowest estimated hashrate (not drawn)",
        size=8,
    )
    timeline(a, s)
    key(a)
    return fig


def literature_flow():
    """Reconcile the active register with the screening ledger, not the original admissions."""
    directory = ROOT / "literature"
    register = (directory / "README.md").read_text(encoding="utf-8")

    def count(label):
        match = re.search(r"`([0-9,]+)` " + re.escape(label), register)
        if not match:
            raise ValueError(f"Missing literature register count: {label}")
        return int(match[1].replace(",", ""))

    active = sum(
        path.name not in {"README.md", "CHANGELOG.md"}
        for path in directory.glob("*.md")
    )
    included = active - count("unscreened curated post-") - count("seeded engineering")
    unique = count("unique deduplicated candidates")
    scope = count("initial scope exclusions")
    collisions = count("post-review off-domain keyword-collision exclusions")
    tail = count("lower-priority tail exclusions")
    if (
        active != count("active reference records")
        or included != count("screened Milestone")
        or unique != included + scope + collisions + tail
    ):
        raise ValueError("Literature register and M1 screening totals disagree")
    return unique, scope, collisions, tail, included


def literature(s):
    unique, scope, collisions, tail, included = literature_flow()
    fig, a = panel(2.9, "Literature review  /  schematic")
    for i, (number, title) in enumerate(
        [
            ("2,635", "Records found"),
            (f"{unique:,}", "Unique works"),
            (f"{included:,}", "Studies included"),
        ]
    ):
        x = 1 + i * 34
        box(a, x, 65, 29, 21, number, title)
        if i < 2:
            arrow(a, x + 30, 75, x + 33, 75)
    a.text(
        50,
        60,
        f"Excluded: {scope + collisions:,} out of scope ({scope} initial + {collisions} keyword collisions) and {tail:,} lower-priority works",
        size=8,
        ha="center",
        va="center",
        color=GRAY,
    )
    for i, (t, b) in enumerate(
        [
            ("Consensus", "Blocks and pools"),
            ("Mining", "Power and capital"),
            ("Fees", "Transaction queues"),
            ("Markets", "Funds and liquidity"),
        ]
    ):
        x = 1 + i * 25
        box(a, x, 34, 23, 21, t, b, TEAL)
        arrow(a, x + 11, 32, x + 11, 25)
    box(
        a,
        1,
        2,
        98,
        21,
        "The missing link",
        "What happens when all four respond to the same shock and to one another?",
        RED,
    )
    return fig


def model(s):
    fig, a = panel(3.3, "Model  /  schematic  •  selected feedbacks")
    box(a, 1, 62, 27, 18, "External driver", "BTC and equity shocks")
    box(a, 36, 62, 27, 18, "5   Liquidity", "Sales move price", RED)
    box(a, 71, 62, 28, 18, "2   Miners", "Power use and sales")
    arrow(a, 29, 71, 35, 71)
    arrow(a, 64, 74, 70, 74)
    arrow(a, 70, 67, 64, 67)
    a.plot([15, 15, 85], [80, 88, 88], color=GRAY, lw=1.2)
    arrow(a, 85, 88, 85, 81)
    a.text(84, 90.5, "Direct shock", size=8, ha="right", va="center")
    box(a, 71, 8, 28, 21, "1   Block production", "Time and difficulty")
    box(a, 36, 8, 27, 21, "4   Fees", "Queue and revenue")
    box(a, 1, 8, 27, 21, "3   Pools", "Control and signaling")
    arrow(a, 80, 60, 80, 31)
    arrow(a, 91, 31, 91, 60)
    a.text(81, 46, "Hash-\nrate", va="center", size=8)
    a.text(92, 46, "Cost per\nblock", va="center", size=8)
    arrow(a, 70, 19, 64, 19)
    arrow(a, 29, 19, 35, 19)
    a.plot([50, 50, 73], [29, 52, 52], color=GRAY, lw=1.2)
    arrow(a, 73, 52, 73, 60)
    a.text(51, 54, "Fee income", size=8)
    a.plot([76, 76, 15], [62, 39, 39], color=GRAY, lw=1.2)
    arrow(a, 15, 39, 15, 31)
    a.text(16, 41, "Active fleets", size=8)
    return fig


def epochs(s):
    fig, (a, b) = chart(3.1, 2, sharex=True)
    x = series(s.completed, "epoch_index")
    dur = series(s.completed, "realized_duration_seconds") / DAY
    diff = {r["epoch_index"]: r["difficulty"] for r in s.epochs}
    delta = [100 * (diff[i + 1] / diff[i] - 1) for i in x]
    for ax, y, base, col, unit in [
        (a, dur, 14, BLUE, "Duration (days)"),
        (b, delta, 0, TEAL, "Difficulty\nchange (%)"),
    ]:
        ax.bar(
            x,
            np.array(y) - base,
            bottom=base,
            color=[RED if t < 0 else col for t in delta],
            width=0.66,
        )
        ax.axhline(base, color=INK, lw=0.9)
        ax.set_ylabel(unit)
        ax.margins(x=0.015)
    a.set_ylim(12, 16)
    a.set_yticks([12, 13, 14, 15, 16])
    a.text(477, 14.32, "14-day target", size=8)
    b.set_xticks(x, [f"{int(i)}" for i in x], fontsize=8)
    b.set_xlabel("Completed epoch  ·  2,016 blocks each")
    return fig


def fleets(s):
    fig, a = chart(3.05)
    a.plot(s.days, s.spot / 1000, color=BLUE, lw=1.35, label="Daily Bitcoin close")
    i = s.spot.argmin()
    for (name, cost), offset in zip(MARGINAL, [-8, 0, 8, 0]):
        value = cost * s.spot[i] / s.hp[i] / 1000
        a.axhline(value, color=GRAY, lw=0.95, ls="--")
        a.annotate(
            f"{name}   {value:.1f}",
            (1, value),
            xycoords=("axes fraction", "data"),
            textcoords="offset points",
            xytext=(5, offset),
            ha="left",
            va="center",
            size=8.5,
        )
    # Strike-replacement contracts: the threshold is the forgone credit, not the tariff.
    for name, cost in POWER_ONLY:
        value = cost * s.spot[i] / s.hp[i] / 1000
        a.axhline(value, color=TEAL, lw=0.95, ls=":")
        a.text(
            s.days[2],
            value - 0.8,
            f"{name}, electricity only   {value:.1f}",
            va="top",
            size=8.5,
            color=TEAL,
        )
    a.set_ylabel("Thousand USD per BTC")
    a.set_ylim(25, 94)
    note(a, s.days[i], s.spot[i] / 1000, "Dec 5   $43,023", -45, -7, BLUE)
    timeline(a, s)
    a.plot([], [], ls="--", color=GRAY, label="Shutdown threshold at Dec 5 conditions")
    key(a)
    return fig


def pools(s):
    pools = [
        r
        for r in data("mining-pools-and-bip110-2023", "daily_pool_snapshots")
        if r["date_utc"] > CUTOFF
    ]
    fig, (a, b) = chart(3.4, 2, sharex=True, gridspec_kw={"height_ratios": [1.7, 1]})
    lo = series(pools, "hhi_entity_lower_bound")
    hi = series(pools, "hhi_entity_upper_bound")
    a.fill_between(s.days, lo, hi, color="#c5dfea")
    a.plot(s.days, hi, color=BLUE, lw=1, label="Upper bound")
    a.plot(s.days, lo, color=INK, lw=0.85, ls="--", label="Lower bound")
    a.set_ylabel("Entity concentration\n(sum of squared shares)")
    key(a)
    counts = series(pools, "entity_nakamoto_coefficient_51")
    months = np.array([d.month for d in s.days])
    for m in np.unique(months):
        inside = np.flatnonzero(months == m)
        first, n = s.days[inside[0]], len(inside)
        share = 100 * np.mean(counts[inside] == 2)
        b.bar(first, share, width=n - 1, align="edge", color=TEAL)
        if n > 14:
            b.annotate(
                f"{share:.0f}",
                (first + timedelta(days=n // 2), share),
                xytext=(0, 2),
                textcoords="offset points",
                ha="center",
                size=8,
            )
    b.set_yticks([0, 50, 100])
    b.set_ylim(0, 108)
    b.set_ylabel("Days with two-\nentity majority (%)", fontsize=8.5)
    timeline(b, s)
    return fig


def fees(s):
    fig, a = chart(2.9)
    # Fixed illustration only: February scenario, engine4_fee_thermostat.
    limit = 1.2e9 / (4e6 - 4e3)
    x = np.geomspace(0.05, limit, 201)
    a.plot(x, 1 + 8 * x**1.35, color=TEAL, lw=2)
    seen = series(
        [r for r in s.chain if r["date_utc"] > CUTOFF], "median_feerate_sat_per_vb"
    )
    a.axhspan(seen.min(), seen.max(), color="#c5dfea", zorder=-1)
    a.text(
        limit,
        np.sqrt(seen.min() * seen.max()),
        f"Observed daily medians: {seen.min():.1f}–{seen.max():.1f}",
        ha="right",
        va="center",
        color=BLUE,
        size=8.5,
    )
    for q, name, dx, dy in [
        (1, "1 block", -10, 14),
        (10, "10 blocks", -10, 14),
        (100, "100 blocks", -10, 14),
        (limit, "Queue limit, 300 blocks", -12, 2),
    ]:
        fee = 1 + 8 * q**1.35
        a.plot(q, fee, "o", color=TEAL, ms=5)
        note(a, q, fee, f"{name}: {float(f'{fee:.3g}'):,.0f}", dx, dy)
    a.set_xscale("log")
    a.set_yscale("log")
    a.minorticks_off()
    a.set_xlim(0.05, 400)
    a.set_ylim(0.6, 40000)
    a.set_xticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    a.set_yticks([1, 10, 100, 1000, 10000], ["1", "10", "100", "1,000", "10,000"])
    a.set_ylabel("Fee rate (satoshis\nper virtual byte)")
    a.set_xlabel("Queue at the end of a step (full blocks)  ·  both axes logarithmic")
    return fig


def cascade(s):
    fig, a = panel(2.9, "Liquidity  /  schematic")
    box(a, 1, 61, 40, 23, "Price falls", "Recent losses trigger redemptions")
    box(
        a, 58, 61, 41, 23, "Spot funds release Bitcoin", "Outflows reduce holdings", RED
    )
    box(
        a,
        58,
        28,
        41,
        23,
        "Sell orders reach the market",
        "Other sellers can add pressure",
    )
    box(
        a, 1, 28, 40, 23, "Liquidity absorbs the orders", "Less depth means more impact"
    )
    arrow(a, 42, 72, 57, 72)
    arrow(a, 79, 60, 79, 52)
    arrow(a, 57, 40, 42, 40)
    arrow(a, 21, 52, 21, 60)
    box(
        a,
        1,
        3,
        98,
        17,
        "Missing: investor inflows cannot replenish the modeled funds.",
        color=RED,
    )
    return fig


def coverage(s):
    fig, a = chart(3.3)
    a.grid(False)
    cutoff = date.fromisoformat(CUTOFF)
    a.axvline(cutoff, color=INK, ls="--", lw=1)
    rows = [
        ("Bitcoin and equities", s.prices, "UTC close / sessions"),
        ("Blocks and fees", s.chain, "UTC day / epoch end"),
        (
            "Pool shares",
            data("mining-pools-and-bip110-2023", "daily_pool_snapshots"),
            "Daily snapshot",
        ),
        (
            "Miner filings",
            data("public-miners-filings-2023", "filings"),
            "Filing acceptance",
        ),
        (
            "Treasury filings",
            data("corporate-treasuries-mnav-2023", "filings"),
            "Filing acceptance",
        ),
        (
            "Treasury values",
            data("corporate-treasuries-mnav-2023", "daily_mnav"),
            "Equity sessions",
        ),
        (
            "Funds and futures",
            data("etf-and-cme-flows-2024", "daily_flows"),
            "Market sessions",
        ),
        (
            "Futures positioning",
            data("cftc-cot-releases-2023", "reports"),
            "Weekly release",
        ),
    ]
    for i, (_, records, release) in enumerate(rows):
        dates = [
            date.fromisoformat((r.get("as_of_utc") or r["effective_released_utc"])[:10])
            for r in records
        ]
        for side, color in [(True, BLUE), (False, RED)]:
            x = [d for d in dates if (d <= cutoff) == side]
            a.plot(x, [i] * len(x), "|", ms=10, mew=1, color=color)
        a.text(
            1.025, i, release, transform=a.get_yaxis_transform(), va="center", size=8.5
        )
    a.set_yticks(range(len(rows)), [row[0] for row in rows])
    a.set_ylim(len(rows) - 0.6, -1.3)
    a.text(cutoff, -0.95, "Feb 17, 2026  ", ha="right", weight="bold")
    a.text(
        1.025,
        -0.95,
        "Available at",
        transform=a.get_yaxis_transform(),
        size=8.5,
        weight="bold",
    )
    a.set_xticks([date(y, 1, 1) for y in range(2023, 2027)], range(2023, 2027))
    a.set_xlim(date(2022, 10, 1), s.days[-1])
    a.set_xlabel("Before cutoff   /   Evaluation through Dec 6, 2026")
    return fig


def evaluation(s):
    fig, a = panel(3.75, "Evaluation  /  schematic")
    for i, (name, method, question, limit) in enumerate(
        [
            (
                "1   February study",
                "Price–difficulty curves, also rescaled",
                "Do the stress curves match the data?",
                "Compare like price bins, not daily paths.",
            ),
            (
                "2   Historical replay",
                "Fixed settings · observed equities",
                "Does the model reproduce the period?",
                "Compare paths, not a prospective forecast.",
            ),
            (
                "3   Switches on and off",
                "Shared shocks · 32 combinations",
                "Which links move the results?",
                "Separate effects within this calibration.",
            ),
            (
                "4   Forecast tests",
                "One small model per question",
                "Does it beat every simple rule?",
                "Judge on years that did not rank it.",
            ),
        ]
    ):
        y = 69 - i * 22.5
        box(a, 1, y, 39, 17.5, name, method)
        arrow(a, 41, y + 8.5, 45, y + 8.5)
        box(a, 46, y, 53, 17.5, question, limit, TEAL)
    return fig


def benchmark_rows(s):
    r = s.rows

    def row(name, score, values, base=0, weights=None):
        error = np.sqrt(np.average((values - base) ** 2, weights=weights))
        return name, score / error

    def rmse(group, field):
        return r[group][field]["scores"]["rmse"]

    def sessions(records, field):
        valid = [d for d in records if d[field] is not None]
        return series([d for d in valid if d["date_utc"] > CUTOFF], field), next(
            d[field] for d in valid if d["date_utc"] == CUTOFF
        )

    funds = data("etf-and-cme-flows-2024", "daily_flows")
    flow, _ = sessions(funds, "etf_net_flow_btc")
    equities = data("public-miners-filings-2023", "daily_equity_returns")

    def mean_return(tickers):
        return np.mean(
            [
                sessions(
                    [d for d in equities if d["ticker"] == ticker], "equity_log_return"
                )[0]
                for ticker in tickers
            ],
            axis=0,
        )

    spread = mean_return(["CIFR", "CORZ", "HUT", "IREN", "WULF"]) - mean_return(
        ["BITF", "CLSK", "MARA", "RIOT"]
    )
    durations = series(s.completed, "realized_duration_seconds")[
        : r["row3_epoch_duration"]["v2_epoch_duration_seconds"]["evaluated_pairs"]
    ]
    after = [d for d in s.chain if d["date_utc"] > CUTOFF]
    result = [
        row(
            "Bitcoin price · last value",
            rmse("row1_spot_btc", "v2_spot_btc_close_usd"),
            s.spot,
            s.start,
        ),
        row(
            "Mining power · last value",
            rmse("row2_hashrate_and_difficulty", "v2_daily_active_hashrate_ehs"),
            s.hr,
            s.cut["estimated_active_hashrate_ehs"],
        ),
        row(
            "Difficulty · last value",
            rmse("row2_hashrate_and_difficulty", "v2_daily_difficulty_close"),
            s.diff,
            s.cut["difficulty_close"],
        ),
        row(
            "Epoch length · protocol target",
            rmse("row3_epoch_duration", "v2_epoch_duration_seconds"),
            durations,
            TARGET,
        ),
        row(
            "Typical fee rate · last value",
            rmse("row4_fee_and_feerate", "v2_clearing_fee_sat_per_vb"),
            series(after, "median_feerate_sat_per_vb"),
            s.cut["median_feerate_sat_per_vb"],
        ),
        row(
            "Data share of fees · last value",
            rmse("row4_fee_and_feerate", "v2_inscription_fee_share"),
            series(after, "inscription_fee_share"),
            s.cut["inscription_fee_share"],
        ),
        row(
            "AI-exposed minus pure miners · zero",
            rmse("row5_ai_equity_spread", "v2_equity_spread_log_return"),
            spread,
        ),
        row(
            "Fund outflow, inflow days as zero · zero",
            rmse("row6_spot_etf_redemption", "v2_positive_part_redemption_btc"),
            np.maximum(-flow, 0),
        ),
        row(
            "Fund net outflow · zero",
            rmse("row6_spot_etf_redemption", "v2_signed_net_outflow_btc"),
            -flow,
        ),
        row(
            "Futures–spot gap · last value",
            rmse("row7_cme_basis_and_unwind", "v2_cme_annualized_basis_pct"),
            *sessions(funds, "cme_annualized_basis_pct"),
        ),
        row(
            "Strategy's valuation · last value",
            r["row8_corporate_treasury"]["daily_gross_mnav"][0]["gross_mnav"]["scores"][
                "rmse"
            ],
            *sessions(
                data("corporate-treasuries-mnav-2023", "daily_mnav"),
                "gross_mnav_multiple",
            ),
        ),
    ]
    curve = r["row9_binned_difficulty_curve"]["v2_hindcast_vs_realized"]
    bins = curve["matched_bins"]
    trailing = (
        np.mean(
            series(
                [d for d in s.chain if d["date_utc"] <= CUTOFF][-365:],
                "difficulty_close",
            )
        )
        / s.cut["difficulty_close"]
    )
    for name, constant in [
        ("last value", 1),
        ("prior year", trailing),
    ]:
        for weight, metric, w in [
            ("equal bins", "equal_bin_rmse", None),
            ("by days", "reference_weighted_rmse", series(bins, "reference_count")),
        ]:
            result.append(
                row(
                    f"Difficulty by price, {weight} · {name}",
                    curve[metric],
                    series(bins, "reference_mean"),
                    constant,
                    w,
                )
            )
    return result


def benchmarks(s):
    fig, a = chart(4.7)
    rows = benchmark_rows(s)
    a.set_xscale("log")
    a.grid(False)
    a.axvline(1, color=INK, lw=1)
    a.set_xlim(0.42, 9)
    a.set_ylim(len(rows) - 0.4, -1.45)
    a.set_xticks([0.5, 1, 2, 4, 8], ["½", "1", "2", "4", "8"])
    a.minorticks_off()
    a.set_yticks(range(len(rows)), [r[0] for r in rows])
    a.set_xlabel("Model error / error of the simple rule  ·  log scale")
    a.axhline(10.5, color=GRAY, lw=0.8, ls=":")
    a.text(0.45, -1, "Model closer", size=8, weight="bold", color=TEAL)
    a.text(1.25, -1, "Simple rule closer", size=8, weight="bold", color=RED)
    for i, (_, ratio) in enumerate(rows):
        if i % 2 == 0:
            a.axhspan(i - 0.48, i + 0.48, color=PALE, zorder=-2)
        color = RED if ratio > 1 else TEAL
        edge = a.get_xlim()[1]
        a.plot([1, min(ratio, edge)], [i, i], color=color, lw=1.6)
        if ratio > edge:
            a.plot(edge * 0.97, i, ">", color=color, ms=7)
        else:
            a.plot(ratio, i, "o" if ratio > 1 else "D", color=color, ms=5)
        a.text(
            1.02,
            i,
            f"{ratio:.2f}×" if ratio < 10 else f"{float(f'{ratio:.3g}'):,.0f}×",
            transform=a.get_yaxis_transform(),
            va="center",
            size=8.5,
        )
    return fig


def comparison(a, s, prefix, real, scale, unit):
    low, mid, high = [
        series(s.daily, f"hc_{prefix}_q{q}") / scale for q in ["05", "50", "95"]
    ]
    a.fill_between(
        s.days, low, high, color="#ffe0ca", label="Model 5th–95th percentiles"
    )
    a.plot(s.days, mid, color=RED, ls="--", label="Model median", lw=1.6)
    a.plot(s.days, real / scale, color=BLUE, label="Observed", lw=1.4)
    a.set_ylabel(unit)
    timeline(a, s)
    return mid, high


def price(s):
    fig, a = chart(2.85)
    mid, _ = comparison(a, s, "spot", s.spot, 1000, "Thousand USD per BTC")
    key(a)
    for y, col in [(s.spot[-1], BLUE), (mid[-1] * 1000, RED)]:
        a.annotate(
            f"${y:,.0f}",
            (s.days[-1], y / 1000),
            xytext=(5, 0),
            textcoords="offset points",
            color=col,
            va="center",
            weight="bold",
        )
    return fig


def network(s):
    fig, (a, b) = chart(4.15, 2, sharex=True)
    mid, high = comparison(a, s, "hr", s.hr, 1, "Hashrate (EH/s)")
    key(a)
    comparison(b, s, "diff", s.diff, 1e12, "Difficulty (trillions)")
    for values, text, dx in [
        (mid, "May 30   Median = 0", -26),
        (high, "Nov 5   95th percentile = 0", -26),
    ]:
        i = np.flatnonzero(values > 0)[-1] + 1
        note(a, s.days[i], 0, text, dx, 15, RED)
    return fig


def rescaled(rows, base):
    return [{**r, "candidate_mean": r["candidate_mean"] / base} for r in rows]


def bins(s):
    fig, a = chart(3.4)
    curve = s.rows["row9_binned_difficulty_curve"]
    v2 = curve["v2_hindcast_vs_realized"]["matched_bins"]
    old = curve["legacy_v1_vs_realized"]["matched_bins"]
    x = np.arange(len(v2))
    # The February curve equals 1 at 100,000 USD; observations equal 1 on Feb 17.
    with (ROOT / "legacy/python-v1/output/stress_test_data.csv").open() as f:
        stress = sorted(
            (float(r["btc_price"]), float(r["difficulty_factor"]))
            for r in csv.DictReader(f)
        )
    old = rescaled(old, np.interp(s.start, *zip(*stress, strict=True)))
    a.axhline(1, color=GRAY, lw=1.2, ls=":", label="Feb 17 value")
    baseline = (
        np.mean(
            series(
                [r for r in s.chain if r["date_utc"] <= CUTOFF][-365:],
                "difficulty_close",
            )
        )
        / s.cut["difficulty_close"]
    )
    a.axhline(baseline, color=TEAL, ls="--", lw=1, label="Prior-year mean")
    for rows, field, name, color, mark, offset in [
        (old, "candidate_mean", "February curve, rescaled", GRAY, "s", 0),
        (v2, "candidate_mean", "Coupled model", RED, "^", 0.09),
        (v2, "reference_mean", "Observed", BLUE, "o", -0.09),
    ]:
        a.plot(
            x + offset,
            series(rows, field),
            marker=mark,
            color=color,
            ls="none",
            ms=6,
            label=name,
        )
    a.set_ylim(0.47, 1.31)
    a.set_ylabel("Difficulty / Feb 17 difficulty")
    key(a, 3)
    a.set_xticks(
        x,
        [
            f"{r['lower_usd'] / 1000:.0f}–{r['upper_usd'] / 1000:.0f}\n{r['reference_count']}"
            for r in v2
        ],
        fontsize=8,
    )
    a.set_xlabel("Bitcoin price (thousand USD)  /  observed days per bin")
    return fig


def funds(s):
    fig, (a, b, c) = chart(4.45, 3, gridspec_kw={"height_ratios": [2, 1, 1]})
    records = data("etf-and-cme-flows-2024", "daily_flows")
    opening = next(
        r["estimated_etf_total_aum_btc"] for r in records if r["date_utc"] == CUTOFF
    )
    flows = np.array(
        [r["etf_net_flow_btc"] or 0 for r in records if r["date_utc"] > CUTOFF]
    )
    windows = s.rows["row12_compliance_exit_cascade"]
    summaries = windows["v2_etf_redemption_vs_legacy"]["rows"]
    step = windows["exit_cascade_window_days"]
    origin = date.fromisoformat(CUTOFF)
    a.plot(
        [origin, *s.days],
        np.r_[opening, opening + flows.cumsum()] / 1000,
        color=BLUE,
        label="Opening stock + observed net flows",
    )
    a.plot(
        [origin, *s.days[step - 1 :: step]],
        np.r_[opening, opening - series(summaries, "candidate_cumulative_outflow_btc")]
        / 1000,
        "o--",
        color=RED,
        ms=4,
        label="Model · 30-day endpoints",
    )
    a.set_ylabel("Stock (thousand BTC)")
    timeline(a, s)
    key(a, 2)
    a.set_ylim(-80, 1550)
    note(
        a,
        s.days[step * len(summaries) - 1],
        0,
        "Nov 14   Last complete window",
        -30,
        32,
        RED,
    )
    months = np.array([d.month for d in s.days])
    x = np.unique(months)
    net = [flows[months == m].sum() / 1000 for m in x]
    ends = np.r_[s.start, [s.spot[months == m][-1] for m in x]]
    for ax, y, unit, col in [
        (b, net, "Net flow\n(thousand BTC)", TEAL),
        (c, 100 * (ends[1:] / ends[:-1] - 1), "BTC return\n(%)", BLUE),
    ]:
        ax.bar(x, y, color=col, width=0.65)
        ax.axhline(0, color=INK, lw=0.8)
        ax.set_xlim(1.5, 12.5)
        ax.set_ylabel(unit, fontsize=8.5)
    b.set_xticks([])
    c.set_xticks(
        x,
        ["Feb*", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec*"],
    )
    return fig


def attribution(s):
    fig, axs = plt.subplots(
        2,
        2,
        figsize=(6.5, 4.6),
        layout="constrained",
        gridspec_kw={"height_ratios": [1, 1.45]},
    )
    peak = s.spot.argmax()
    fall = 100 * (1 - s.spot[peak:].min() / s.spot[peak])
    low = 100 * s.hr.min() / s.cut["estimated_active_hashrate_ehs"]
    names = ["Difficulty", "Equity link", "Pool routing", "Fees", "Liquidity"]
    for (top, bottom), metric, seen, title, unit in [
        (axs[:, 0], "max_log_price_drawdown", fall, "Largest price fall (%)", 1),
        (
            axs[:, 1],
            "min_active_hashrate_fraction",
            low,
            "Lowest mining power (%)",
            100,
        ),
    ]:
        rows = [
            r
            for r in s.shapley
            if r["record_type"] == "main_effect" and r["estimand"] == metric
        ]
        off, on = (float(rows[0][k]) for k in ["all_disabled_mean", "all_enabled_mean"])
        level = [
            100 * (1 - np.exp(-v)) if unit == 1 else 100 * v for v in (off, on)
        ] + [seen]
        for i, (v, color) in enumerate(zip(level, ["#e3a27f", RED, BLUE])):
            top.barh(i, v, color=color, height=0.6)
            top.annotate(
                f"{v:.1f}" if v else "0",
                (v, i),
                xytext=(4, 0),
                textcoords="offset points",
                va="center",
                weight="bold",
            )
        top.set_yticks(range(3), ["Model, links off", "Model, links on", "Observed"])
        top.set_ylim(2.5, -0.5)
        top.set_xlim(0, 112)
        top.set_xticks([])
        top.set_title(title, size=9, weight="bold", loc="left")
        for i, r in enumerate(rows):
            v = float(r["shapley_mean"]) * unit
            if i % 2 == 0:
                bottom.axhspan(i - 0.45, i + 0.45, color=PALE, zorder=-2)
            worse = v > 0 if top is axs[0, 0] else v < 0
            bottom.barh(i, v, color=RED if worse else BLUE, height=0.4)
            text = "0" if not v else f"{v:+.2f}" if abs(v) >= 0.01 else "±0.00"
            bottom.annotate(
                text.replace("-", "−"),
                (v, i),
                xytext=(-4 if v < -0.01 else 4, 0),
                textcoords="offset points",
                ha="right" if v < -0.01 else "left",
                va="center",
                size=8.5,
            )
        bottom.axvline(0, color=INK, lw=0.9)
        bottom.set_yticks(range(5), [f"{i}   {n}" for i, n in enumerate(names, 1)])
        bottom.set_ylim(4.5, -0.5)
    axs[1, 0].set_xlim(-0.05, 1.5)
    axs[1, 1].set_xlim(-7.4, 1.6)
    axs[1, 0].set_xlabel("Change per link (log points)")
    axs[1, 1].set_xlabel("Change per link (percentage points)")
    for a in axs.flat:
        a.tick_params(length=0, pad=5)
    for a in axs[:, 1]:
        a.tick_params(labelleft=False)
    return fig


def warnings(s):
    fig, (a, b) = chart(3.42, 1, ncols=2, sharey=True)
    labels = {
        "p1_hashprice_forward": ("Hashrate · 7 days", 6, 10),
        "p2_epoch_dilation_warning": ("Slow epoch", 7, -5),
        "p2_downward_retarget_warning": ("Lower difficulty", -4, -5),
        "p2_daily_forward_retarget": ("Retarget · 14 days", 9, 1),
        "p3_etf_forward_session_acute_outflow": ("Fund outflow · 5 sessions", 7, -2),
        "p3_cme_pre_interval_contraction": ("Futures contraction", -6, 9),
        "composite_forward_horizon": ("Price drop · 5 days", 8, 3),
        "p1_hashprice_coincident": ("Hashrate", 7, 7),
        "p3_etf_coincident_net_outflow": ("Net outflow", 9, -6),
        "p3_etf_coincident_acute_outflow": ("Large outflow", 8, 7),
        "p3_cme_in_interval_contraction": ("Futures contraction", -9, -6),
        "p3_cme_in_interval_acute_unwind": ("Large unwind", -6, 11),
        "composite_coincident": ("Price drop", 8, 5),
    }
    for ax, title in [(a, "Before the event"), (b, "Same day or interval")]:
        ax.set_xlim(-0.04, 1.04)
        ax.set_ylim(-0.04, 1.1)
        ax.plot([0, 1], [0, 1], "--", color=GRAY, lw=1)
        ax.set_xticks(np.arange(0, 1.1, 0.2))
        ax.set_xlabel("False-alarm rate")
        ax.set_title(title, size=9, weight="bold")
    a.set_ylabel("Recall")
    a.text(0.56, 0.42, "No skill", rotation=40, size=8, color=GRAY)
    for r in s.warnings:
        if not r["false_alarm_rate"]:
            continue
        ax = a if r["record_type"].endswith("predictive") else b
        x, y = float(r["false_alarm_rate"]), float(r["recall"])
        text, dx, dy = labels[r["date_or_label"]]
        col = RED if text.startswith("Price") else BLUE
        ax.plot(x, y, "D" if col == RED else "o", color=col, ms=5)
        note(ax, x, y, text, dx, dy, col)
    return fig


def limits(s):
    fig, a = panel(3, "Model boundaries  /  schematic")
    for x, label in [(1, "Included"), (51, "Not established")]:
        a.text(x, 81, label, weight="bold")
    for i, (left, right) in enumerate(
        [
            ("Historical replay with equity data", "Future Bitcoin prices"),
            (
                "Four representative mining fleets",
                "Each operator’s actual shutdown price",
            ),
            ("Control inferred from block shares", "Who chose every block template"),
            ("Queue-based fee response", "Every transaction’s bid and priority"),
            ("Redemptions and limited market depth", "Two-way demand for fund shares"),
        ]
    ):
        y = 64 - i * 15
        box(a, 1, y, 48, 13, left, color=TEAL)
        box(a, 51, y, 48, 13, right, color=RED)
    return fig


def models():
    return json.loads((PAPER / "inputs/forecast-models.json").read_bytes())


def findings(s):
    fig, a = panel(5, "Which model for which question")
    rows = [
        (
            "Should I buy, sell or hold bitcoin?",
            "Joint model: out when rhythm + network or market stress warns; tested on the past",
            BLUE,
        ),
        (
            "How strongly will the price move?",
            "Regression on recent swings; no gain in percentage points since 2023",
            TEAL,
        ),
        (
            "How likely is a move of 4% tomorrow or a fall of 10% this week?",
            "Logistic regression on recent swings",
            TEAL,
        ),
        (
            "How will mining difficulty change next?",
            "Pace of the blocks so far, combined with past epochs",
            TEAL,
        ),
        (
            "How much will all users pay in fees tomorrow or this week?",
            "Regression on recent fees; for tomorrow also weekday, blocks and swings",
            TEAL,
        ),
        (
            "Where will the price go?",
            "No model we tested. Assume no change and state the range.",
            RED,
        ),
        (
            "What if funds only sold and miners left together?",
            "The coupled model, as a thought experiment, not as a forecast",
            GRAY,
        ),
    ]
    for i, (question, answer, color) in enumerate(rows):
        box(a, 1, 79.5 - i * 13, 98, 11.5, question, answer, color=color)
    return fig


def forecasts(s):
    """Error reduction against the best simple rule: what passed and what failed."""
    r = models()
    fig, a = chart(6.1)
    a.grid(False)
    a.axvline(0, color=INK, lw=1)
    left, right = -47, 53
    y, ticks, names = 0, [], []
    for title, rows, color in [
        ("Passed the main test", r["passed"], TEAL),
        ("Failed", [q for q in r["failed"] if "between" not in q], RED),
    ]:
        a.text(left + 1, y, title, weight="bold", size=9, va="center", color=color)
        y += 1
        for q in rows:
            if len(ticks) % 2 == 0:
                a.axhspan(y - 0.5, y + 0.5, color=PALE, zorder=-2)
            if "test" in q:
                a.barh(y, q["test"], height=0.52, color=color, zorder=1)
                points = q["later"]
            else:
                points = [q["A"], q["B"]]
                a.plot(points, [y, y], color=GRID, lw=2, zorder=1)
            for x, face in zip(points, ["white", INK], strict=True):
                if x < left:
                    a.plot(left + 1.2, y, "<", color=INK, mfc=face, ms=6, zorder=3)
                else:
                    a.plot(x, y, "o", color=INK, mfc=face, mew=1.2, ms=5.5, zorder=3)
            ticks.append(y)
            names.append(q["name"])
            y += 1
        y += 0.4
    a.set_yticks(ticks, names)
    a.set_ylim(y - 0.6, -1.6)
    a.set_xlim(left, right)
    a.set_xticks(range(-40, 51, 20), ["−40%", "−20%", "0", "+20%", "+40%"])
    a.set_xlabel("Error reduction against the best simple rule")
    a.text(-1.5, -1, "Worse", size=8, weight="bold", color=RED, ha="right")
    a.text(1.5, -1, "Better", size=8, weight="bold", color=TEAL)
    a.barh([0], [np.nan], color=TEAL, label="Main test")
    a.plot([], [], "o", color=INK, mfc="white", mew=1.2, ms=5.5, label="First period")
    a.plot([], [], "o", color=INK, ms=5.5, label="Second period")
    key(a, 3)
    return fig


def risk(s):
    r = models()
    fig, axs = chart(3.1, 1, ncols=2, sharey=True)
    for a, name, title in [
        (axs[0], "move_fifths", "Move of 4% or more tomorrow"),
        (axs[1], "fall_fifths", "Fall of 10% or more within 7 days"),
    ]:
        x = np.arange(5)
        for i, (period, color) in enumerate(
            zip(r[name], [BLUE, "#8fb9d3"], strict=True)
        ):
            rows = r[name][period]
            a.bar(
                x + (i - 0.5) * 0.38,
                series(rows, "observed"),
                0.36,
                color=color,
                label=period.replace("-", "–"),
            )
            a.plot(
                x + (i - 0.5) * 0.38,
                series(rows, "risk"),
                "D",
                color=RED,
                ms=4,
                label="Forecast" if i else None,
            )
        a.set_title(title, size=9, weight="bold", loc="left", pad=20)
        a.set_xticks(x, ["Lowest", "", "Middle", "", "Highest"])
        a.set_xlabel("Days grouped by forecast risk")
        a.set_ylim(0, 47)
        a.set_yticks(range(0, 41, 10), [f"{v}%" for v in range(0, 41, 10)])
        a.legend(
            loc="lower left",
            bbox_to_anchor=(-0.02, 0.985),
            ncols=3,
            frameon=False,
            borderaxespad=0,
            columnspacing=0.9,
            handlelength=1.1,
            handletextpad=0.4,
            fontsize=8,
        )
    axs[0].set_ylabel("How often it happened")
    return fig


def adjustment(s):
    r = models()["difficulty"]
    fig, axs = chart(3.0, 1, ncols=2, sharey=True)
    x = np.arange(5, 100, 10)
    for a, period, n in zip(axs, ["2016-2022", "2023-2026"], r["epochs"], strict=True):
        for name, label, color, style in [
            ("no change", "No change", GRAY, ":"),
            ("known part", "Known blocks only", "#8fb9d3", "-"),
            ("pace", "Pace alone", BLUE, "--"),
            ("model", "Model", RED, "-"),
        ]:
            y = np.array(r[period][name])
            a.plot(
                x,
                np.where(y > 7.4, np.nan, y),
                style,
                color=color,
                lw=2.2 if name == "model" else 1.5,
                label=label,
            )
        a.set_title(
            f"{period.replace('-', '–')}  ·  {n} epochs",
            size=9,
            weight="bold",
            loc="left",
        )
        a.set_xlim(0, 100)
        a.set_ylim(0, 7.4)
        a.set_xticks(range(0, 101, 25), [f"{v}%" for v in range(0, 101, 25)])
        a.set_xlabel("Share of the epoch's blocks known")
    axs[0].set_ylabel("Mean error (percentage points)")
    fig.legend(
        *axs[0].get_legend_handles_labels(),
        loc="outside upper left",
        ncols=4,
        frameon=False,
    )
    return fig


def year(s):
    r = models()
    fig, (a, b) = chart(4.5, 2, sharex=True, height_ratios=[1.45, 1])
    q = r["range_2026"]
    days = [date.fromisoformat(d) for d in q["days"]]
    low, high, ret = (np.array(q[k]) for k in ("low", "high", "ret"))
    out = (ret < low) | (ret > high)
    a.fill_between(days, low, high, color="#cfe3ee", lw=0, label="90% range")
    a.plot(np.array(days)[~out], ret[~out], "o", color=BLUE, ms=2.6, label="Inside")
    a.plot(np.array(days)[out], ret[out], "D", color=RED, ms=4, label="Outside")
    a.set_ylabel("Daily price change")
    a.set_yticks([-10, -5, 0, 5, 10], ["−10%", "−5%", "0", "+5%", "+10%"])
    key(a, 3)
    q = r["fees_2026"]
    b.plot(days, q["observed"], color=GRAY, lw=1.1, label="Observed")
    b.plot(days, q["forecast"], color=RED, lw=1.4, label="Forecast one day before")
    b.set_ylabel("Fees (BTC per day)")
    b.set_ylim(0, None)
    key(b, 2)
    ticks = [date(2026, m, 1) for m in range(3, 13)]
    b.set_xticks(
        ticks, ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    )
    b.set_xlim(days[0], days[-1])
    return fig


def reach(s):
    """Gain of the unchanged model form against the best simple rule, by horizon."""
    fig, axs = chart(4.7, 2, ncols=2, sharex=True)
    limits = [(-105, 60), (-30, 22), (-26, 30), (-45, 50)]
    for a, (title, periods), (low, high) in zip(
        axs.flat, models()["reach"].items(), limits, strict=True
    ):
        a.axhline(0, color=INK, lw=1)
        for (period, q), color, shift in zip(
            periods.items(), [BLUE, RED], [0.97, 1.03], strict=True
        ):
            x, y, shown = (np.array(q[k]) for k in ("days", "gain", "shown"))
            x = x * shift
            a.fill_between(x, q["low"], q["high"], color=color, alpha=0.13, lw=0)
            a.plot(x, y, color=color, lw=1.5, label=period.replace("-", "–"))
            a.plot(x[shown], y[shown], "o", color=color, ms=5)
            a.plot(x[~shown], y[~shown], "o", color=color, mfc="white", ms=5)
        a.set_title(title, size=9, weight="bold", loc="left")
        a.set_ylim(low, high)
        a.yaxis.set_major_formatter(
            lambda v, _: f"{v:+.0f}%".replace("-", "−") if v else "0"
        )
        a.set_xscale("log")
        a.set_xticks([1, 2, 3, 5, 7, 14, 30, 60], [1, 2, 3, 5, 7, 14, 30, 60])
        a.minorticks_off()
    for a in axs[1]:
        a.set_xlabel("Horizon in days")
    handles, labels = axs[0, 0].get_legend_handles_labels()
    for face, label in [(GRAY, "Gain shown"), ("white", "Not shown")]:
        handles.append(plt.Line2D([], [], marker="o", ls="", color=GRAY, mfc=face))
        labels.append(label)
    fig.legend(handles, labels, loc="outside upper left", ncols=4, frameon=False)
    return fig


def families(s):
    fig, a = panel(3.3, "Three families of models in this paper")
    for x, title, lines, verdict, color in [
        (
            1,
            "February models",
            "Four separate risk models\nfrom our earlier study.\nConditional: what if the\nprice falls to a given level?",
            "Difficulty did not\nfollow the price down.",
            RED,
        ),
        (
            34.5,
            "Coupled model",
            "Five linked parts in one\nsimulation: blocks, miners,\npools, fees, liquidity.\nDated: February–December.",
            "It simulated a collapse\nthat did not happen.",
            RED,
        ),
        (
            68,
            "Forecast models",
            "Eight small models, each\nfor one question.\nLearned from history,\ntested on other years.",
            "Eight passed the main\ntest. Three also passed\nfour further checks.",
            TEAL,
        ),
    ]:
        a.add_patch(Rectangle((x, 6), 31, 80, facecolor=PALE, lw=0))
        a.plot([x, x + 31], [86, 86], color=color, lw=2.5, solid_capstyle="butt")
        a.text(x + 2, 80, title, size=10.5, weight="bold", va="top")
        a.text(x + 2, 68, lines, size=8.5, va="top", linespacing=1.45)
        a.text(
            x + 2,
            24,
            verdict,
            size=9,
            weight="bold",
            va="top",
            color=color,
            linespacing=1.4,
        )
    return fig


def causes(s):
    """Final median price of the coupled model after switching off one kind of sale."""
    doc = json.loads((PAPER / "inputs/collapse-causes.json").read_bytes())
    runs = {v["name"]: v["runs"] for v in doc["versions"]}
    fig, a = plt.subplots(figsize=(6.5, 3.1), layout="constrained")
    for i, (name, label, color) in enumerate(
        [
            ("control", "As tested", RED),
            ("nocorp", "No sales by the company", "#e3a27f"),
            ("nofunds", "No withdrawals from funds", "#e3a27f"),
            ("nomargin", "No forced sales by leveraged traders", "#e3a27f"),
            ("nodepth", "Constant market depth", "#e3a27f"),
            ("nofundsmargin", "Neither withdrawals nor forced sales", TEAL),
        ]
    ):
        prices = np.array([r["final_price_usd"]["q50"] for r in runs[name]]) / 1000
        first = prices[0]
        a.barh(i, first, color=color, height=0.6)
        a.plot([prices.min(), prices.max()], [i, i], color=INK, lw=1.4)
        a.annotate(
            f"${first:.1f}k",
            (prices.max(), i),
            xytext=(5, 0),
            textcoords="offset points",
            va="center",
            weight="bold",
        )
        a.annotate(label, (-1, i), ha="right", va="center", annotation_clip=False)
    seen = doc["observed_final_price_usd"] / 1000
    a.axvline(seen, color=BLUE, lw=1.6, ls="--", zorder=0)
    a.text(seen, -0.62, f"Market ${seen:.1f}k", color=BLUE, ha="center", va="bottom")
    a.set_ylim(5.5, -0.6)
    a.set_xlim(0, 64)
    a.set_yticks([])
    a.set_xlabel("Median price on December 6, 2026 (thousand dollars)")
    a.tick_params(length=0, pad=5)
    return fig


def others(s):
    """Networks, other risk models and economic data against the published models."""
    doc = json.loads((PAPER / "inputs/other-models.json").read_bytes())
    fig, a = plt.subplots(figsize=(6.5, 3.9), layout="constrained")
    a.axvline(0, color=INK, lw=1)
    left, right, y, ticks, names = -5.2, 12.6, 0, [], []
    looks = {
        "networks": (BLUE, "o", "Neural networks"),
        "risk models": (TEAL, "s", "Other risk models"),
        "economic data": (RED, "^", "Economic data, past values"),
    }
    for title, targets in [
        ("Risk, against our published models", ["S1", "S7", "Q1", "F7"]),
        ("Price, against a constant guess", ["C1", "C7", "C30", "D1", "D7", "D30"]),
    ]:
        a.text(left + 0.15, y, title, weight="bold", size=9, va="center").set_bbox(
            {"facecolor": "white", "lw": 0, "pad": 1.5}
        )
        y += 1
        for target in targets:
            if len(ticks) % 2 == 0:
                a.axhspan(y - 0.5, y + 0.5, color=PALE, zorder=-2)
            for q in doc["tests"]:
                if q["target"] == target:
                    color, mark, _ = looks[q["group"]]
                    a.plot(q["gain"], y, mark, color=color, ms=6, alpha=0.75, mew=0)
            if target in doc["hindsight"]:
                known = doc["hindsight"][target]["hindsight"]["both"]
                a.plot(known, y, "D", color=GRAY, mfc="white", mew=1.4, ms=6)
            ticks.append(y)
            names.append(doc["names"][target])
            y += 1
        y += 0.25
    for color, mark, label in looks.values():
        a.plot([], [], mark, color=color, ms=6, alpha=0.75, mew=0, label=label)
    label = "Economic data, only in hindsight"
    a.plot([], [], "D", color=GRAY, mfc="white", mew=1.4, ms=6, label=label)
    a.set_yticks(ticks, names)
    a.set_ylim(y - 0.6, -1.5)
    a.set_xlim(left, right)
    a.set_xticks(range(-4, 13, 4), ["−4%", "0", "+4%", "+8%", "+12%"])
    a.text(-0.25, -0.95, "Worse", size=8.6, weight="bold", color=RED, ha="right")
    a.text(0.25, -0.95, "Better", size=8.6, weight="bold", color=TEAL)
    a.set_xlabel("Error reduction, 2020 to December 2026")
    a.tick_params(length=0, pad=5)
    key(a, 2)
    return fig


def headline(s):
    """Simplified title-page headline figure sized natively for 1:1 inclusion on Page 1."""
    doc = newest("curves10")
    days = [date.fromisoformat(d) for d in doc["dates"]]
    fig, a = plt.subplots(figsize=(5.5, 1.62), layout="constrained")
    band = doc["chimpanzees"]
    a.fill_between(days, band["5"], band["95"], color=PALE, lw=0, zorder=-2)
    looks = [
        ("Either alarm", "Joint alarm", RED, "-", 1.9, 1.38),
        ("Halving clock", "Halving clock", PURPLE, "-", 1.1, 0.72),
        ("Bitcoin held", "Bitcoin held", INK, "--", 1.25, 1.0),
        ("World shares held", "World shares", GRAY, "--", 1.1, 0.94),
    ]
    for key_name, label, color, style, width, shift in looks:
        a.plot(days, doc["values"][key_name], style, color=color, lw=width)
        end = doc["final"][key_name]
        val_txt = f"${end / 1e6:.2f}M"
        a.text(
            days[-1] + timedelta(days=38),
            end * shift,
            f"{label}  {val_txt}",
            color=color,
            size=7.0,
            va="center",
            weight="bold" if width > 1.5 else "normal",
        )
    a.text(
        date(2024, 9, 1),
        6.5e4,
        "90% of chimpanzees",
        size=6.8,
        color=GRAY,
        va="center",
    )
    a.set_yscale("log")
    a.set_ylim(3.8e4, 1.0e7)
    a.set_yticks([1e5, 1e6, 5e6], ["$100k", "$1M", "$5M"])
    a.set_yticks([], minor=True)
    a.grid(axis="y", color=GRID, lw=0.6)
    a.set_xlim(days[0], days[-1] + timedelta(days=920))
    a.set_xticks([date(y, 1, 1) for y in range(2020, 2027)], range(2020, 2027))
    a.tick_params(length=0, pad=3.5, labelsize=7.0)
    return fig


def strategies(s):
    """What $100,000 became, with the calls of the leading model."""
    doc = newest("curves10")
    days = [date.fromisoformat(d) for d in doc["dates"]]
    fig, a = chart(3.35)
    band = doc["chimpanzees"]
    a.fill_between(days, band["5"], band["95"], color=PALE, lw=0, zorder=-2)
    looks = {
        "Either alarm": (RED, "-", 2.1, 1.42),
        "Halving clock": (PURPLE, "-", 1.1, 1.0),
        "Rhythm + bubble network": (BLUE, "-", 1.6, 0.62),
        "Bitcoin held": (INK, "--", 1.3, 1),
        "World shares held": (GRAY, "--", 1.1, 1),
    }
    words = {
        "Either alarm": "Joint model",
        "Halving clock": "Halving clock, no model",
        "Rhythm + bubble network": "Leading model",
    }
    for name, (color, style, width, shift) in looks.items():
        a.plot(days, doc["values"][name], style, color=color, lw=width)
        end = doc["final"][name]
        a.text(
            days[-1] + timedelta(days=35),
            end * shift,
            f"{words.get(name, name)}\n{amount(end)}",
            color=color,
            size=8,
            va="center",
            linespacing=1.2,
            weight="bold" if width > 1.5 else "normal",
        )
    spots = [
        (date(2020, 3, 1), 5.3e4, "left"),
        (date(2022, 1, 4), 2.6e6, "center"),
        (date(2023, 2, 20), 1.25e5, "center"),
        (date(2025, 7, 10), 8.2e6, "center"),
    ]
    for call, (u, v, side) in zip(
        doc["calls_of_the_leading_model"], spots, strict=True
    ):
        buy = call["asset"] == "B"
        x, y = date.fromisoformat(call["day"]), call["money"]
        if side == "center":
            a.plot([x, x], [y, v], color=BLUE, lw=0.8, zorder=1)
        a.plot(x, y, "^" if buy else "v", color=BLUE, ms=9, mec="white", zorder=5)
        a.text(
            u if side == "left" else x,
            v,
            f"{'BUY' if buy else 'SELL'} at ${call['bitcoin']:,}",
            size=8,
            weight="bold",
            color=BLUE,
            ha=side,
            va="center",
            bbox={"facecolor": "white", "lw": 0, "pad": 1.2, "alpha": 0.85},
        )
    a.text(date(2024, 8, 1), 7.6e4, "90% of the chimpanzees", size=8, color=GRAY)
    a.set_yscale("log")
    a.set_ylim(4.3e4, 1.15e7)
    a.set_yticks([1e5, 1e6], ["$100,000", "$1 million"])
    a.set_yticks(
        [2e5, 5e5, 2e6, 5e6],
        ["$200,000", "$500,000", "$2 million", "$5 million"],
        minor=True,
    )
    a.tick_params(which="minor", length=0, pad=5)
    a.grid(axis="y", which="minor", color=GRID, lw=0.6)
    a.set_xlim(days[0], days[-1] + timedelta(days=800))
    a.set_xticks([date(y, 1, 1) for y in range(2020, 2027)], range(2020, 2027))
    return fig


def latest(name):
    return json.loads((ROUND_9 / f"{name}.json").read_bytes())


def newest(name):
    return json.loads((ROUND_10 / f"{name}.json").read_bytes())


def fresh(name):
    return json.loads((ROUND_11 / f"{name}.json").read_bytes())


def result(name):
    return json.loads((ROUND_8 / f"{name}.json").read_bytes())


def amount(value):
    if value < 1e6:
        return f"${value / 1e3:.0f},000"
    return f"${value / 1e6:.1f} million"


def dollars(a, low, high):
    """Logarithmic money axis along x."""
    a.set_xscale("log")
    a.set_xlim(low, high)
    ticks = [2e5, 5e5, 1e6, 2e6, 5e6]
    words = ["$200,000", "$500,000", "$1 million", "$2 million", "$5 million"]
    a.set_xticks(ticks, words)
    a.set_xticks([], minor=True)
    a.set_xlim(low, high)
    a.grid(axis="x", color=GRID, lw=0.6)
    a.grid(visible=False, axis="y")


def chance(s):
    """Daily calls of every strategy against the same calls at other times."""
    doc = result("chance8")
    words = {
        "Average of nine models": "Average of nine models",
        "Boosted trees, all data and halving": "Trees, all data and halving",
        "Learned four-year rhythm": "Learned four-year rhythm",
        "Market stress and credit": "Market stress and credit",
        "Inputs that kept their sign": "Inputs that kept their sign",
        "Network trained once": "Network, trained once",
        "Network trained further": "Network, trained further",
        "All kinds of data, no halving": "All data, no halving",
        "Rhythm + network for the rest": "Rhythm + network",
        "Network that weights seven models": "Network that weights models",
        "Network with the rhythm, three coins": "Network, three coins",
        "Halving clock (crude rule)": "Halving clock, a crude rule",
        "Price above its 200-day average (crude rule)": "200-day average, a crude rule",
    }
    fig, axs = plt.subplots(1, 2, figsize=(6.5, 4.1), layout="constrained", sharey=True)
    for a, key_, low, high, scale, title in [
        (axs[0], "hit", "hit_low", "hit_high", 100, "Right calls, % of days"),
        (axs[1], "advantage", "adv_low", "adv_high", 1, "Advantage in 30 days, points"),
    ]:
        for i, name in enumerate(words):
            row = doc["models"][name]
            crude = "crude" in name
            y = -i - 0.6 * crude
            a.plot(
                [scale * row[low], scale * row[high]],
                [y, y],
                color=GRID,
                lw=7,
                solid_capstyle="butt",
            )
            a.plot(scale * row[key_], y, "o", color=PURPLE if crude else BLUE, ms=5)
        held = scale * doc["always_bitcoin"][key_]
        a.axvline(held, color=INK, lw=1, ls="--", zorder=0)
        a.set_title(title, size=9, loc="left", color=INK)
        a.tick_params(length=0, pad=4)
    axs[0].text(44.4, 0.95, "always Bitcoin", size=8, color=INK, ha="left", va="center")
    axs[0].set_xlim(29, 51)
    axs[0].set_ylim(-13.4, 1.4)
    axs[0].set_yticks(
        [-i - 0.6 * ("crude" in name) for i, name in enumerate(words)], words.values()
    )
    return fig


def crude(s):
    """Money of crude rules next to the strategies, with neighboring settings."""
    doc, ours = result("rules8")["rules"], result("chance8")["models"]
    rows = [
        ("Boosted trees, all data and halving", None, RED),
        ("Halving clock", "out 18 to 30 months after a halving", PURPLE),
        ("Learned four-year rhythm", None, RED),
        ("Average of nine models", None, RED),
        ("Best of the last year", "Bitcoin, shares or bills", PURPLE),
        ("Buy the dip", "buy at half the high, sell at a new one", PURPLE),
        ("Market value against purchase value", "sell above 3.5, buy below 1", PURPLE),
        ("Sell in May", "buy in November", PURPLE),
        ("Sell after a fall", "20% down: out; 20% up: in", PURPLE),
        ("Two averages cross", "50 and 200 days", PURPLE),
        ("Price above its average", "200 days", PURPLE),
        ("Mayer multiple", "sell at 2.4 times the average", PURPLE),
        ("Bitcoin held", None, INK),
        ("Half and half, rebalanced monthly", "Bitcoin and shares", INK),
        ("Fear and greed", "buy below 20, sell above 80", PURPLE),
        ("World shares held", None, INK),
    ]
    fig, a = plt.subplots(figsize=(6.5, 4.9), layout="constrained")
    labels = []
    for i, (name, words, color) in enumerate(rows):
        row = ours[name] if name in ours else doc[name]
        if "low" in row and row.get("settings", 1) > 1:
            a.plot([row["low"], row["high"]], [-i, -i], color=GRID, lw=7, zorder=1)
        a.plot(row["final"], -i, "o", color=color, ms=5.5, zorder=3)
        title = "Trees, all data and halving" if name.startswith("Boosted") else name
        labels.append(f"{title}\n{words}" if words else title)
    a.axvline(result("rules8")["bitcoin"], color=INK, lw=1, ls="--", zorder=0)
    a.set_yticks([-i for i in range(len(rows))], labels, size=8, linespacing=1.15)
    a.set_ylim(-len(rows) + 0.4, 0.6)
    dollars(a, 1.7e5, 7e6)
    a.tick_params(length=0, pad=4)
    return fig


def settings(s):
    """End values of 75 settings of the rule for each of five models."""
    doc = result("grid8")
    words = {
        "Learned four-year rhythm": "Learned four-year rhythm",
        "Inputs that kept their sign": "Inputs that kept their sign",
        "Market stress and credit": "Market stress and credit",
        "Boosted trees, all data and halving": "Trees, 85 inputs with halving",
        "Momentum of the price": "Past returns of Bitcoin",
    }
    fig, a = plt.subplots(figsize=(6.5, 2.9), layout="constrained")
    rng = np.random.default_rng(1)
    for i, name in enumerate(words):
        cells = [c for c in doc["cells"] if c["model"] == name]
        value = [c["final"] for c in cells]
        a.plot(
            value,
            -i + rng.uniform(-0.24, 0.24, len(value)),
            "o",
            color=BLUE,
            alpha=0.35,
            mew=0,
            ms=4.5,
        )
        ours = next(
            c["final"]
            for c in cells
            if (c["horizon"], c["threshold"], c["every"]) == (30, 0.5, 1)
        )
        a.plot(ours, -i, "D", color=RED, ms=6, mec="white")
    a.axvline(result("rules8")["bitcoin"], color=INK, lw=1, ls="--", zorder=0)
    a.text(6.6e5, 0.62, "Bitcoin held", size=8, ha="right", va="center")
    a.set_yticks([-i for i in range(len(words))], words.values())
    a.set_ylim(-4.5, 0.85)
    dollars(a, 2e5, 6e6)
    a.tick_params(length=0, pad=4)
    return fig


def chain(a, y, boxes, height=5.4, size=7.5):
    """Boxes from left to right, joined by arrows; each is (x, width, text, color)."""
    for i, (x, w, text, color) in enumerate(boxes):
        face = {RED: "#fff0e8", TEAL: "#e4f3ef", PURPLE: "#f2ebf7"}.get(color, PALE)
        a.add_patch(Rectangle((x, y), w, height, facecolor=face, lw=0))
        a.plot([x, x], [y, y + height], color=color, lw=1.6, solid_capstyle="butt")
        a.text(x + 0.9, y + height / 2, text, size=size, va="center", linespacing=1.25)
        if i:
            left = boxes[i - 1][0] + boxes[i - 1][1]
            arrow(a, left + 0.3, y + height / 2, x - 0.3, y + height / 2)


def designs(s):
    """Networks of the strategies: inputs, layers, neurons, weights and outputs."""
    doc = result("comb8")["models"] | result("comb8b")
    fig, a = panel(8.3, "Networks in the strategies: from the inputs to the forecast")
    all_, state = "88 inputs\nof the day", "12 inputs on\nthe economy"
    both = "88 inputs +\nrhythm (2)"
    wave = "Learned\nrhythm"
    # title, key, weights, their parts, size, boxes, statistical partner, joint
    rows = [
        (
            "Network alone",
            "NET",
            1526,
            "1,424 + 102",
            "2 layers · 16 hidden · 6 outputs",
            [all_, "16 units\ntanh", "6 returns: 2\nassets, 3 dates"],
            None,
            "",
        ),
        (
            "Average of both",
            "AVERAGE",
            1526,
            "1,424 + 102",
            "2 layers · 16 hidden · 6 outputs",
            [all_, "16 units\ntanh", "6 returns: 2\nassets, 3 dates"],
            wave,
            "half and\nhalf",
        ),
        (
            "Network for the rest",
            "RESIDUAL",
            1441,
            "1,424 + 17",
            "2 layers · 16 hidden · 1 output",
            [all_, "16 units\ntanh", "1 output:\nthe rest"],
            wave,
            "sum of\nboth",
        ),
        (
            "Very small network for the rest",
            "SMALL REST",
            57,
            "52 + 5",
            "2 layers · 4 hidden · 1 output",
            [state, "4 units\ntanh", "1 output:\nthe rest"],
            wave,
            "sum of\nboth",
        ),
        (
            "Learned trust",
            "TRUST",
            1441,
            "+ 2 for trust",
            "2 layers · 16 hidden · 1 output",
            [all_, "16 units\ntanh", "1 output:\nreturn"],
            wave,
            "2 weights,\nmonthly",
        ),
        (
            "Weights for seven models",
            "GATE",
            167,
            "104 + 63",
            "2 layers · 8 hidden · 7 outputs",
            [state, "8 units\ntanh", "7 weights\n(softmax)"],
            "7 statistical\nmodels",
            "weighted\nmean",
        ),
        (
            "Rhythm inside, three coins",
            "THREE COINS",
            3491,
            "in 3 layers",
            "3 layers · 48 hidden · 3 outputs",
            [both, "32, then 16\nunits, tanh", "3 returns:\n3 dates"],
            None,
            "",
        ),
        (
            "Network names the asset",
            "CLASSIFIER",
            1507,
            "1,456 + 51",
            "2 layers · 16 hidden · 3 outputs",
            [both, "16 units\ntanh", "3 chances\n(softmax)"],
            None,
            "",
        ),
        (
            "Features for a regression",
            "FEATURES",
            1441,
            "+ 18 refitted",
            "2 layers · 16 hidden, frozen in 2019",
            [all_, "16 units,\nfixed in 2019", "16 features"],
            wave,
            "regression,\nmonthly",
        ),
    ]
    for x, text, align in [
        (1, "Design: inputs, hidden units, outputs, statistical partner", "left"),
        (75.5, "$100,000 became", "left"),
        (99, "Weights", "right"),
    ]:
        a.text(x, 92.4, text, size=8, color=GRAY, ha=align, va="center")
    for i, (title, key_, weights, split, size_, parts, partner, join) in enumerate(
        rows
    ):
        top = 90 - 10 * i
        a.plot([0, 100], [top + 0.4, top + 0.4], color=GRID, lw=0.6)
        a.text(1, top - 1.2, f"{i + 1}  {title}", size=8.5, weight="bold", va="center")
        a.text(73.8, top - 1.2, size_, size=7.2, color=BLUE, ha="right", va="center")
        boxes = [
            (1, 14, parts[0], BLUE),
            (18, 13.5, parts[1], BLUE),
            (34.5, 13, parts[2], BLUE),
        ]
        y = top - 8.6
        if partner:
            boxes += [(50.5, 11, join, RED)]
        chain(a, y, boxes, size=7.3)
        if partner:
            a.add_patch(Rectangle((62.8, y), 11, 5.4, facecolor="#e4f3ef", lw=0))
            a.plot([73.8, 73.8], [y, y + 5.4], color=TEAL, lw=1.6)
            a.text(63.3, y + 2.7, partner, size=7.1, va="center", linespacing=1.2)
            arrow(a, 62.6, y + 2.7, 61.8, y + 2.7)
        row = doc[key_]
        a.text(
            75.5,
            y + 3.7,
            amount(row["final"]),
            size=9,
            weight="bold",
            va="center",
            color=RED,
        )
        a.text(
            75.5,
            y + 0.9,
            f"{row['runs_better_than_rhythm']} of 9 runs better",
            size=7,
            va="center",
        )
        a.text(
            99, y + 3.7, f"{weights:,}", size=9, weight="bold", ha="right", va="center"
        )
        a.text(99, y + 0.9, split, size=7, color=GRAY, ha="right", va="center")
    return fig


def swingnets(s):
    """Networks for price swings: inputs, layers, neurons, weights and outputs."""
    doc = result("swing8")
    fig, a = panel(8.3, "Networks for price swings: from the inputs to the forecast")
    days = "64 days x\n30 values"
    # title, key, weights, size, boxes from the inputs to the outputs
    rows = [
        (
            "Dense network",
            "N1-a",
            "599",
            "3 layers · 32 hidden · 7 outputs",
            ["12 inputs", "16 units", "16 units", "7 corrections"],
        ),
        (
            "Convolution over days",
            "N2-b",
            "4,999",
            "5 conv. + 3 dense layers · 80 channels + 16 hidden",
            [days, "5 layers, 16\nchannels", "+ 12 inputs:\n16 units", "7 corrections"],
        ),
        (
            "The same, six coins",
            "N3",
            "5,095",
            "5 conv. + 3 dense layers · 80 channels + 16 hidden",
            [days, "5 layers, 16\nchannels", "+ 18 inputs:\n16 units", "7 corrections"],
        ),
        (
            "Recurrent network (GRU)",
            "gru-16",
            "2,968",
            "1 GRU + 2 dense layers · 32 hidden · 4 outputs",
            [days, "GRU with\n16 units", "+ 16 inputs:\n16 units", "4 swings"],
        ),
        (
            "Transformer",
            "patch-60",
            "27,720",
            "2 attention + 2 dense layers · 32 wide · 4 outputs",
            [
                "60 days in\n240 pieces",
                "2 layers, 32\nwide, 4 heads",
                "+ 16 inputs:\n32 units",
                "4 swings",
            ],
        ),
        (
            "Convolution that starts as HAR",
            "harconv-4",
            "1,292",
            "4 filters + 2 dense layers · 16 hidden",
            [
                "30 days x\n144 steps",
                "4 filters: day,\nweek, month",
                "+ 16 inputs:\n16 units",
                "4 swings",
            ],
        ),
        (
            "Residual network",
            "mlp-32",
            "28,008",
            "6 dense layers · 160 hidden · 4 outputs",
            [
                "3 time scales,\n720 values",
                "+ 16 inputs:\n32 units",
                "2 residual blocks,\n4 layers of 32",
                "4 swings",
            ],
        ),
        (
            "Image network",
            "img-s",
            "2,580",
            "3 conv. + 2 dense layers · 28 channels + 16 hidden",
            [
                "picture 30 x\n144, 2 layers",
                "3 layers: 4, 8,\n16 channels",
                "+ 16 inputs:\n16 units",
                "4 swings",
            ],
        ),
        (
            "Network with running correction",
            "level-32",
            "3,324",
            "4 dense layers · 96 hidden · 4 outputs",
            [
                "16 inputs +\n13 past errors",
                "32 units",
                "1 residual block,\n2 layers of 32",
                "4 swings,\ncorrected",
            ],
        ),
        (
            "Network that weights nine models",
            "gate-16",
            "884",
            "2 dense layers · 16 hidden · 36 outputs",
            [
                "16 inputs",
                "16 units",
                "36 weights\n(softmax)",
                "4 swings: mean\nof nine models",
            ],
        ),
        (
            "Large network, 17 coins",
            "pooled-large",
            "1,418,184",
            "2 GRU + 2 dense layers · 896 hidden · 4 outputs",
            [
                days,
                "2 GRU layers,\n384 units each",
                "+ 16 inputs:\n128 units",
                "4 swings",
            ],
        ),
    ]
    for x, text, align in [
        (1, "Design: inputs, hidden layers, outputs", "left"),
        (75.5, "$100,000 became", "left"),
        (99, "Weights", "right"),
    ]:
        a.text(x, 93, text, size=8, color=GRAY, ha=align, va="center")
    for i, (title, key_, weights, size_, parts) in enumerate(rows):
        top = 91 - 8.25 * i
        a.plot([0, 100], [top + 0.3, top + 0.3], color=GRID, lw=0.6)
        a.text(1, top - 1.2, title, size=8.5, weight="bold", va="center")
        a.text(73.8, top - 1.2, size_, size=7.1, color=BLUE, ha="right", va="center")
        y = top - 7.3
        chain(
            a,
            y,
            [(1 + 18.4 * j, 15.9, t, BLUE) for j, t in enumerate(parts)],
            4.7,
            size=7.2,
        )
        a.text(
            75.5,
            y + 3.2,
            amount(doc[key_]["rhythm"]),
            size=8.2,
            weight="bold",
            va="center",
            color=RED,
        )
        a.text(
            75.5,
            y + 0.7,
            f"{doc[key_]['rhythm days changed']} days differ",
            size=7,
            va="center",
        )
        a.text(99, y + 3.2, weights, size=8.2, weight="bold", ha="right", va="center")
        a.text(99, y + 0.7, "per network", size=7, color=GRAY, ha="right", va="center")
    return fig


def matrix(s):
    """Decision matrix: from two forecasts and the present holding to an action."""
    doc = latest("matrix9")
    fig, axs = plt.subplots(
        1, 2, figsize=(6.5, 3.2), layout="constrained", width_ratios=[1.12, 1]
    )
    a = axs[0]
    low, high, left, right = -4, 6, -1.5, 2.5
    x = np.linspace(left, right, 401)
    buy = np.where(x < 0, np.maximum(x + 0.5 * abs(x), 0), 1.5 * x)
    sell = np.where(x < 0, np.nan, 0.5 * x)
    a.fill_between(x, buy, high, color="#dcecf6", lw=0)
    a.fill_between(x, low, np.where(x < 0, np.nan, sell), color="#fff0e8", lw=0)
    a.fill_between(x, low, np.where(x < 0, 0, np.nan), color="#e4f3ef", lw=0)
    a.fill_between(x, sell, np.where(x < 0, np.nan, buy), color="#f1f3f5", lw=0)
    a.plot(doc["shares"], doc["bitcoin"], "o", color=INK, ms=1.8, mew=0, alpha=0.45)
    a.plot(*[[doc["now"][k]] for k in (1, 0)], "D", color=RED, ms=6, mec="white")
    a.text(-1.4, 5.3, "BITCOIN", color=BLUE, weight="bold", size=9)
    a.text(0.62, -3.4, "WORLD SHARES", color=RED, weight="bold", size=9)
    a.text(-1.4, -3.4, "TREASURY BILLS", color=TEAL, weight="bold", size=9)
    a.text(2.42, 2.35, "keep", color=GRAY, size=8, ha="right")
    a.set_xlim(left, right)
    a.set_ylim(low, high)
    a.set_xticks([-1, 0, 1, 2])
    a.set_xlabel("Forecast for world shares, 30 days, %")
    a.set_ylabel("Forecast for bitcoin, 30 days, %")
    a.tick_params(length=0, pad=4)
    b = axs[1]
    b.axis("off")
    b.set_xlim(0, 100)
    b.set_ylim(0, 100)
    columns = ["Bitcoin", "World\nshares", "Treasury\nbills", "No clear\nlead"]
    b.text(0, 96, "The model says", size=8, color=GRAY, va="center")
    b.text(0, 74.5, "You hold", size=8, color=GRAY, va="center")
    for k, word in enumerate(columns):
        b.text(36 + 18.3 * k, 85, word, size=7, ha="center", va="center", weight="bold")
    for i, holding in enumerate(["Bitcoin", "World shares", "Treasury bills"]):
        y = 58 - 22 * i
        b.text(0, y, holding.replace(" ", "\n"), size=8, va="center", weight="bold")
        for k in range(4):
            keep = k in (i, 3)
            word = "HOLD" if keep else "SELL" if i == 0 else "BUY" if k == 0 else "SWAP"
            face = "#f1f3f5" if keep else ["#dcecf6", "#fff0e8", "#e4f3ef"][k]
            color = GRAY if keep else [BLUE, RED, TEAL][k]
            b.add_patch(Rectangle((27.5 + 18.3 * k, y - 9.5), 17, 19, fc=face, lw=0))
            b.text(
                36 + 18.3 * k,
                y,
                word,
                size=8.5,
                weight="bold",
                color=color,
                ha="center",
                va="center",
            )
    return fig


def leading(s):
    """The leading model from the prices to the action."""
    fig, a = panel(3.5, "The leading model: rhythm + bubble network")
    box(a, 1, 40, 17, 22, "Daily prices", "Bitcoin and\nworld shares")
    box(
        a,
        25,
        62,
        27,
        25,
        "Learned rhythm",
        "one wave, 3.5 to 4.25 years\n2 inputs, statistics",
        TEAL,
    )
    box(
        a,
        25,
        14,
        27,
        25,
        "Bubble network",
        "14 inputs, 24 + 12 units\n751 weights, 98 markets",
    )
    box(a, 59, 38, 18, 26, "Average", "chances of 7\noutcomes, half\nand half", RED)
    box(a, 83, 38, 16, 26, "Decision", "BUY, SELL\nor HOLD", RED)
    for x, y, u, v in [
        (18.5, 55, 24.5, 72),
        (18.5, 47, 24.5, 28),
        (52.5, 72, 58.5, 58),
        (52.5, 28, 58.5, 45),
        (77.5, 51, 82.5, 51),
    ]:
        arrow(a, x, y, u, v)
    a.text(
        25,
        6,
        "Each part gives the chances of seven outcomes, from a deep fall to a strong rise.",
        size=8,
        color=GRAY,
    )
    return fig


def bubble(s):
    """Every unit of the bubble network."""
    fig, a = panel(5.4, "Bubble network: 14 inputs, 24 units, 12 units, 7 outputs")
    names = [
        "Return, 1 week",
        "Return, 1 month",
        "Return, 3 months",
        "Return, 6 months",
        "Return, 1 year",
        "Return, 2 years",
        "Distance from 1-year high",
        "Distance from 2-year high",
        "Distance from 2-year low",
        "Swing, 1 month / 1 year",
        "Swing, 3 months / 2 years",
        "Days since 1-year high",
        "Distance from 200-day average",
        "Return, 3 months minus 1 year",
    ]
    outputs = [
        "deep fall: below -2 swings",
        "fall: -2 to -1",
        "slight fall: -1 to -0.3",
        "as usual: -0.3 to 0.3",
        "slight rise: 0.3 to 1",
        "rise: 1 to 2",
        "strong rise: above 2",
    ]
    xs, sizes = (33, 48, 61, 73), (14, 24, 12, 7)
    ys = [np.linspace(86, 24, n) for n in sizes]
    for k in range(3):
        for y in ys[k]:
            for v in ys[k + 1]:
                a.plot([xs[k], xs[k + 1]], [y, v], color=GRID, lw=0.25, zorder=0)
    for x, y, color in zip(xs, ys, (GRAY, BLUE, BLUE, RED), strict=True):
        a.plot(
            [x] * len(y), y, "o", color=color, ms=6.2 if len(y) < 20 else 5, mec="white"
        )
    for y, word in zip(ys[0], names, strict=True):
        a.text(31, y, word, size=7.8, ha="right", va="center")
    for y, word in zip(ys[3], outputs[::-1], strict=True):
        a.text(75, y, word, size=7.8, va="center")
    for x, word in zip(
        xs,
        ("inputs", "24 units\ntanh", "12 units\ntanh", "7 chances\nsoftmax"),
        strict=True,
    ):
        a.text(
            x, 18.5, word, size=8, ha="center", va="center", color=GRAY, linespacing=1.2
        )
    for x, w, title, body, color in [
        (
            1,
            31,
            "1  Learn on 98 markets",
            "132,182 cases since 1972;\nall 751 weights, 1,500 steps",
            BLUE,
        ),
        (
            34.5,
            31,
            "2  Adapt to Bitcoin",
            "last layer only, 91 weights,\n200 steps, kept close to 1",
            TEAL,
        ),
        (
            68,
            31,
            "3  Repeat each January",
            "only outcomes known by then;\naverage of 45 networks",
            RED,
        ),
    ]:
        box(a, x, 1.5, w, 11.5, title, body, color)
    return fig


def rhythm(s):
    """Price of bitcoin and the wave learned from past prices alone."""
    doc = latest("rhythm9")
    days = [date.fromisoformat(d) for d in doc["day"]]
    wave = np.array([np.nan if v is None else v for v in doc["wave"]])
    fig, (a, b) = chart(3.6, 2, sharex=True, height_ratios=[1.5, 1])
    a.plot(days, doc["price"], color=INK, lw=1.2)
    a.set_yscale("log")
    a.set_yticks(
        [10, 100, 1e3, 1e4, 1e5], ["$10", "$100", "$1,000", "$10,000", "$100,000"]
    )
    a.set_yticks([], minor=True)
    a.set_title("Price of bitcoin", size=9, loc="left", color=INK)
    b.fill_between(days, 0, np.maximum(wave, 0), color=BLUE, alpha=0.75, lw=0)
    b.fill_between(days, 0, np.minimum(wave, 0), color=RED, alpha=0.75, lw=0)
    b.axhline(0, color=GRAY, lw=0.8)
    b.set_title(
        "Wave: surprise expected in the next 30 days, in swings",
        size=9,
        loc="left",
        color=INK,
    )
    b.set_xlim(days[0], days[-1])
    for x in (a, b):
        x.fill_between(
            days,
            0,
            1,
            where=wave < 0,
            color="#fff0e8",
            lw=0,
            zorder=-3,
            transform=x.get_xaxis_transform(),
        )
    b.text(
        date(2013, 6, 1), 0.02, "learning", size=8, color=GRAY, ha="center", va="bottom"
    )
    return fig


def classic(s):
    """The other leading models, each from its inputs to the forecast."""
    fig, a = panel(4.4, "Three further models")
    rows = [
        (
            "Boosted trees on all data and the halving",
            "$3.8 million",
            [
                (
                    "42 inputs: money, rates,\nstress, growth, network,\nprice, halving",
                    BLUE,
                ),
                ("150 small trees,\n7 leaves each;\neach corrects the last", BLUE),
                ("Average of\n9 training runs", BLUE),
                ("Expected\nsurprise", RED),
            ],
        ),
        (
            "Market stress and credit",
            "$2.6 million",
            [
                (
                    "6 inputs: stress index,\nits change, credit, two\nof volatility, cyclicals",
                    BLUE,
                ),
                ("Ridge regression,\n6 weights,\nnew every 21 days", TEAL),
                ("Average of\n9 training runs", TEAL),
                ("Expected\nsurprise", RED),
            ],
        ),
        (
            "Average of nine models, chosen on 2016 to 2019",
            "$1.9 million",
            [
                (
                    "20 inputs from prices,\ninterest, gold, volatility\nand the halving",
                    BLUE,
                ),
                (
                    "6 regressions and rules,\n300 deep trees, 150 small\ntrees, network 16 + 8",
                    TEAL,
                ),
                ("Plain average\nof the forecasts", TEAL),
                ("Expected\nreturn", RED),
            ],
        ),
    ]
    for i, (title, money, parts) in enumerate(rows):
        top = 88 - 29.5 * i
        a.plot([0, 100], [top + 1, top + 1], color=GRID, lw=0.6)
        a.text(1, top - 3, title, size=9, weight="bold", va="center")
        a.text(
            99,
            top - 3,
            money,
            size=9,
            weight="bold",
            va="center",
            ha="right",
            color=RED,
        )
        chain(
            a,
            top - 24.5,
            [
                (x, w, t, c)
                for (x, w), (t, c) in zip(
                    [(1, 27), (32, 26), (62, 17), (83, 16)], parts, strict=True
                )
            ],
            17,
            8,
        )
    return fig


def worth(s):
    """Doublings of money against bitcoin held, next to 10,000 chimpanzees each."""
    doc = latest("chimps9") | {"Either alarm": newest("timeline10")["chimpanzees"]}
    words = {
        "Either alarm": "Joint model",
        "Boosted trees, all data and halving": "Trees, all data and halving",
        "Rhythm + bubble network": "Leading model",
        "Learned four-year rhythm": "Learned rhythm",
        "Market stress and credit": "Market stress and credit",
        "Network trained once": "Network, trained once",
        "Average of nine models": "Average of nine models",
        "Inputs that kept their sign": "Inputs that kept their sign",
        "Network trained further": "Network, trained further",
        "Information pool": "Information pool",
        "All kinds of data, no halving": "All data, no halving",
        "Bubble network alone": "Bubble network alone",
        "Halving clock (crude rule)": "Halving clock, no model",
        "Price above its 200-day average (crude rule)": "200-day average, no model",
    }
    fig, a = plt.subplots(figsize=(6.5, 3.9), layout="constrained")
    spots = []
    for i, name in enumerate(words):
        row = doc[name]
        y = -i - 0.6 * ("crude" in name)
        spots.append(y)
        a.plot(
            [row["low"], row["high"]], [y, y], color=GRID, lw=7, solid_capstyle="butt"
        )
        a.plot([row["median"]] * 2, [y - 0.3, y + 0.3], color=GRAY, lw=1.4)
        color = PURPLE if "crude" in name else RED if name == "Either alarm" else BLUE
        a.plot(row["strategy"], y, "o", color=color, ms=6)
        a.text(3.55, y, f"{100 * row['beats']:.2f}%", size=8, va="center", ha="right")
    a.axvline(0, color=INK, lw=1, ls="--", zorder=0)
    a.text(-0.06, 0.95, "Bitcoin held", size=8, ha="right", va="center")
    a.text(3.55, 0.95, "beats", size=8, ha="right", va="center", color=GRAY)
    a.set_yticks(spots, words.values())
    a.set_ylim(spots[-1] - 0.6, 1.5)
    a.set_xlim(-3.7, 3.6)
    a.set_xticks(
        [-3, -2, -1, 0, 1, 2], ["1/8", "1/4", "1/2", "equal", "2 times", "4 times"]
    )
    a.set_xlabel("Money at the end, compared with holding bitcoin")
    a.tick_params(length=0, pad=4)
    a.grid(axis="x", color=GRID, lw=0.6)
    return fig


def joint(s):
    """The joint model and what it and its two parts held on every day."""
    doc = newest("timeline10")
    fig = plt.figure(figsize=(6.5, 5.3))
    a = fig.add_axes([0, 0.66, 1, 0.34], xlim=(0, 100), ylim=(0, 100))
    a.axis("off")
    a.text(
        1, 96, "THE JOINT MODEL: EITHER WARNING", color=GRAY, va="top", weight="bold"
    )
    a.texts[-1].set_size(8)
    box(
        a,
        1,
        50,
        33,
        30,
        "Leading model",
        "rhythm + bubble network\nsees slow turns",
        TEAL,
    )
    box(
        a,
        1,
        8,
        33,
        30,
        "Market stress",
        "banks, bonds, volatility\nsees sudden trouble",
    )
    box(a, 42, 25, 24, 38, "Both say", "bitcoin?", RED)
    box(a, 74, 52, 25, 28, "Yes: hold bitcoin", "", BLUE)
    box(
        a,
        74,
        8,
        25,
        30,
        "No: leave it",
        "shares or bills, as the\nwarning part says",
        RED,
    )
    for x, y, u, v in [
        (34.5, 64, 41.5, 50),
        (34.5, 24, 41.5, 38),
        (66.5, 50, 73.5, 64),
        (66.5, 38, 73.5, 24),
    ]:
        arrow(a, x, y, u, v)
    days = [date.fromisoformat(d) for d in doc["dates"]]
    first, last = days[0], days[-1]
    top = fig.add_axes([0.17, 0.37, 0.81, 0.25])
    top.plot(days, doc["price"], color=INK, lw=1.2)
    top.set_yscale("log")
    top.set_yticks([1e4, 3e4, 1e5], ["$10,000", "$30,000", "$100,000"])
    top.set_yticks([], minor=True)
    top.set_ylabel("Bitcoin", rotation=0, ha="left", va="center")
    top.yaxis.set_label_coords(-0.2, 1.06)
    top.grid(axis="y", color=GRID, lw=0.6)
    low = fig.add_axes([0.17, 0.06, 0.81, 0.27], sharex=top)
    looks = {"B": BLUE, "M": "#f0b48f", "T": GRAY}
    names = {
        "Rhythm + bubble network": "Leading model",
        "Market stress and credit": "Market stress",
        "Either alarm": "Joint model",
    }
    for i, name in enumerate(names):
        for start, end, asset in doc["held"][name]:
            x, y = date.fromisoformat(start), date.fromisoformat(end)
            low.broken_barh(
                [(mpl.dates.date2num(x), (y - x).days)],
                (-i - 0.32, 0.64),
                color=looks[asset],
                lw=0,
            )
    low.set_yticks([0, -1, -2], names.values())
    low.get_yticklabels()[2].set_weight("bold")
    low.set_ylim(-2.5, 0.95)
    for x, asset, word in [
        (date(2020, 1, 10), "B", "bitcoin"),
        (date(2021, 3, 1), "M", "world shares"),
        (date(2022, 9, 1), "T", "Treasury bills"),
    ]:
        low.plot(x, 0.68, "s", color=looks[asset], ms=6, clip_on=False)
        low.text(x + timedelta(days=40), 0.68, word, size=8, va="center")
    for day, name in [(date(2020, 3, 12), "crash"), (date(2022, 6, 13), "crash")]:
        top.axvline(day, color=RED, lw=0.8, ls=":")
        # Stop just above the first holdings row, below the legend.
        low.axvline(day, ymax=0.84, color=RED, lw=0.8, ls=":")
        top.text(day + timedelta(days=20), 1.05e5, name, size=8, color=RED, va="center")
    top.set_xlim(first, last)
    top.set_ylim(4.3e3, 1.5e5)
    top.set_xticks([date(y, 1, 1) for y in range(2020, 2027)], range(2020, 2027))
    top.tick_params(length=0, labelbottom=False)
    low.tick_params(length=0)
    return fig


def skill(s):
    """How good a forecast must be, and how long a proof takes."""
    doc = newest("skill10")
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(6.5, 3.3), layout="constrained", width_ratios=[1.35, 1]
    )
    keys = [k for k in doc["skill"] if 0 <= float(k) <= 0.7]
    x = [float(k) for k in keys]
    rows = [doc["skill"][k] for k in keys]
    a.fill_between(
        x, [r["low"] for r in rows], [r["high"] for r in rows], color=PALE, lw=0
    )
    a.plot(x, [r["median"] for r in rows], color=BLUE, lw=2)
    a.axhline(0, color=INK, lw=1, ls="--")
    a.text(0.69, -0.24, "holding bitcoin", size=8, ha="right", va="center")
    a.text(
        0.5,
        -0.22,
        f"Evaluation ends {doc['window'][1]}",
        transform=a.transAxes,
        size=7.4,
        color=GRAY,
        ha="center",
        va="top",
    )
    words = {
        "Boosted trees, all data and halving": ("Boosted trees", 0.44, 4.45),
        "Rhythm + bubble network": ("Leading model", 0.25, 3.65),
        "Market stress and credit": ("Market stress", 0.13, 2.75),
        "Bubble network alone": ("Bubble network", 0.36, -0.82),
    }
    for name, (word, tx, ty) in words.items():
        r = doc["real"][name]
        u, v = r["correlation"], r["doublings"]
        a.plot(u, v, "o", color=RED, ms=5, zorder=5)
        a.annotate(
            word,
            (u, v),
            (tx, ty),
            size=8,
            color=RED,
            ha="center",
            va="center",
            bbox={"facecolor": "white", "lw": 0, "pad": 1.0, "alpha": 0.9},
            arrowprops={"arrowstyle": "-", "lw": 0.7, "color": RED},
            zorder=6,
        )
    a.set_yticks(
        [-1, 0, 1, 2, 3, 4], ["1/2", "equal", "2 times", "4 times", "8 times", "16"]
    )
    a.set_xticks([0, 0.2, 0.4, 0.6])
    a.set_xlim(0, 0.7)
    a.set_ylim(-1.3, 4.9)
    a.set_xlabel("Correlation of forecast and outcome")
    a.set_title("Money compared with holding", size=9, loc="left", weight="bold")
    keys = [k for k in keys if float(k) >= 0.1]
    x = [float(k) for k in keys]
    years = [doc["skill"][k]["months"] / 12 for k in keys]
    b.plot(x, years, color=TEAL, lw=2)
    for u, v in zip(x, years, strict=True):
        if u in (0.1, 0.2, 0.3, 0.5):
            b.plot(u, v, "o", color=TEAL, ms=5)
            b.text(
                u + 0.025,
                v * 1.12,
                f"{v:.0f} years",
                size=8,
                color=TEAL,
                va="center",
            )
    b.set_yscale("log")
    b.set_yticks([1, 3, 10, 30], ["1 year", "3", "10", "30 years"])
    b.set_yticks([], minor=True)
    b.set_xticks([0.1, 0.3, 0.5, 0.7])
    b.set_xlim(0.05, 0.74)
    b.set_ylim(0.7, 80)
    b.set_xlabel("Correlation of forecast and outcome")
    b.set_title("Time until a proof, one market", size=9, loc="left", weight="bold")
    for c in (a, b):
        c.tick_params(length=0, pad=4)
        c.grid(axis="y", color=GRID, lw=0.6)
    return fig


def letters(a, text, x=0, y=1.03, size=9):
    a.text(x, y, text, transform=a.transAxes, weight="bold", size=size, va="bottom")


def plain(a, left=True):
    a.tick_params(length=0, pad=4)
    a.grid(axis="y", color=GRID, lw=0.6)
    if not left:
        a.set_yticks([])


def storm(s):
    """Can great falls be seen coming? Detection and protection."""
    doc = fresh("eval11")
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(6.5, 3.2), layout="constrained", width_ratios=[1, 1.12]
    )
    rows = [
        ("Storm network", doc["detection"]["Storm network"], "483 coins", RED),
        ("Swing only", doc["detection"]["Swing only"], "483 coins", BLUE),
        ("Market alarm", doc["detection"]["Market alarm"], "483 coins", BLUE),
        (
            "Storm network",
            doc["markets"]["detection"]["Storm network"],
            "98 markets",
            RED,
        ),
        ("Swing only", doc["markets"]["detection"]["Swing only"], "98 markets", BLUE),
    ]
    spots = [0, -1, -2, -3.7, -4.7]
    for y, (_, r, _, color) in zip(spots, rows, strict=True):
        a.plot([r["low"], r["high"]], [y, y], color=color, lw=2.2, alpha=0.45)
        a.plot(r["auc"], y, "o", color=color, ms=7)
        a.text(0.715, y, f"{r['auc']:.2f}", size=8.5, va="center", ha="right")
    a.axvline(0.5, color=INK, lw=1, ls="--", zorder=0)
    a.text(0.505, 0.62, "chance", size=8, va="center")
    a.text(0.385, 0.62, "483 coins", size=8, color=GRAY, weight="bold", va="center")
    a.text(0.51, -3.1, "98 markets", size=8, color=GRAY, weight="bold", va="center")
    a.set_yticks(spots, [r[0] for r in rows])
    a.set_ylim(-5.3, 1.1)
    a.set_xlim(0.38, 0.72)
    a.set_xticks([0.4, 0.5, 0.6])
    a.set_xlabel("Area under the ROC curve")
    a.set_title("Recognizing great falls", size=9, loc="left", weight="bold")
    a.tick_params(length=0, pad=4)
    names = {
        "Storm network": "Storm network",
        "Swing only": "Swing only",
        "Volatility": "Volatility",
        "Stop-loss": "Stop-loss",
        "200-day average": "200-day average",
    }
    for i, name in enumerate(names):
        r = doc["markets"]["protection"][name]
        own, same, held = (100 * r[k] for k in ("fall", "fall_constant", "fall_held"))
        color = RED if name == "Storm network" else BLUE
        b.plot([own, same], [-i, -i], color=GRID, lw=5, solid_capstyle="butt", zorder=1)
        b.plot(same, -i, "|", color=INK, ms=13, mew=1.8, zorder=2)
        b.plot(own, -i, "o", color=color, ms=7, zorder=3)
    b.axvline(held, color=GRAY, lw=1, ls="--", zorder=0)
    b.text(held + 0.5, 0.62, "always held", size=8, color=GRAY, va="center")
    b.set_yticks([-i for i in range(len(names))], names.values())
    b.set_ylim(-4.6, 1.0)
    b.set_xlim(-51, -28)
    b.set_xticks([-50, -45, -40, -35, -30], ["−50%", "−45%", "−40%", "−35%", "−30%"])
    b.set_xlabel("Largest fall (98 markets,\nfrom mean log drawdown)")
    b.set_title("Limiting the loss", size=9, loc="left", weight="bold")
    b.tick_params(length=0, pad=4)
    b.grid(axis="x", color=GRID, lw=0.6)
    return fig


def survivors(s):
    """What became of 483 coins, and of two strategies once failed coins count."""
    book, fair = fresh("textbook11"), fresh("fair11")
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(6.5, 3.1), layout="constrained", width_ratios=[1.25, 1]
    )
    edges = np.array(book["coins"]["edges"])
    count, dead = (np.array(book["coins"][k]) for k in ("count", "delisted"))
    a.bar(edges[:-1], count, 0.25, align="edge", color=BLUE, ec="white", lw=0.6)
    a.bar(edges[:-1], dead, 0.25, align="edge", color=RED, ec="white", lw=0.6)
    a.axvline(0, color=INK, lw=1, ls="--")
    a.text(0.06, 63, "bought\nfor $1", size=8, va="center")
    a.text(-3.95, 50, "delisted", size=8.5, color=RED, weight="bold")
    a.text(-3.95, 58, "still traded", size=8.5, color=BLUE, weight="bold")
    a.set_xticks(
        [-4, -3, -2, -1, 0, 1, 2],
        ["0.01¢", "0.1¢", "1¢", "10¢", "$1", "$10", "$100"],
    )
    a.set_xlim(-4.35, 2.35)
    a.set_ylabel("Coins")
    a.set_title("What became of $1", size=9, loc="left", weight="bold")
    plain(a)
    rows = [
        ("Joint model,\nbitcoin only", fair["joint model on Bitcoin"], GRAY),
        ("Basket,\n5 large coins", fair["Basket, five survivors"]["later"][0], BLUE),
        ("Basket,\nall coins", fair["Basket, all coins"]["later"][0], RED),
        (
            "Best coin,\n5 large coins",
            fair["Best coin, five survivors"]["later"][0],
            BLUE,
        ),
        ("Best coin,\nall coins", fair["Best coin, all coins"]["later"][0], RED),
    ]
    start = 5  # log10 of the $100,000 starting portfolio
    for i, (_, value, color) in enumerate(rows):
        b.barh(-i, np.log10(value) - 1, 0.62, left=1, color=color)
        word = f"${value:,.0f}" if value < 1e5 else amount(value)
        inside = value > 1e6
        b.text(
            start - 0.2 if inside else np.log10(value) + 0.12,
            -i,
            word,
            size=8,
            va="center",
            ha="right" if inside else "left",
            color="white" if inside else INK,
            weight="bold",
        )
    b.axvline(start, color=INK, lw=1, ls="--")
    b.text(start + 0.12, 0.62, "start", size=8, va="center")
    b.set_yticks([-i for i in range(5)], [r[0] for r in rows], size=8)
    b.set_xlim(1, 7.6)
    b.set_ylim(-4.5, 0.95)
    b.set_xticks([2, 4, 6], ["$100", "$10,000", "$1 million"])
    b.set_title("Two strategies with other coins", size=9, loc="left", weight="bold")
    b.tick_params(length=0, pad=4)
    return fig


def stormnet(s):
    """From the price to the share held: design of the storm network."""
    fig, a = panel(3.6, "The storm network: from the price to a position")
    chain(
        a,
        50,
        [
            (1, 19.5, "Shape of the price\n14 inputs, as in the\nbubble network", BLUE),
            (23.5, 19.5, "24 + 12 units, tanh\n673 weights\n15 networks", BLUE),
            (46.0, 20.0, "Chance of a great\nfall in 30 days\n0% to 100%", RED),
            (
                69.0,
                30.0,
                "Share held = usual / chance\n(max 100%), 0.20 step,\nnext close",
                RED,
            ),
        ],
        27,
        8,
    )
    a.text(1, 38, "Learns from", size=8.5, weight="bold", va="center")
    a.text(
        1,
        26,
        "Every 5th day of 98 markets\nand eligible Binance coins;\nrefitted each January",
        size=8,
        va="center",
    )
    b = fig.add_axes([0.38, 0.14, 0.27, 0.27])
    x = np.linspace(0.02, 0.4, 200)
    b.plot(100 * x, 100 * np.minimum(1, 0.1 / x), color=RED, lw=2)
    b.set_xticks([10, 20, 40], ["10%", "20%", "40%"])
    b.set_yticks([25, 50, 100], ["25%", "50%", "100%"])
    b.set_xlabel("chance of a great fall", size=8)
    b.set_ylabel("share held", size=8)
    b.tick_params(length=0, labelsize=8)
    b.grid(color=GRID, lw=0.6)
    a.text(71, 38, "In words", size=8.5, weight="bold", va="center")
    a.text(
        71,
        24,
        "If a fall is twice as likely\nas usual (20% instead of\n10%), half is held. The\nrest is in Treasury bills.",
        size=8,
        va="center",
    )
    return fig


def atlas(s):
    """All approaches of this paper on one map."""
    fig = plt.figure(figsize=(6.5, 6.6))
    a = fig.add_axes([0, 0, 1, 1], xlim=(0, 100), ylim=(5, 100))
    a.axis("off")
    a.text(
        1,
        98.5,
        "MAP OF ALL APPROACHES (JUDGMENT)",
        color=GRAY,
        va="top",
        weight="bold",
        size=8,
    )
    good, half, bad = TEAL, "#b98200", RED
    for x, color, word in [
        (42.5, good, "helped in our tests"),
        (65.5, half, "partly or unclear"),
        (86.0, bad, "failed"),
    ]:
        a.plot(x, 97.6, "s", color=color, ms=7)
        a.text(x + 1.8, 97.6, word, size=8, va="center")
    sec = paper_sections()
    groups = [
        (
            "Where will the price go?",
            [
                (
                    "Simulate the whole system",
                    "miners, funds, traders",
                    bad,
                    sec["sec-failed"],
                ),
                (
                    "Price target",
                    "19 models against “no change”",
                    bad,
                    sec["sec-price-direction"],
                ),
                (
                    "Learned rhythm",
                    "one wave of about four years",
                    half,
                    sec["sec-rhythm"],
                ),
                (
                    "Bubble network",
                    "how rises end, 98 markets",
                    half,
                    sec["sec-bubble"],
                ),
                (
                    "Boosted trees",
                    "42 inputs, many small trees",
                    half,
                    sec["sec-classic"],
                ),
                ("Large networks", "up to 1.4 million weights", bad, sec["sec-more"]),
            ],
        ),
        (
            "How dangerous is it?",
            [
                (
                    "HAR and logistic regression",
                    "size of tomorrow’s swing",
                    good,
                    sec["sec-risk"],
                ),
                ("Market stress", "banks, bonds, volatility", good, sec["sec-classic"]),
                (
                    "Storm network",
                    "great falls from the price alone",
                    bad,
                    sec["sec-storm"],
                ),
                (
                    "Leverage alarm",
                    "borrowed positions, options",
                    bad,
                    sec["sec-storm"],
                ),
            ],
        ),
        (
            "What should I do?",
            [
                (
                    "Decision matrix",
                    "two forecasts, one action",
                    good,
                    sec["sec-decision"],
                ),
                ("Joint model", "out if either part warns", good, sec["sec-joint"]),
                ("Halving clock", "a calendar, no model", half, sec["sec-crude"]),
                (
                    "200-day average, stop-loss",
                    "react after the fall began",
                    bad,
                    sec["sec-storm"],
                ),
                (
                    "Volatility targeting",
                    "hold less when it swings",
                    half,
                    sec["sec-storm"],
                ),
                ("Kelly’s formula", "size of the position", bad, sec["sec-classic"]),
                (
                    "Other coins",
                    "as voters or investments",
                    bad,
                    sec["sec-coins-decision"],
                ),
            ],
        ),
        (
            "Is it more than luck?",
            [
                ("Chimpanzees", "10,000 random strategies", good, sec["sec-worth"]),
                (
                    "Same calls, other days",
                    "destroys only the timing",
                    good,
                    sec["sec-worth"],
                ),
                (
                    "Other markets, failed coins",
                    "out-of-sample & delisted",
                    good,
                    sec["sec-general"],
                ),
                (
                    "Live record",
                    "new prices, play money",
                    half,
                    sec["sec-use-strategy"],
                ),
            ],
        ),
    ]
    y = 93.5
    for title, rows in groups:
        lines = (len(rows) + 1) // 2
        height = 5.2 + 5.7 * lines
        a.add_patch(Rectangle((0.5, y - height), 99, height - 1.2, fc="#f5f9fb", lw=0))
        a.text(2, y - 3.4, title, size=10, weight="bold", va="center")
        for i, (name, body, color, where) in enumerate(rows):
            x, v = 2 + 49 * (i % 2), y - 8.6 - 5.7 * (i // 2)
            a.add_patch(Rectangle((x, v - 2.1), 0.9, 4.4, fc=color, lw=0))
            a.text(x + 2.2, v + 1.15, name, size=8.5, weight="bold", va="center")
            a.text(x + 2.2, v - 1.15, body, size=8, va="center", color=GRAY)
            a.text(x + 45.5, v, where, size=8, va="center", ha="right", color=GRAY)
        y -= height + 0.6
    a.text(99, 7.2, "right: section or appendix", size=7.5, color=GRAY, ha="right")
    return fig


def blockchain(s):
    """Bitcoin in one picture: chain, coins, difficulty."""
    fig = plt.figure(figsize=(6.5, 4.4))
    a = fig.add_axes([0, 0.55, 1, 0.45], xlim=(0, 100), ylim=(0, 100))
    a.axis("off")
    a.text(1, 95, "1  A chain of blocks", size=9, weight="bold", va="top")
    for i, x in enumerate([2, 21, 40]):
        a.add_patch(Rectangle((x, 28), 14, 40, fc=PALE, ec=BLUE, lw=1.2))
        a.text(x + 7, 58, f"Block {i + 1}", size=8.5, weight="bold", ha="center")
        a.text(
            x + 7,
            42,
            "transactions\nseal of the\nblock before",
            size=7.5,
            ha="center",
            va="center",
        )
        if i < 2:
            arrow(a, x + 18.6, 48, x + 14.6, 48)
    a.text(
        29,
        14,
        "Changing an old block would break every later seal.",
        size=8,
        ha="center",
        color=GRAY,
    )
    box(a, 62, 50, 17, 30, "Miners", "guess numbers", RED)
    box(a, 82, 50, 17, 30, "Winner", "adds the block", RED)
    arrow(a, 79.3, 65, 81.7, 65)
    a.text(
        62,
        27,
        "Reward: new coins and fees.\nCost: electricity and machines.",
        size=8,
        va="center",
    )
    b = fig.add_axes([0.09, 0.08, 0.37, 0.34])
    years = np.array(
        [2009.0, 2012.91, 2016.52, 2020.36, 2024.30, 2028.3, 2032.3, 2036.3, 2040.3]
    )
    perday = 7200 / 2.0 ** np.arange(8)
    mined = np.r_[0, np.cumsum(np.diff(years) * 365.25 * perday)]
    b.plot(years, mined / 1e6, color=BLUE, lw=2)
    b.axhline(21, color=GRAY, lw=1, ls="--")
    b.text(2026, 22.2, "limit: 21 million", size=8, color=GRAY, va="center")
    for y in years[1:5]:
        b.axvline(y, color=RED, lw=0.8, ls=":")
    b.text(2025.2, 3.2, "dotted:\nhalvings", size=8, color=RED, va="center")
    b.set_ylim(0, 23.5)
    b.set_xlim(2009, 2040)
    b.set_xticks([2012, 2020, 2028, 2036])
    letters(b, "2  Coins in existence (million)", -0.12)
    plain(b)
    c = fig.add_axes([0.5, 0, 0.5, 0.5], xlim=(0, 100), ylim=(0, 100))
    c.axis("off")
    c.text(4, 93, "3  Difficulty keeps the pace", size=9, weight="bold", va="top")
    for x, y, title, body in [
        (4, 52, "More miners", "blocks too fast"),
        (55, 52, "Difficulty rises", "every 2,016 blocks"),
        (55, 12, "Mining pays less", "some switch off"),
        (4, 12, "Fewer miners", "blocks too slow"),
    ]:
        box(c, x, y, 41, 24, title, body, BLUE)
    for x, y, u, v in [
        (45.5, 64, 54, 64),
        (75, 51, 75, 37),
        (54, 24, 45.5, 24),
        (24, 37, 24, 51),
    ]:
        arrow(c, x, y, u, v)
    return fig


def growth(s):
    """Returns, compounding and the logarithmic scale."""
    book = fresh("textbook11")
    fig, axs = plt.subplots(1, 3, figsize=(6.5, 2.6), layout="constrained")
    a, b, c = axs
    a.plot([0, 1, 2], [100, 150, 75], "o-", color=RED, lw=2)
    for x, y, dy, va, t in [
        (0, 100, -10, "top", "$100"),
        (1, 150, 10, "bottom", "$150"),
        (2, 75, -10, "top", "$75"),
    ]:
        a.text(x, y + dy, t, size=8.5, ha="center", va=va, weight="bold")
    a.text(0.42, 104, "+50%", size=8, color=GRAY)
    a.text(1.55, 118, "−50%", size=8, color=GRAY)
    a.set_xlim(-0.35, 2.35)
    a.set_ylim(40, 178)
    a.set_xticks([])
    letters(a, "Up and down is not zero")
    plain(a, False)
    x = np.linspace(0, 90, 200)
    b.plot(x, 100 * (100 / (100 - x) - 1), color=BLUE, lw=2)
    for loss in (20, 50, 77):
        gain = 100 * (100 / (100 - loss) - 1)
        b.plot(loss, gain, "o", color=RED, ms=5)
        b.text(
            loss - 3,
            gain + 18,
            f"−{loss}%: +{gain:.0f}%",
            size=8,
            ha="right",
            color=RED,
        )
    b.set_ylim(0, 420)
    b.set_xticks([0, 50, 90], ["0%", "−50%", "−90%"])
    b.set_yticks([0, 200, 400], ["0%", "200%", "400%"])
    b.set_xlabel("Loss", size=8.5)
    letters(b, "Gain needed to recover")
    plain(b)
    days = [date.fromisoformat(d) for d in latest("rhythm9")["day"]]
    price = latest("rhythm9")["price"]
    c.plot(days, price, color=INK, lw=1.1)
    c.set_yscale("log")
    c.set_yticks(
        [10, 100, 1000, 1e4, 1e5], ["$10", "$100", "$1,000", "$10,000", "$100,000"]
    )
    c.set_yticks([], minor=True)
    c.set_xticks([date(y, 1, 1) for y in (2012, 2018, 2024)], [2012, 2018, 2024])
    letters(c, "Bitcoin, logarithmic")
    plain(c)
    assert book["price"]["price"]
    return fig


def danger(s):
    """Swing, largest fall and the worst months."""
    book = fresh("textbook11")
    fig = plt.figure(figsize=(6.5, 4.5), layout="constrained")
    top, low = fig.subfigures(2, 1, height_ratios=[1.15, 1])
    a = top.subplots()
    days = [date.fromisoformat(d) for d in book["price"]["day"]]
    price, high = (np.array(book["price"][k], float) for k in ("price", "high"))
    a.fill_between(days, price, high, color="#fbe0d3", lw=0)
    a.plot(days, high, color=GRAY, lw=1, ls="--")
    a.plot(days, price, color=INK, lw=1.2)
    a.set_yscale("log")
    a.set_yticks([1e4, 3e4, 1e5], ["$10,000", "$30,000", "$100,000"])
    a.set_yticks([], minor=True)
    i = int(np.argmin(price / high))
    a.annotate(
        "",
        (days[i], price[i]),
        (days[i], high[i]),
        arrowprops={"arrowstyle": "<->", "color": RED, "lw": 1.3},
    )
    a.text(
        days[i] + timedelta(days=25),
        4.1e4,
        "largest\nfall: 77%",
        size=8.5,
        color=RED,
        weight="bold",
        va="center",
    )
    a.text(date(2020, 3, 1), 7.2e4, "dashed: highest price so far", size=8, color=GRAY)
    a.set_xlim(days[0], days[-1])
    letters(a, "Drawdown: how far below the last high? (Bitcoin)")
    plain(a)
    b, c = low.subplots(1, 2, width_ratios=[1.3, 1])
    m = book["months"]
    e = np.array(m["edges"])
    colors = [RED if x < m["worst5_limit"] - 2 else BLUE for x in e[:-1]]
    b.bar(e[:-1], m["count"], 5, align="edge", color=colors, ec="white", lw=0.5)
    b.text(
        -58,
        290,
        f"worst 5%:\n{abs(m['worst5_mean']):.0f}% loss\non average",
        size=8,
        color=RED,
        weight="bold",
        va="center",
    )
    b.set_xticks([-50, 0, 50, 100], ["−50%", "0%", "+50%", "+100%"])
    b.set_yticks([])
    b.set_xlim(-60, 122)
    letters(b, "21-day returns of Bitcoin since 2012")
    plain(b, False)
    x = np.linspace(0, 0.62, 200)
    g = 0.6 * np.log(1 + x) + 0.4 * np.log(1 - x)
    c.plot(100 * x, 100 * g, color=TEAL, lw=2)
    c.axhline(0, color=INK, lw=0.8, ls="--")
    c.plot(20, 100 * (0.6 * np.log(1.2) + 0.4 * np.log(0.8)), "o", color=RED, ms=6)
    c.text(20, 2.75, "Kelly: 20%", size=8, color=RED, weight="bold", ha="center")
    c.text(28, -4.6, "above 40%:\nneg. log growth", size=7.5, ha="center", va="center")
    c.set_xticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"])
    c.set_yticks([0], ["0"])
    c.set_ylim(-9, 4.6)
    c.set_xlabel("Share of the money per bet", size=8.5)
    letters(c, "Log growth, even-money bet (60%)")
    c.tick_params(length=0, pad=4)
    return fig


def rules(s):
    """Four classical rules on the same prices."""
    book = fresh("textbook11")
    days = [date.fromisoformat(d) for d in book["price"]["day"]]
    fig, axs = plt.subplots(
        4,
        1,
        figsize=(6.5, 4.6),
        layout="constrained",
        sharex=True,
        height_ratios=[2.2, 1, 1, 1],
    )
    a = axs[0]
    a.plot(days, book["price"]["price"], color=INK, lw=1.2)
    a.plot(days, book["rules"]["average"], color=PURPLE, lw=1.4)
    a.set_yscale("log")
    a.set_yticks([1e4, 3e4, 1e5], ["$10,000", "$30,000", "$100,000"])
    a.set_yticks([], minor=True)
    a.text(
        date(2020, 2, 1),
        7e4,
        "average of the last 200 days",
        size=8,
        color=PURPLE,
        weight="bold",
    )
    letters(a, "Price of bitcoin")
    plain(a)
    words = {
        "200-day average": "In while the price is above its average",
        "Stop-loss": "Out after a loss, in at a one-month high",
        "Volatility targeting": "Less when the market swings more",
    }
    for b, (name, word) in zip(axs[1:], words.items(), strict=True):
        r = book["rules"][name]
        b.fill_between(
            days,
            0,
            100 * np.array(r["share"]),
            color=BLUE,
            alpha=0.75,
            lw=0,
            step="post",
        )
        b.set_ylim(0, 108)
        b.set_yticks([0, 100], ["0%", "100%"])
        b.tick_params(length=0, pad=4)
        b.set_title(f"{name}: ", size=8.5, loc="left", weight="bold", pad=3)
        b.text(0.27, 1.05, word, transform=b.transAxes, size=8, va="bottom")
        b.text(
            1.0,
            1.05,
            f"${r['money'] / 1e6:.2f} million, largest fall {-100 * r['fall']:.0f}%",
            transform=b.transAxes,
            size=8,
            va="bottom",
            ha="right",
            color=RED,
        )
    a.set_xlim(days[0], days[-1])
    return fig


def learning(s):
    """Regression, logistic regression, tree and boosting."""
    rng = np.random.default_rng(4)
    fig, axs = plt.subplots(2, 2, figsize=(6.5, 4.7), layout="constrained")
    (a, b), (c, d) = axs
    x = rng.uniform(-2, 2, 26)
    y = 0.8 * x + rng.normal(0, 0.8, 26)
    k = (x @ y) / (x @ x)
    a.plot(x, y, "o", color=BLUE, ms=4.5)
    u = np.array([-2.2, 2.2])
    a.plot(u, k * u, color=RED, lw=2)
    a.plot(u, 0.55 * k * u, color=TEAL, lw=2, ls="--")
    a.text(-2.2, 1.9, "regression", size=8, color=RED, weight="bold")
    a.text(-2.2, 1.45, "ridge: more careful", size=8, color=TEAL, weight="bold")
    letters(a, "Regression: a line through the cases")
    a.set_xlabel("input, such as stress", size=8.5)
    z = rng.normal(0, 1.4, 60)
    hit = rng.random(60) < 1 / (1 + np.exp(-2 * z))
    b.plot(z, hit + 0.0, "o", color=BLUE, ms=4, alpha=0.6)
    v = np.linspace(-4, 4, 200)
    b.plot(v, 1 / (1 + np.exp(-2 * v)), color=RED, lw=2)
    b.set_yticks([0, 0.5, 1], ["no fall: 0%", "50%", "fall: 100%"])
    b.set_xlim(-4, 4)
    letters(b, "Logistic regression: a chance")
    b.set_xlabel("weighted sum of the inputs", size=8.5)
    c.set_xlim(0, 100)
    c.set_ylim(0, 100)
    c.axis("off")
    c.text(
        0,
        103,
        "Decision tree: questions, then a forecast",
        size=9,
        weight="bold",
        va="bottom",
    )
    for x0, y0, w, text, color in [
        (23, 72, 56, "Stress above average?", BLUE),
        (2, 38, 42, "Price above its\n200-day average?", BLUE),
        (62, 38, 30, "−4%", RED),
        (0, 4, 22, "+3%", TEAL),
        (27, 4, 22, "−1%", RED),
    ]:
        c.add_patch(
            Rectangle(
                (x0, y0), w, 19, fc=PALE if color == BLUE else "white", ec=color, lw=1.2
            )
        )
        c.text(
            x0 + w / 2,
            y0 + 9.5,
            text,
            size=8,
            ha="center",
            va="center",
            color=INK if color == BLUE else color,
            weight="normal" if color == BLUE else "bold",
        )
    for x0, y0, u0, v0, t, dx in [
        (42, 72, 25, 58, "no", -7),
        (60, 72, 76, 58, "yes", 9),
        (15, 38, 11, 24, "yes", -8),
        (31, 38, 37, 24, "no", 6),
    ]:
        arrow(c, x0, y0, u0, v0)
        c.text(
            (x0 + u0) / 2 + dx,
            (y0 + v0) / 2,
            t,
            size=8,
            color=GRAY,
            ha="center",
            va="center",
        )
    x = np.sort(rng.uniform(0, 10, 60))
    y = np.sin(x) + 0.25 * x + rng.normal(0, 0.25, 60)
    fit = np.zeros(60)
    shown = {}
    for step in range(1, 61):
        rest = y - fit
        best = min(
            (
                ((rest[:j] - rest[:j].mean()) ** 2).sum()
                + ((rest[j:] - rest[j:].mean()) ** 2).sum(),
                j,
            )
            for j in range(4, 57)
        )[1]
        fit = fit + 0.35 * np.where(
            np.arange(60) < best, rest[:best].mean(), rest[best:].mean()
        )
        if step in (2, 60):
            shown[step] = fit.copy()
    d.plot(x, y, "o", color=BLUE, ms=3.5, alpha=0.6)
    d.step(x, shown[2], color=GRAY, lw=1.5, where="mid")
    d.step(x, shown[60], color=RED, lw=2, where="mid")
    d.text(0.2, 3.45, "after 60 trees", size=8, color=RED, weight="bold")
    d.text(0.2, 3.0, "after 2 trees", size=8, color=GRAY, weight="bold")
    letters(d, "Boosting: each tree repairs the last")
    for q in (a, b, d):
        q.tick_params(length=0, pad=4)
        q.grid(color=GRID, lw=0.5)
        if q is not b:
            q.set_xticks([])
            q.set_yticks([])
    d.set_ylim(-1.2, 4)
    return fig


def textnets(s):
    """One unit, training, and four ways to read a series."""
    fig = plt.figure(figsize=(6.5, 5.3))
    a = fig.add_axes([0, 0.55, 0.6, 0.45], xlim=(0, 100), ylim=(0, 100))
    a.axis("off")
    a.text(1.5, 95, "One unit: weigh, add, bend", size=9, weight="bold", va="top")
    for i, (name, weight) in enumerate(
        [("month +8%", "0.9"), ("year +60%", "−0.4"), ("stress 1.2", "−0.7")]
    ):
        y = 68 - 23 * i
        a.add_patch(Rectangle((2, y - 7), 25, 14, fc=PALE, ec=BLUE, lw=1.1))
        a.text(14.5, y, name, size=8, ha="center", va="center")
        arrow(a, 27.5, y, 46, 45)
        a.text(
            35,
            y + (4.5 if i == 0 else 3.6 if i == 1 else -5.5),
            f"× {weight}",
            size=8,
            color=RED,
            ha="center",
            va="center",
        )
    a.add_patch(plt.Circle((52, 45), 6.3, fc="#fff0e8", ec=RED, lw=1.3))
    a.text(52, 45, "sum", size=8, ha="center", va="center")
    arrow(a, 58.6, 45, 64.5, 45)
    v = np.linspace(-3, 3, 80)
    a.add_patch(Rectangle((65, 27), 21, 36, fc="white", ec=GRID, lw=1))
    a.plot(75.5 + 3.1 * v, 45 + 14 * np.tanh(v), color=RED, lw=2)
    a.text(75.5, 20, "tanh", size=8, ha="center", color=GRAY)
    arrow(a, 86.5, 45, 93, 45)
    a.text(94, 45, "out", size=8, va="center")
    a.text(
        2, 4, "Training changes only the red numbers, the weights.", size=8, color=GRAY
    )
    b = fig.add_axes([0.66, 0.63, 0.32, 0.27])
    w = np.linspace(-2.4, 2.4, 200)
    b.plot(w, (w - 0.7) ** 2 + 0.4, color=INK, lw=1.6)
    p = [-2.0]
    for _ in range(5):
        p.append(p[-1] - 0.42 * 2 * (p[-1] - 0.7) * 0.6)
    p = np.array(p)
    b.plot(p, (p - 0.7) ** 2 + 0.4, "o-", color=RED, ms=5, lw=1)
    b.set_xticks([])
    b.set_yticks([])
    b.set_ylabel("error", size=8.5)
    b.set_xlabel("one weight", size=8.5)
    letters(b, "Training: downhill, step by step", -0.08, 1.06)
    c = fig.add_axes([0, 0, 1, 0.52], xlim=(0, 100), ylim=(0, 100))
    c.axis("off")
    c.text(
        1, 96, "Four ways to read a series of prices", size=9, weight="bold", va="top"
    )
    titles = [
        ("Dense network", "every input to every\nunit; order is lost", 1),
        ("Convolution", "one small filter slides\nover the days", 26),
        ("Recurrent network", "day by day, with a\nmemory", 51),
        ("Transformer", "each day attends to\nearlier days", 76),
    ]
    rng = np.random.default_rng(1)
    bars = 6 + 9 * rng.random(7)
    for title, body, x in titles:
        c.text(x, 83, title, size=8.5, weight="bold", va="center", color=BLUE)
        c.text(x, 9, body, size=8, va="center")
        for i, h in enumerate(bars):
            c.add_patch(Rectangle((x + 3.1 * i, 22), 2.2, h, fc="#a9cfe3", lw=0))
    dots = [(4 + 5 * i, 68) for i in range(4)]
    for i, h in enumerate(bars):
        for u, v0 in dots:
            c.plot([2.1 + 3.1 * i, u], [23 + h, v0 - 2], color=GRID, lw=0.7, zorder=0)
    for u, v0 in dots:
        c.plot(u, v0, "o", color=RED, ms=7)
    for i in range(5):
        x0 = 26 + 3.1 * i
        c.plot(
            [x0 + 1, x0 + 3.1 * 2 + 1.1],
            [45 + 2.6 * i] * 2,
            color=RED,
            lw=3 if i == 2 else 1.6,
            alpha=1 if i == 2 else 0.35,
        )
    c.text(47, 68, "filter", size=8, color=RED, ha="right")
    for i in range(7):
        u = 52.1 + 3.1 * i
        c.plot(u, 60, "o", color=RED, ms=7)
        c.plot([u, u], [23 + bars[i], 57], color=GRID, lw=1, zorder=0)
        if i:
            arrow(c, u - 2.4, 60, u - 0.8, 60)
    c.text(62, 69, "memory", size=8, color=RED, ha="center")
    for i in range(7):
        u = 77.1 + 3.1 * i
        c.plot(u, 44, "o", color=RED, ms=5)
        for j in range(i):
            w0 = 77.1 + 3.1 * j
            t = np.linspace(0, np.pi, 30)
            strong = (i, j) in {(6, 1), (6, 4)}
            c.plot(
                (u + w0) / 2 + (u - w0) / 2 * np.cos(t),
                46 + 1.55 * (u - w0) * np.sin(t),
                color=RED if strong else GRID,
                lw=1.8 if strong else 0.7,
                zorder=2 if strong else 0,
            )
    return fig


def honesty(s):
    """Walking forward, overfitting, luck, and the test against the same calls."""
    book = fresh("textbook11")
    fig, axs = plt.subplots(2, 2, figsize=(6.5, 4.9), layout="constrained")
    (a, b), (c, d) = axs
    for i in range(5):
        a.barh(-i, 4 + i, 0.55, color="#a9cfe3")
        a.barh(-i, 1, 0.55, left=4 + i, color=RED)
        a.barh(-i, 4 - i, 0.55, left=5 + i, color="#eef2f5")
    a.text(0.15, 0, "learn", size=8, va="center")
    a.text(
        4.5,
        0.62,
        "forecast",
        size=8,
        va="center",
        ha="center",
        color=RED,
        weight="bold",
    )
    a.text(7, 0, "still unknown", size=8, va="center", color=GRAY, ha="center")
    a.set_yticks([-i for i in range(5)], [2020 + i for i in range(5)])
    a.set_xticks([])
    a.set_ylim(-4.5, 1)
    letters(a, "Walking forward")
    a.tick_params(length=0, pad=4)
    o = book["overfitting"]
    b.plot(o["size"], o["train"], color=TEAL, lw=2)
    b.plot(o["size"], o["test"], color=RED, lw=2)
    b.set_ylim(0, 3.2)
    b.set_xlim(0, 75)
    b.text(47, 2.62, "new data", size=8, color=RED, weight="bold", ha="right")
    b.text(73, 0.62, "known data", size=8, color=TEAL, weight="bold", ha="right")
    b.set_xlabel("Number of inputs, 95 cases", size=8.5)
    b.set_ylabel("Error", size=8.5)
    b.set_yticks([])
    letters(b, "Overfitting: learning by heart")
    plain(b, False)
    n = list(book["luck"])
    x = np.arange(len(n))
    q = np.array([book["luck"][k] for k in n])
    c.bar(x, q[:, 2] - q[:, 0], 0.55, bottom=q[:, 0], color="#d9c9e6")
    c.plot(x, q[:, 1], "_", color=PURPLE, ms=17, mew=2.5)
    c.axhline(0, color=INK, lw=1, ls="--")
    c.text(5.45, -0.55, "holding bitcoin", size=8, ha="right")
    c.set_xticks(x, n)
    c.set_yticks([-2, 0, 2], ["1/4", "equal", "4 times"])
    c.set_xlabel("Number of random strategies tried", size=8.5)
    letters(c, "Luck: the best of many useless ones")
    plain(c)
    h = book["shifts"]
    e = np.array(h["edges"])
    d.bar(e[:-1], h["count"], 2.5, align="edge", color="#a9cfe3", ec="white", lw=0.5)
    d.axvline(h["own"], color=RED, lw=2)
    d.text(
        h["own"] + 1,
        330,
        f"joint\nmodel:\n−{-h['own']:.0f}%",
        size=8,
        color=RED,
        weight="bold",
        va="center",
    )
    d.set_xticks([-80, -60, -40, -20], ["−80%", "−60%", "−40%", "−20%"])
    d.set_yticks([])
    d.set_xlim(-90, -17)
    d.set_xlabel("Largest fall of the same calls on other days", size=8.5)
    letters(d, "Test: skill or luck of the days?")
    plain(d, False)
    return fig


def last(name):
    return json.loads((ROUND_12 / f"{name}.json").read_bytes())


NAMES_12 = {
    "SWING": "Swing only",
    "LOGIT": "Regression, 27 inputs",
    "DENSE": "Fixed network",
    "MEMORY": "Network with memory",
    "RESERVOIR": "Reservoir",
    "REWIRING": "Rewiring network",
    "GROWING": "Growing network",
    "EVOLUTION": "Bred network",
    "PLASTIC": "Never-finished network",
    "GRAPH": "Graph network",
    "SIMULATED WORLDS": "Trained on artificial crashes",
    "WORST DECADE": "Trained on the worst decade",
    "COMMITTEE": "Average of all networks",
}


def century(s):
    """One hundred years of falls, and what follows calm and wild weeks."""
    doc = last("textbook12")
    fig, (a, b) = plt.subplots(
        2, 1, figsize=(6.5, 4.9), layout="constrained", height_ratios=[1.15, 1]
    )
    t = np.array([int(m[:4]) + (int(m[5:]) - 0.5) / 12 for m in doc["months"]])
    v = 100 * np.array(doc["below_high"])
    a.fill_between(t, v, 0, color="#a9cfe3", lw=0)
    for f in doc["falls"]:
        lo, hi = (int(f[k][:4]) + (int(f[k][5:7]) - 1) / 12 for k in ("high", "back"))
        on = (t >= lo) & (t <= hi + 0.1)
        a.fill_between(t[on], v[on], 0, color=RED, lw=0, alpha=0.75)
    for f, x, y, side in (
        ("1929", 1934.2, -83, "left"),
        ("1973", 1976.0, -50, "left"),
        ("1987", 1989.0, -36, "left"),
        ("2000", 2001.4, -52, "right"),
        ("2007", 2010.4, -56, "left"),
        ("2020", 2026.7, -41, "right"),
    ):
        depth = next(q["depth"] for q in doc["falls"] if q["high"].startswith(f))
        a.text(x, y, f"{f}: −{-100 * depth:.0f}%", size=8, ha=side, va="center")
    a.set_ylim(-92, 0)
    a.set_xlim(1926.5, 2027)
    a.set_yticks([0, -20, -40, -60, -80], ["0%", "−20%", "−40%", "−60%", "−80%"])
    plain(a)
    a.set_title(
        "US shares: distance from the last high (red: falls of 20% and more)",
        size=9,
        loc="left",
        weight="bold",
    )
    k = np.arange(5)
    risk, gain = (
        100 * np.array(doc[q]) for q in ("collapse_by_quintile", "return_by_quintile")
    )
    b.bar(k - 0.2, risk, 0.38, color=RED)
    b.bar(k + 0.2, gain, 0.38, color=BLUE)
    for i in range(5):
        b.text(i - 0.2, risk[i] + 0.7, f"{risk[i]:.0f}%", size=8.5, ha="center")
        b.text(i + 0.2, gain[i] + 0.7, f"{gain[i]:.1f}%", size=8.5, ha="center")
    b.set_xticks(k, ["calmest\nfifth", "calm", "middle", "wild", "wildest\nfifth"])
    b.set_yticks([])
    b.set_ylim(0, 39)
    b.tick_params(length=0)
    b.set_title(
        "What followed in the next three months, by the swing of the days before",
        size=9,
        loc="left",
        weight="bold",
    )
    b.text(-0.4, 32, "fell by 10% or more", size=8.5, color=RED, weight="bold")
    b.text(-0.4, 27.5, "average return", size=8.5, color=BLUE, weight="bold")
    return fig


def tennets(s):
    """Eight ways to learn, each drawn on its own."""
    fig = plt.figure(figsize=(6.5, 5.5))
    c = fig.add_axes([0, 0, 1, 1], xlim=(0, 100), ylim=(0, 100))
    c.axis("off")
    rng = np.random.default_rng(4)
    cells = [
        (
            "Memory (GRU)",
            "Reads 52 weeks one by\none; gates decide what\nit keeps",
            1,
            52,
        ),
        (
            "Reservoir",
            "300 random units that\nnever learn; only the\nreadout does",
            26,
            52,
        ),
        ("Rewiring", "Cuts weak connections,\ngrows new ones where\nthey help", 51, 52),
        (
            "Growing",
            "Starts with 2 units, adds\none after the other and\nstops in time",
            76,
            52,
        ),
        ("Bred", "120 networks compete;\nthe best have children\nwith changes", 1, 2),
        (
            "Never finished",
            "Learns every week for a\ncentury; useless units\nare replaced",
            26,
            2,
        ),
        (
            "Graph",
            "Industries are nodes;\ntheir correlations are\nthe connections",
            51,
            2,
        ),
        (
            "Artificial crashes",
            "First school: 40 invented\nmarkets with contagious\ncrashes",
            76,
            2,
        ),
    ]
    for title, body, x, y in cells:
        c.add_patch(Rectangle((x, y), 23, 46, fc="white", ec=GRID, lw=1, zorder=-1))
        c.text(x + 1.3, y + 42.4, title, size=9, weight="bold", color=BLUE, va="center")
        c.text(x + 1.3, y + 6.3, body, size=7.6, va="center", linespacing=1.25)

    def dot(x, y, color=BLUE, size=6, **more):
        c.plot(x, y, "o", color=color, ms=size, **more)

    def line(x, y, color=GRID, lw=1.0, **more):
        c.plot(x, y, color=color, lw=lw, zorder=0, **more)

    # memory
    for i in range(5):
        u = 3.8 + 4.2 * i
        c.add_patch(Rectangle((u - 1, 66), 2, 3 + 5 * rng.random(), fc="#a9cfe3", lw=0))
        line([u, u], [74, 81])
        dot(u, 83, RED, 7)
        if i:
            arrow(c, u - 3.1, 83, u - 1.1, 83)
    c.text(12.4, 88.5, "memory", size=7.6, color=RED, ha="center", va="center")
    # reservoir
    p = np.column_stack([rng.uniform(29, 41, 16), rng.uniform(68, 88, 16)])
    for i in range(16):
        for j in rng.choice(16, 2, replace=False):
            line([p[i, 0], p[j, 0]], [p[i, 1], p[j, 1]])
    dot(p[:, 0], p[:, 1], GRAY, 4, ls="")
    for i in (2, 5, 9, 12):
        line([p[i, 0], 46], [p[i, 1], 78], RED, 1.1)
    dot(46, 78, RED, 7)
    # rewiring
    left, right = (
        [(54, 68 + 5 * i) for i in range(5)],
        [(70, 70.5 + 5 * i) for i in range(4)],
    )
    links = [(0, 0), (1, 2), (2, 1), (3, 3), (4, 2), (2, 3)]
    for i, j in links:
        line([54, 70], [left[i][1], right[j][1]], BLUE, 1.4)
    for i, j in ((4, 0), (0, 3)):
        line([54, 70], [left[i][1], right[j][1]], GRAY, 1, ls=(0, (2, 2)))
    for i, j in ((1, 0), (3, 1)):
        line([54, 70], [left[i][1], right[j][1]], RED, 2)
    for x, y in left + right:
        dot(x, y)
    c.text(62, 91, "cut", size=7.6, color=GRAY, ha="right", va="center")
    c.text(64, 91, "new", size=7.6, color=RED, ha="left", va="center", weight="bold")
    # growing
    for k, n in enumerate((2, 3, 5)):
        u = 79 + 7 * k
        for i in range(n):
            y = 78 + 4.4 * (i - (n - 1) / 2)
            fresh_unit = k and i >= (2, 2, 3)[k]
            line([u, u + 3.6], [y, 78], RED if fresh_unit else GRID, 1.2)
            dot(u, y, RED if fresh_unit else BLUE)
        dot(u + 3.6, 78, INK, 5)
        if k < 2:
            arrow(c, u + 4.4, 78, u + 6.2, 78)
    # bred
    tree = {
        0: [(4, 38), (10, 38), (16, 38), (22, 38)],
        1: [(4, 28), (10, 28), (16, 28), (22, 28)],
        2: [(4, 18), (10, 18), (16, 18), (22, 18)],
    }
    for g, a_, b_ in (
        (0, 1, 0),
        (0, 1, 1),
        (0, 1, 2),
        (0, 3, 3),
        (1, 2, 0),
        (1, 2, 1),
        (1, 2, 2),
        (1, 1, 3),
    ):
        line(
            [tree[g][a_][0], tree[g + 1][b_][0]],
            [tree[g][a_][1], tree[g + 1][b_][1]],
            GRAY,
            0.9,
        )
    for g, pts in tree.items():
        for i, (x, y) in enumerate(pts):
            dot(x, y, RED if (g, i) in {(0, 1), (1, 2), (2, 1)} else "#a9cfe3", 8)
    # never finished
    q = np.linspace(28, 47, 6)
    for i, x in enumerate(q):
        for j, y in enumerate((20, 26, 32, 38)):
            dot(x, y, RED if (i, j) in {(1, 2), (3, 0), (4, 3)} else BLUE, 5)
            if i:
                line([q[i - 1], x], [y, y])
    c.text(29, 14.2, "1926", size=7.6, color=GRAY, ha="center", va="center")
    c.text(46, 14.2, "2026", size=7.6, color=GRAY, ha="center", va="center")
    # graph
    names = [
        ("banks", 55.5, 38),
        ("steel", 68, 37),
        ("oil", 55, 22),
        ("food", 62, 29),
        ("autos", 69.5, 24),
        ("drugs", 62, 17),
    ]
    for i, j, w in (
        (0, 1, 2.4),
        (1, 4, 2.6),
        (0, 3, 0.8),
        (3, 5, 1.6),
        (2, 1, 1),
        (4, 3, 0.8),
        (2, 5, 0.7),
    ):
        line(
            [names[i][1], names[j][1]],
            [names[i][2], names[j][2]],
            RED if w > 2 else GRAY,
            w,
        )
    for n, x, y in names:
        c.text(
            x,
            y,
            n,
            size=7.4,
            ha="center",
            va="center",
            bbox={"boxstyle": "round,pad=0.25", "fc": PALE, "ec": BLUE, "lw": 0.8},
        )
    # artificial crashes
    for k in range(3):
        steps = rng.normal(0.05, 0.35, 60)
        for start in rng.choice(np.arange(10, 50), 1):
            steps[start : start + 5] -= np.array([1.6, 0.4, 1.9, 0.9, 0.5])
        path = np.cumsum(steps)
        path = (path - path.min()) / (path.max() - path.min())
        c.plot(
            np.linspace(78, 97, 60),
            32.5 - 9 * k + 6.5 * path,
            color=(BLUE, RED, TEAL)[k],
            lw=1.1,
        )
    return fig


def rebuilt(s):
    """Real networks: how the rewiring network moved its connections, and what breeding left over."""
    doc = last("textbook12")
    rows, evo = doc["rewiring"], doc["evolution"]
    fig = plt.figure(figsize=(6.5, 3.8))
    short = [
        "size of the swing",
        "1 week",
        "1 month",
        "3 months",
        "1 year",
        "from 1-year high",
        "from 2-year high",
        "swing, 1 month",
        "swing, 3 months",
        "swing, long",
        "share of falls",
        "skew",
        "days since high",
        "market, 1 month",
        "market, 1 year",
        "market, from high",
        "market, swing",
        "correlation",
        "its change",
        "absorption",
        "its change ",
        "turbulence",
        "breadth",
        "spread",
        "banks",
        "cyclical",
        "new lows",
    ]
    for k, (name, title) in enumerate(
        (("first", "Before training"), ("last", "After training"))
    ):
        a = fig.add_axes([0.035, 0.515 - 0.415 * k, 0.43, 0.335])
        own, other = np.array(rows[name]), np.array(rows["last" if k == 0 else "first"])
        alt = "#a7b4bd" if k == 0 else RED
        for r_i, c_i in np.argwhere(own == 1):
            a.add_patch(
                Rectangle(
                    (c_i, r_i), 1, 1, fc=BLUE if other[r_i, c_i] == 1 else alt, lw=0
                )
            )
        a.set_xlim(0, own.shape[1])
        a.set_ylim(own.shape[0], 0)
        a.set_xticks([])
        a.set_yticks([])
        a.set_ylabel("27 inputs", size=8)
        if k:
            a.set_xlabel("96 units of the first layer", size=8)
        a.set_title(title, size=8.5, loc="left", weight="bold")
        for side in a.spines.values():
            side.set_visible(True)
            side.set_color(GRID)
    fig.text(0.035, 0.955, "Rewiring", size=9, weight="bold", va="center")
    fig.text(0.21, 0.955, "gray: cut", size=8, color=GRAY, va="center")
    fig.text(0.30, 0.955, "blue: kept", size=8, color=BLUE, va="center")
    fig.text(0.40, 0.955, "red: new", size=8, color=RED, weight="bold", va="center")
    b = fig.add_axes([0.5, 0.0, 0.5, 0.95], xlim=(0, 100), ylim=(0, 100))
    b.axis("off")
    best = evo["best"][2]
    fig.text(
        0.53,
        0.955,
        "A bred network: all that is left",
        size=9,
        weight="bold",
        va="center",
    )
    into = sorted(
        {i for i, _, _ in best if isinstance(i, int) and i < 27},
        key=lambda i: (i not in {i_ for i_, j, _ in best if j == "out"}, i),
    )
    y = {i: 90 - 72 * k / (len(into) - 1) for k, i in enumerate(into)}
    hidden = sorted({j for _, j, _ in best if j != "out"}, reverse=True)
    place = {
        **{h: ((68, 42), (66, 22), (74, 10))[k] for k, h in enumerate(hidden)},
        "out": (88, 66),
        **{i: (43, y[i]) for i in into},
    }
    for i, j, w in best:
        if i == 27:
            continue
        start, end = place[i], place[j]
        color, width = RED if w > 0 else BLUE, 0.8 + 3.4 * abs(w)
        if i == j:
            b.add_patch(
                plt.Circle(
                    (start[0] + 3.6, start[1] - 3.6), 3.9, fc="none", ec=color, lw=width
                )
            )
        else:
            b.plot(
                [start[0], end[0]],
                [start[1], end[1]],
                color=color,
                lw=width,
                zorder=0,
                solid_capstyle="round",
            )
    for i in into:
        b.text(
            41.5,
            y[i],
            short[i].strip() if i != 18 else "change of correlation",
            size=8,
            ha="right",
            va="center",
        )
        b.plot(43, y[i], "o", color=INK, ms=4)
    for h in hidden:
        b.plot(*place[h], "o", color=GRAY, ms=9)
    b.plot(*place["out"], "o", color=INK, ms=13)
    b.text(88, 72, "chance of\na collapse", size=8, ha="center", va="bottom")
    b.text(
        99,
        7,
        "red: raises the next value",
        size=8,
        color=RED,
        ha="right",
        weight="bold",
    )
    b.text(99, 1, "blue: lowers it", size=8, color=BLUE, ha="right", weight="bold")
    return fig


def sharealarm(s):
    """Shares 1990 to 2026: recognizing collapses and limiting losses."""
    doc = last("test12-test")
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(6.5, 4.2), layout="constrained", width_ratios=[1, 1], sharey=True
    )
    order = sorted(
        (k for k in NAMES_12 if k not in ("SWING", "LOGIT", "COMMITTEE")),
        key=lambda k: -doc["detection"][k]["auc"],
    )
    order = ["SWING", "LOGIT", *order, "COMMITTEE"]
    spots = [0, -1, *(-2.5 - i for i in range(10)), -13]
    for y, k in zip(spots, order, strict=True):
        r, p = doc["detection"][k], doc["protection"][k]
        color = (
            RED if k == doc["candidate"] else BLUE if k in ("SWING", "LOGIT") else TEAL
        )
        a.plot([r["low"], r["high"]], [y, y], color=color, lw=2.2, alpha=0.4)
        a.plot(r["auc"], y, "o", color=color, ms=6.5)
        a.text(0.795, y, f"{r['auc']:.2f}", size=8.5, va="center", ha="right")
        own, same = 100 * p["fall"], 100 * p["fall_constant"]
        b.plot([own, same], [y, y], color=GRID, lw=5, solid_capstyle="butt", zorder=1)
        b.plot(same, y, "|", color=INK, ms=12, mew=1.8, zorder=2)
        b.plot(own, y, "o", color=color, ms=6.5, zorder=3)
    a.axvline(0.5, color=INK, lw=1, ls="--", zorder=0)
    a.axvline(doc["detection"]["SWING"]["auc"], color=BLUE, lw=1, ls=":", zorder=0)
    a.text(0.505, 0.95, "chance", size=8, va="center")
    a.set_yticks(spots, [NAMES_12[k] for k in order])
    a.set_ylim(-13.7, 1.5)
    a.set_xlim(0.48, 0.8)
    a.set_xticks([0.5, 0.6, 0.7])
    a.set_xlabel("Area under the ROC curve")
    a.set_title("Recognizing collapses", size=9, loc="left", weight="bold")
    held = 100 * doc["protection"]["SWING"]["fall_held"]
    b.axvline(held, color=GRAY, lw=1, ls="--", zorder=0)
    b.text(held + 0.7, 0.95, "always held", size=8, color=GRAY, va="center")
    b.set_xlim(-72, -48)
    b.set_xticks([-70, -65, -60, -55, -50], ["−70%", "−65%", "−60%", "−55%", "−50%"])
    b.set_xlabel("Largest fall (54 markets,\nfrom mean log drawdown)")
    b.set_title("Limiting the loss", size=9, loc="left", weight="bold")
    for x in (a, b):
        x.tick_params(length=0, pad=4)
    b.grid(axis="x", color=GRID, lw=0.6)
    return fig


def tops(s):
    """What the alarms said around the six collapses of the World since 1998."""
    doc = last("test12-test")["events"]
    fig, axes = plt.subplots(
        1, 6, figsize=(6.5, 3.1), layout="constrained", sharey=True
    )
    keys = ("four_weeks_before", "at_high", "at_minus10", "highest")
    for a, (name, e) in zip(axes, doc.items(), strict=True):
        a.axhspan(0.18, 1, color=PALE, lw=0, zorder=0)
        for i, k in enumerate(keys):
            v = np.array(
                [
                    m[k]
                    for n, m in e["models"].items()
                    if n not in ("SWING", "LOGIT", "COMMITTEE")
                ]
            )
            x = i + np.linspace(-0.24, 0.24, len(v))
            a.plot(
                x,
                np.sort(v),
                "o",
                ms=3.4,
                color=RED if k == "at_high" else GRAY,
                alpha=0.85,
            )
            a.plot([i - 0.32, i + 0.32], [np.median(v)] * 2, color=INK, lw=1.8)
        a.set_yscale("log")
        a.set_ylim(0.2, 3.2)
        a.set_yticks([0.25, 0.5, 1, 2], ["¼×", "½×", "usual", "2×"])
        a.minorticks_off()
        a.set_xlim(-0.6, 3.6)
        a.set_xticks(
            range(4),
            ["4 weeks before", "at the high", "10% below", "most alarmed"],
            rotation=90,
        )
        a.tick_params(length=0, pad=3)
        a.set_title(
            f"{name.replace('2000 to 2002', '2000–02')}\n−{-100 * e['depth']:.0f}%",
            size=8.5,
            weight="bold",
        )
    axes[0].set_ylabel("Stated danger", size=8.5)
    return fig


def r13(name):
    return json.loads((ROUND_13 / f"{name}.json").read_bytes())


def macro(s):
    """Strategy test 9: paired PRICE, JOINT and MACRO detection and drawdown vs. growth on 12 untouched countries."""
    doc = r13("test13")["fresh"]
    det, prot = doc["detection"], doc["protection"]
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(6.5, 4.35), layout="constrained", width_ratios=[1.16, 1.0]
    )
    archs = [
        "MEMORY",
        "COMMITTEE",
        "REWIRING",
        "RESERVOIR",
        "EVOLUTION",
        "DENSE",
        "LOGIT",
        "GROWING",
        "PLASTIC",
    ]
    labels = {
        "SWING": "Swing only",
        "MEMORY": "Memory",
        "COMMITTEE": "Committee (7)",
        "REWIRING": "Rewiring",
        "RESERVOIR": "Reservoir",
        "EVOLUTION": "Bred (candidate)",
        "DENSE": "Fixed",
        "LOGIT": "Regression",
        "GROWING": "Growing",
        "PLASTIC": "Never-finished",
    }
    spots = [0.0, *(-1.15 - i for i in range(len(archs)))]
    # Candidate highlight band
    cand_y = spots[1 + archs.index("EVOLUTION")]
    a.axhspan(cand_y - 0.45, cand_y + 0.45, color=PALE, lw=0, zorder=0)
    # SWING baseline row
    sw = det["SWING"]
    a.plot(sw["ci95"], [0.0, 0.0], color=BLUE, lw=2.2, alpha=0.35, zorder=2)
    a.plot(sw["auc"], 0.0, "o", color=BLUE, ms=5.8, zorder=4)
    a.text(
        0.778, 0.0, f"{sw['auc']:.2f}", size=7.6, color=BLUE, va="center", ha="right"
    )
    for y, k in zip(spots[1:], archs, strict=True):
        dp, dj, dm = det[f"{k} PRICE"], det[f"{k} JOINT"], det[f"{k} MACRO"]
        is_cand = k == "EVOLUTION"
        a.plot(
            dj["ci95"],
            [y, y],
            color=RED,
            lw=2.4 if is_cand else 1.8,
            alpha=0.38 if is_cand else 0.25,
            zorder=2,
        )
        a.plot([dp["auc"], dj["auc"]], [y + 0.16, y], color=GRID, lw=0.9, zorder=1)
        a.plot(
            dp["auc"],
            y + 0.16,
            "o",
            color=TEAL,
            ms=4.8,
            zorder=4,
            label="Price" if k == "MEMORY" else None,
        )
        a.plot(
            dj["auc"],
            y,
            "s",
            color=RED,
            ms=5.6 if is_cand else 4.6,
            zorder=5,
            label="Joint (P+M)" if k == "MEMORY" else None,
        )
        a.plot(
            dm["auc"],
            y - 0.18,
            "^",
            color=GRAY,
            ms=4.4,
            zorder=3,
            label="Macro" if k == "MEMORY" else None,
        )
        a.text(
            0.778,
            y,
            f"{dj['auc']:.2f}",
            size=7.6,
            color=RED if is_cand else INK,
            weight="bold" if is_cand else "normal",
            va="center",
            ha="right",
        )
    a.axvline(0.5, ymax=0.92, color=INK, lw=0.9, ls="--", zorder=0)
    a.axvline(sw["auc"], ymax=0.92, color=BLUE, lw=0.9, ls=":", zorder=0)
    a.text(0.504, -0.58, "chance", size=7.2, color=INK, va="center")
    a.set_yticks(spots, [labels["SWING"], *[labels[k] for k in archs]])
    for tick, name in zip(a.get_yticklabels(), ["SWING", *archs], strict=True):
        if name == "EVOLUTION":
            tick.set_fontweight("bold")
            tick.set_color(RED)
    a.set_ylim(spots[-1] - 0.65, 1.45)
    a.set_xlim(0.48, 0.785)
    a.set_xticks([0.5, 0.55, 0.6, 0.65, 0.7])
    a.set_xlabel("Area under the ROC curve (95% CI on Joint)", size=8.3)
    a.set_title(
        "12 untouched countries: detection", size=8.8, loc="left", weight="bold"
    )
    a.legend(
        loc="upper left",
        ncol=3,
        frameon=False,
        fontsize=7.0,
        columnspacing=0.65,
        handletextpad=0.25,
        borderaxespad=0.15,
    )

    # Right panel: Mean largest fall vs. cumulative mean log growth
    ej = prot["EVOLUTION JOINT"]
    cf, cg = 100 * ej["max_fall_constant_pct"], ej["log_growth_constant"]
    hf, hg = 100 * ej["max_fall_held_pct"], ej["log_growth_held"]
    b.add_patch(
        Rectangle(
            (cf, cg),
            -48.5 - cf,
            2.05 - cg,
            fc="#e6f4f1",
            ec="none",
            zorder=0,
        )
    )
    b.axvline(cf, color=GRAY, lw=0.8, ls=":", zorder=1)
    b.axhline(cg, color=GRAY, lw=0.8, ls=":", zorder=1)
    b.text(
        -48.9,
        2.042,
        "Pass zone\n(safer & ≥ const.)",
        size=7.0,
        color=TEAL,
        ha="right",
        va="top",
        weight="bold",
    )
    # Benchmarks
    b.plot(hf, hg, "s", mfc="white", mec=INK, mew=1.3, ms=5.8, zorder=4)
    b.text(
        hf + 0.4,
        hg + 0.008,
        f"Always held\n({hf:.1f}%, {hg:.2f})",
        size=7.1,
        color=INK,
        ha="left",
        va="bottom",
    )
    b.plot(cf, cg, "D", color=INK, ms=5.0, zorder=4)
    b.text(
        cf - 0.45,
        cg + 0.006,
        f"Const. share\n({cf:.1f}%, {cg:.2f})",
        size=7.0,
        color=INK,
        ha="right",
        va="bottom",
    )
    # Arrow from candidate's constant share to candidate
    ef, eg = 100 * ej["max_fall_pct"], ej["log_growth"]
    b.annotate(
        "",
        xy=(ef, eg + 0.009),
        xytext=(cf, cg - 0.008),
        arrowprops={"arrowstyle": "->", "color": RED, "lw": 1.1, "ls": "--"},
        zorder=3,
    )
    pts = [
        ("EVOLUTION JOINT", "s", RED, RED, 6.8, (-2.0, 0.012), "right", "bottom"),
        ("EVOLUTION PRICE", "o", TEAL, TEAL, 5.8, (1.1, -0.023), "right", "top"),
        ("EVOLUTION MACRO", "^", GRAY, GRAY, 5.4, (0.55, -0.005), "left", "top"),
        ("SWING", "o", BLUE, BLUE, 5.2, (0.45, -0.002), "left", "center"),
        (
            "COMMITTEE JOINT",
            "o",
            PURPLE,
            PURPLE,
            5.0,
            (-2.5, 0.014),
            "right",
            "bottom",
        ),
        ("LOGIT JOINT", "o", "white", BLUE, 5.0, (0.4, 0.008), "left", "bottom"),
    ]
    holm_p = r13("test13")["fresh"]["primary"]["holm"][1]
    short_p = {
        "EVOLUTION JOINT": f"Bred Joint\n({ef:.1f}%, {eg:.2f}\nHolm p = {holm_p:.3f})",
        "EVOLUTION PRICE": "Bred Price\n(−50.6%, 1.92)",
        "EVOLUTION MACRO": "Bred Macro",
        "SWING": "Swing",
        "COMMITTEE JOINT": "Committee Joint",
        "LOGIT JOINT": "Logit Joint",
    }
    for key, mk, fc, ec, ms, (dx, dy), ha, va in pts:
        d = prot[key]
        x, y = 100 * d["max_fall_pct"], d["log_growth"]
        b.plot(x, y, mk, mfc=fc, mec=ec, mew=1.2, ms=ms, zorder=5)
        b.text(
            x + dx,
            y + dy,
            short_p[key],
            size=7.0,
            color=ec if key != "LOGIT JOINT" else BLUE,
            weight="bold" if key == "EVOLUTION JOINT" else "normal",
            ha=ha,
            va=va,
        )
    b.set_xlim(-65.5, -48.5)
    b.set_ylim(1.73, 2.055)
    b.set_xticks([-65, -60, -55, -50], ["−65%", "−60%", "−55%", "−50%"])
    b.set_yticks([1.75, 1.8, 1.85, 1.9, 1.95, 2.0])
    b.set_xlabel("Mean largest fall (right = safer)", size=8.3)
    b.set_ylabel("Cumulative mean log growth", size=8.3)
    b.set_title("Drawdown vs. growth", size=8.8, loc="left", weight="bold")
    b.grid(color=GRID, lw=0.5, alpha=0.8)
    for ax in (a, b):
        ax.tick_params(length=0, pad=3.5, labelsize=8)
    return fig


def regimes(s):
    """Strategy test 9: US validation decades, historical holdout panels, and 8 retrospective peak diagnostics."""
    val = r13("val13")["models"]
    tst = r13("test13")
    lat = r13("later13")["coins"]["detection"]
    fig = plt.figure(figsize=(6.5, 4.45), layout="constrained")
    gs = fig.add_gridspec(2, 2, width_ratios=[1.05, 1.15], height_ratios=[0.95, 1.15])
    a1 = fig.add_subplot(gs[0, 0])
    a2 = fig.add_subplot(gs[1, 0])
    b = fig.add_subplot(gs[:, 1])

    # Top-left: 1960s / 1970s / 1980s US validation log-score gain vs. SWING
    decs = ["196", "197", "198"]
    x0 = np.arange(len(decs))
    w = 0.24
    series_v = [
        ("EVOLUTION PRICE", "Price", TEAL, -w),
        ("EVOLUTION JOINT", "Joint", RED, 0.0),
        ("EVOLUTION MACRO", "Macro", GRAY, w),
    ]
    a1.axhline(0.0, color=INK, lw=0.9, ls="--", zorder=1)
    for key, lbl, col, off in series_v:
        vals = [val[key]["decades"][d] for d in decs]
        a1.bar(x0 + off, vals, width=w * 0.92, color=col, label=lbl, zorder=3)
    a1.set_xticks(x0, ["1960s", "1970s", "1980s"])
    a1.set_ylim(-0.024, 0.034)
    a1.set_yticks([-0.02, 0.0, 0.02])
    a1.set_ylabel("Bits vs. Swing", size=8)
    a1.set_title("US validation (1960–1989)", size=8.6, loc="left", weight="bold")
    a1.grid(axis="y", color=GRID, lw=0.5)
    a1.legend(
        loc="upper left",
        frameon=False,
        ncol=3,
        fontsize=7.2,
        handlelength=1.0,
        columnspacing=0.8,
        handletextpad=0.35,
    )

    # Bottom-left: 1990-2026 AUC across all 5 evaluation panels
    panels = [
        ("12 fresh countries", tst["fresh"]["detection"]),
        ("54 Round-12 series", tst["round12"]["detection"]),
        ("3 late countries", tst["late"]["detection"]),
        ("MSCI World", tst["msci"]["detection"]),
        ("389 coins (2021–26)", lat),
    ]
    ys = np.arange(len(panels))[::-1]
    a2.axvline(0.5, color=INK, lw=0.9, ls="--", zorder=1)
    for y, (_, det) in zip(ys, panels, strict=True):
        p_auc = det["EVOLUTION PRICE"]["auc"]
        j_auc = det["EVOLUTION JOINT"]["auc"]
        m_auc = det["EVOLUTION MACRO"]["auc"]
        s_auc = det["SWING"]["auc"]
        a2.plot([p_auc, j_auc], [y, y], color=GRID, lw=1.4, zorder=2)
        a2.plot(
            s_auc,
            y,
            "|",
            color=BLUE,
            ms=9.5,
            mew=1.8,
            zorder=3,
            label="Swing" if y == ys[0] else None,
        )
        a2.plot(p_auc, y, "o", color=TEAL, ms=5.0, zorder=4)
        a2.plot(j_auc, y, "s", color=RED, ms=5.2, zorder=5)
        a2.plot(m_auc, y, "^", color=GRAY, ms=4.5, zorder=3)
    a2.set_yticks(ys, [p[0] for p in panels])
    a2.set_ylim(-0.6, len(panels) - 0.4)
    a2.set_xlim(0.46, 0.725)
    a2.set_xticks([0.5, 0.55, 0.6, 0.65, 0.7])
    a2.set_xlabel("Historical holdout AUC (1990–2026)", size=8)
    a2.set_title("Post-1989 panels", size=8.6, loc="left", weight="bold")
    a2.grid(axis="x", color=GRID, lw=0.5)
    a2.legend(
        loc="lower right",
        bbox_to_anchor=(1.0, 1.01),
        frameon=False,
        fontsize=7.2,
        handletextpad=0.3,
        borderaxespad=0.0,
    )

    # Right: 8 retrospective peak diagnostics
    highs = tst["highs"]
    events = [
        ("1973", "1973 (US)"),
        ("1987", "1987 (US)"),
        ("1998", "1998 (World)"),
        ("2000 to 2002", "2000 (World)"),
        ("2008", "2007 (World)"),
        ("2011", "2011* (World)"),
        ("2020", "2020 (World)"),
        ("2022", "2021* (World)"),
    ]
    yp = np.arange(len(events))[::-1]
    b.axvspan(0.15, 1.0, color=PALE, lw=0, zorder=0)
    b.axvline(1.0, ymin=0.075, color=INK, lw=1.0, ls="--", zorder=1)
    b.text(
        0.985, 7.52, "US baseline (~23%)", size=7.1, color=INK, ha="right", va="bottom"
    )
    ylabels = []
    for y, (ek, lbl) in zip(yp, events, strict=True):
        d = highs[ek]
        ah = d["at_high"]
        ylabels.append(f"{lbl}  −{-100 * d['depth']:.0f}%")
        b.plot(
            [ah["EVOLUTION PRICE"], ah["EVOLUTION JOINT"]],
            [y, y],
            color=GRID,
            lw=1.4,
            zorder=2,
        )
        b.plot(
            ah["SWING"],
            y,
            "|",
            color=BLUE,
            ms=9.5,
            mew=1.8,
            zorder=3,
            label="Swing" if y == yp[0] else None,
        )
        b.plot(
            ah["EVOLUTION PRICE"],
            y,
            "o",
            color=TEAL,
            ms=5.2,
            zorder=4,
            label="Bred Price" if y == yp[0] else None,
        )
        b.plot(
            ah["EVOLUTION JOINT"],
            y,
            "s",
            color=RED,
            ms=5.5,
            zorder=5,
            label="Bred Joint" if y == yp[0] else None,
        )
        b.plot(
            ah["EVOLUTION MACRO"],
            y,
            "^",
            color=GRAY,
            ms=5.0,
            zorder=3,
            label="Bred Macro" if y == yp[0] else None,
        )
    b.set_yticks(yp, ylabels)
    b.set_ylim(-0.85, 7.8)
    b.set_xlim(0.15, 1.15)
    b.set_xticks([0.25, 0.5, 0.75, 1.0], ["0.25×", "0.5×", "0.75×", "1.0×"])
    b.set_xlabel("Forecast ÷ US training rate (~23%)", size=8)
    b.set_title("Retrospective peak diagnostics", size=8.6, loc="left", weight="bold")
    b.text(
        0.16,
        -0.78,
        "*≤10% loss in 63 sessions (7.7%, 10.0%).",
        size=6.8,
        color=GRAY,
        va="bottom",
    )
    b.legend(
        loc="lower right",
        bbox_to_anchor=(1.0, 0.08),
        frameon=True,
        facecolor="white",
        edgecolor=GRID,
        fontsize=7.0,
        handletextpad=0.3,
        borderpad=0.3,
    )
    b.grid(axis="x", color=GRID, lw=0.5)
    for ax in (a1, a2, b):
        ax.tick_params(length=0, pad=3.5, labelsize=7.8)
    return fig


def simrepair(s):
    """Round 14 diagnostic r2 2x2 + 10,000-path comparison of ETF custody and active hashrate."""
    fig, (a, b) = chart(4.55, 2, gridspec_kw={"height_ratios": [1.0, 1.12]})
    origin = date.fromisoformat(CUTOFF)
    flows = data("etf-and-cme-flows-2024", "daily_flows")
    obs_dates = [
        date.fromisoformat(r["date_utc"])
        for r in flows
        if r["date_utc"] >= CUTOFF and r["estimated_etf_total_aum_btc"] is not None
    ]
    obs_aum = np.array(
        [
            float(r["estimated_etf_total_aum_btc"])
            for r in flows
            if r["date_utc"] >= CUTOFF and r["estimated_etf_total_aum_btc"] is not None
        ]
    )
    opening = obs_aum[0]
    remediated = json.loads((ROUND_14 / "remediated_ablation14.json").read_bytes())[
        "cells"
    ]

    def cell_series(cell):
        cdir = ROUND_14 / "runs" / cell
        manifest = json.loads((cdir / "backtest-manifest.json").read_bytes())
        t3 = json.loads((cdir / "table3-scorecard.json").read_bytes())["rows"]
        w = t3["row12_compliance_exit_cascade"]
        step = w["exit_cascade_window_days"]
        rows = w["v2_etf_redemption_vs_legacy"]["rows"]
        end_aum = float(manifest["headline_summary"]["terminal_median_etf_aum_btc"])
        x_aum = [origin, *s.days[step - 1 :: step], s.days[-1]]
        y_aum = np.r_[
            opening,
            opening - series(rows, "candidate_cumulative_outflow_btc"),
            end_aum,
        ]
        daily = list(
            csv.DictReader(
                (cdir / "hindcast-daily-summary.csv").read_text().splitlines()
            )
        )
        surv = remediated[cell]["estimands"]["hashrate_survival_exceedance"]
        return (
            x_aum,
            y_aum / 1e6,
            series(daily, "hc_hr_q50"),
            float(daily[-1]["hc_spot_q50"]),
            float(surv["all_disabled_mean"]),
            float(surv["all_enabled_mean"]),
        )

    base = cell_series("baseline-1024")
    miner = cell_series("miner-only-1024")
    etf = cell_series("etf-only-1024")
    both1k = cell_series("both-1024")
    both10k = cell_series("both-10000")

    a.plot(obs_dates, obs_aum / 1e6, color=INK, lw=1.6, label="Observed est. custody")
    a.plot(
        base[0],
        base[1],
        "--",
        color=GRAY,
        lw=1.45,
        label="v2.1.0 Baseline (1,024)",
    )
    a.plot(
        miner[0],
        miner[1],
        ":",
        color=PURPLE,
        lw=1.65,
        label="Miner band only (1,024)",
    )
    a.plot(
        etf[0],
        etf[1],
        "-.",
        color=TEAL,
        lw=1.55,
        label="ETF flow only (1,024)",
    )
    a.plot(
        both10k[0],
        both10k[1],
        "o-",
        color=RED,
        ms=3.2,
        lw=1.75,
        label="Repaired Both (10,000)",
    )
    a.set_ylabel("Spot ETF custody\n(million BTC)", size=8.4)
    a.set_ylim(-0.08, 1.52)
    a.set_yticks([0.0, 0.4, 0.8, 1.2])
    timeline(a, s)
    a.set_title(
        "A. Spot ETF custody across diagnostic r2 cells (2026-02-18 to 2026-12-06)",
        size=8.5,
        loc="left",
        weight="bold",
    )
    a.legend(
        loc="lower left",
        bbox_to_anchor=(0.0, 1.13),
        ncols=3,
        frameon=False,
        fontsize=7.2,
        handlelength=1.8,
        columnspacing=1.0,
    )
    end_pct = 100.0 * both10k[1][-1] / (opening / 1e6)
    a.text(
        date(2026, 6, 15),
        0.95,
        f"ETF-only & Both 10k retain {both10k[1][-1]:.3f}M BTC ({end_pct:.1f}%)",
        size=7.3,
        color=RED,
        weight="bold",
    )
    a.text(
        date(2026, 7, 10),
        0.30,
        "Baseline & Miner-only drain to 0.00%",
        size=7.3,
        color=GRAY,
    )

    b.plot(s.days, s.hr, color=INK, lw=1.05, alpha=0.55, label="Observed hashrate")
    b.axhline(
        s.cut["estimated_active_hashrate_ehs"],
        color=BLUE,
        ls="--",
        lw=1.0,
        alpha=0.75,
    )
    b.text(
        date(2026, 6, 15),
        1255,
        f"Feb 17 persistence ({s.cut['estimated_active_hashrate_ehs']:.0f} EH/s)",
        size=7.1,
        color=BLUE,
        va="center",
    )
    b.plot(s.days, base[2], "--", color=GRAY, lw=1.45)
    b.plot(s.days, miner[2], ":", color=PURPLE, lw=1.65)
    b.plot(s.days, etf[2], "-.", color=TEAL, lw=1.55)
    b.plot(s.days, both10k[2], "-", color=RED, lw=1.8)
    b.set_ylabel("Median active\nhashrate (EH/s)", size=8.4)
    b.set_ylim(-55, 1340)
    b.set_yticks([0, 400, 800, 1200])
    timeline(b, s)
    b.set_title(
        "B. Daily median active hashrate and full-coupling collapse timing",
        size=8.5,
        loc="left",
        weight="bold",
    )
    spot_lo = min(etf[3], both1k[3], both10k[3])
    spot_hi = max(etf[3], both1k[3], both10k[3])
    box_text = (
        f"Links off: fund repair cuts collapse {100 * base[4]:.1f}% → {100 * etf[4]:.1f}% ({100 * both10k[4]:.1f}% Both)\n"
        f"Links on vs. May 30 v2.1.0: Both −16–17 d, ETF −20 d, Miner +6 d\n"
        f"Terminal median spot (ETF/Both): ${spot_lo:,.0f}–${spot_hi:,.0f} vs. ${base[3]:,.0f} (v2.1.0)"
    )
    b.text(
        date(2026, 6, 15),
        365,
        box_text,
        size=6.55,
        color=INK,
        va="center",
        ha="left",
        linespacing=1.35,
        bbox={
            "boxstyle": "round,pad=0.34",
            "facecolor": PALE,
            "edgecolor": GRID,
            "lw": 0.8,
        },
    )
    for ax in (a, b):
        ax.tick_params(length=0, pad=4, labelsize=7.8)
    return fig


def holdout(s):
    """Round 14 untouched December 7–24, 2026 post-M3 holdout (10,000 unconditional paths per arm)."""
    h = json.loads((ROUND_14 / "holdout14.json").read_bytes())
    rc = json.loads((ROUND_14_CHECK / "recalc14.json").read_bytes())[
        "holdout_dec2026_audit"
    ]
    obs = h["observations"]
    base_d = h["forecasts"]["baseline"]["daily"]
    both_d = h["forecasts"]["both"]["daily"]
    scores = h["scores"]
    days = [date.fromisoformat(r["date"]) for r in obs]

    fig, axs = plt.subplots(
        2,
        2,
        figsize=(6.5, 4.9),
        layout="constrained",
        gridspec_kw={"width_ratios": [0.95, 1.15], "height_ratios": [1.02, 1.08]},
    )
    a, b, c, d = axs[0, 0], axs[0, 1], axs[1, 0], axs[1, 1]
    for ax in (a, b, c):
        ax.grid(axis="y", color=GRID, lw=0.6)
    d.grid(axis="x", color=GRID, lw=0.6)

    xticks = [date(2026, 12, day) for day in (7, 12, 17, 22)]
    xlabels = ["Dec 7", "12", "17", "22"]

    # Panel A: Spot BTC close (thousand USD)
    a.plot(
        days,
        [r["spot_usd"] / 1e3 for r in obs],
        "o-",
        color=INK,
        ms=2.6,
        lw=1.4,
        label="Observed",
    )
    a.axhline(
        scores["spot_usd"]["persistence_value"] / 1e3,
        color=BLUE,
        ls="--",
        lw=1.2,
        label="Persistence",
    )
    a.plot(
        days,
        [r["spot_usd"] / 1e3 for r in base_d],
        ":",
        color=GRAY,
        lw=1.55,
        label="v2.1.0 Base",
    )
    a.plot(
        days,
        [r["spot_usd"] / 1e3 for r in both_d],
        "-",
        color=RED,
        lw=1.75,
        label="Repaired Both",
    )
    a.set_title("A. Daily BTC spot close ($k)", size=8.3, loc="left", weight="bold")
    a.set_ylim(43.2, 53.8)
    a.set_yticks([44, 48, 52])
    a.set_xticks(xticks, xlabels)
    a.legend(
        loc="upper left",
        ncols=2,
        frameon=False,
        fontsize=6.7,
        handlelength=1.4,
        columnspacing=0.7,
        handletextpad=0.35,
    )

    # Panel B: Active hashrate (EH/s)
    b.plot(
        days,
        [r["hashrate_ehs"] for r in obs],
        "o-",
        color=INK,
        ms=2.6,
        lw=1.4,
    )
    b.axhline(
        scores["hashrate_ehs"]["persistence_value"],
        color=BLUE,
        ls="--",
        lw=1.2,
    )
    b.plot(days, [r["hashrate_ehs"] for r in base_d], ":", color=GRAY, lw=1.55)
    b.plot(days, [r["hashrate_ehs"] for r in both_d], "-", color=RED, lw=1.75)
    b.set_title("B. Active hashrate (EH/s)", size=8.3, loc="left", weight="bold")
    b.set_ylim(-60, 1220)
    b.set_yticks([0, 400, 800, 1200])
    b.set_xticks(xticks, xlabels)

    # Panel C: 14-session cumulative Spot ETF flow (thousand BTC)
    idx_open = [i for i, r in enumerate(obs) if r["etf_cumulative_btc"] is not None]
    open_days = [days[i] for i in idx_open]
    c.plot(
        open_days,
        [obs[i]["etf_cumulative_btc"] / 1e3 for i in idx_open],
        "o-",
        color=INK,
        ms=2.6,
        lw=1.4,
    )
    c.axhline(0.0, color=BLUE, ls="--", lw=1.2)
    c.plot(
        open_days,
        [base_d[i]["etf_cumulative_btc"] / 1e3 for i in idx_open],
        ":",
        color=GRAY,
        lw=1.55,
    )
    c.plot(
        open_days,
        [both_d[i]["etf_cumulative_btc"] / 1e3 for i in idx_open],
        "s-",
        color=RED,
        ms=2.5,
        lw=1.7,
    )
    c.set_title(
        "C. 14-session cum. ETF flow (k BTC)", size=8.3, loc="left", weight="bold"
    )
    c.set_ylim(-55, 23)
    c.set_yticks([-40, -20, 0, 20])
    c.set_xticks(xticks, xlabels)

    # Panel D: RMSE ratio relative to Persistence across all 4 channels
    ch_specs = [
        ("spot_usd", "Spot USD\n(n=18)"),
        ("etf_cumulative_btc", "ETF cum.\n(n=14)"),
        ("hashrate_ehs", "Hashrate\n(n=18)"),
        ("first_epoch_duration_seconds", "1st epoch*\n(n=1)"),
    ]
    ys = np.arange(len(ch_specs))[::-1]
    d.axvline(1.0, color=BLUE, ls="--", lw=1.15, zorder=2)
    cap_x = 4.25
    for y, (ck, _) in zip(ys, ch_specs, strict=True):
        sc = scores[ck]
        pers = sc["rmse"]["persistence"]
        r_both = sc["rmse"]["both"] / pers
        r_base = sc["rmse"]["baseline"] / pers
        r_base_plot = min(r_base, cap_x)
        d.plot([r_both, r_base_plot], [y, y], color=GRID, lw=1.5, zorder=1)
        d.plot(
            r_base_plot,
            y,
            ">" if r_base > cap_x else "o",
            color=GRAY,
            ms=4.8,
            zorder=3,
            label="Baseline" if ck == "spot_usd" else None,
        )
        d.plot(
            r_both,
            y,
            "s",
            color=RED,
            ms=5.2,
            zorder=5,
            label="Both med" if ck == "spot_usd" else None,
        )
        p_val = sc["both_vs_persistence"]["paired_bootstrap_p"]
        if ck == "spot_usd":
            r_mean = rc["channels"]["spot_usd"]["rmse_mean_trajectory"]["both"] / pers
            d.plot(
                r_mean,
                y + 0.18,
                "D",
                color=PURPLE,
                ms=4.1,
                zorder=6,
                label="Both mean",
            )
            txt = f"{r_both:.3f}× ({r_mean:.3f}× mean, p={p_val:.2f})"
            d.text(
                r_base_plot + 0.08,
                y - 0.16,
                txt,
                size=6.5,
                color=INK,
                va="center",
                ha="left",
            )
        elif ck == "etf_cumulative_btc":
            txt = f"{r_both:.2f}× (p={p_val:.2f})"
            d.text(
                r_base_plot + 0.08,
                y,
                txt,
                size=6.5,
                color=INK,
                va="center",
                ha="left",
            )
        elif ck == "hashrate_ehs":
            txt = f"{r_both:.2f}× (base {r_base:.2f}×, p={p_val:.2f})"
            d.text(
                r_both - 0.08,
                y + 0.22,
                txt,
                size=6.5,
                color=INK,
                va="center",
                ha="right",
            )
        else:
            txt = f"{r_both:.2f}× (base {r_base:.2f}×)"
            d.text(
                r_both - 0.08,
                y + 0.22,
                txt,
                size=6.5,
                color=INK,
                va="center",
                ha="right",
            )

    d.set_yticks(ys, [lbl for _, lbl in ch_specs])
    d.set_ylim(-0.55, 3.68)
    d.set_xlim(0.55, 4.55)
    d.set_xticks([1.0, 2.0, 3.0, 4.0], ["1×", "2×", "3×", "4×"])
    d.set_title("D. Holdout RMSE ÷ persistence", size=8.3, loc="left", weight="bold")
    c_base = (
        100.0 * h["forecasts"]["baseline"]["first_completed_paths"] / h["paths_per_arm"]
    )
    c_both = (
        100.0 * h["forecasts"]["both"]["first_completed_paths"] / h["paths_per_arm"]
    )
    d.set_xlabel(
        f"RMSE ÷ Dec 6 persistence (<1× beats rule)\n"
        f"*Epoch complete: {c_base:.1f}% base vs. {c_both:.1f}% Both.",
        size=6.8,
        linespacing=1.25,
    )
    d.legend(
        loc="upper right",
        ncols=3,
        frameon=False,
        fontsize=6.3,
        handlelength=1.1,
        columnspacing=0.55,
        handletextpad=0.25,
    )
    for ax in (a, b, c, d):
        ax.tick_params(length=0, pad=3.5, labelsize=7.5)
    return fig


def scorecard(s):
    """Paper-sized Table 3 scorecard comparison without the CLI 'Figure 2' title."""
    r9 = s.rows["row9_binned_difficulty_curve"]["three_way_comparison"]
    exc_specs = [
        ("R1 Spot", s.rows["row1_spot_btc"]["v2_spot_btc_close_usd"]["scores"]),
        (
            "R2 Hash",
            s.rows["row2_hashrate_and_difficulty"]["v2_daily_active_hashrate_ehs"][
                "scores"
            ],
        ),
        (
            "R2 Diff",
            s.rows["row2_hashrate_and_difficulty"]["v2_daily_difficulty_close"][
                "scores"
            ],
        ),
        (
            "R3 Epoch",
            s.rows["row3_epoch_duration"]["v2_epoch_duration_seconds"]["scores"],
        ),
        (
            "R4 Fee%",
            s.rows["row4_fee_and_feerate"]["v2_inscription_fee_share"]["scores"],
        ),
        (
            "R5 AI Spd",
            s.rows["row5_ai_equity_spread"]["v2_equity_spread_log_return"]["scores"],
        ),
        (
            "R6 ETF",
            s.rows["row6_spot_etf_redemption"]["v2_positive_part_redemption_btc"][
                "scores"
            ],
        ),
        (
            "R7 Basis",
            s.rows["row7_cme_basis_and_unwind"]["v2_cme_annualized_basis_pct"][
                "scores"
            ],
        ),
    ]
    fig, (a, b) = plt.subplots(
        2,
        1,
        figsize=(6.5, 4.55),
        layout="constrained",
        gridspec_kw={"height_ratios": [0.92, 1.08]},
    )
    # Panel A: Row 9 RMSE bars
    x_a = np.array([0.0, 1.0])
    bw = 0.24
    v1_vals = [r9["legacy_equal_bin_rmse"], r9["legacy_realized_weighted_rmse"]]
    v2_vals = [r9["v2_equal_bin_rmse"], r9["v2_realized_weighted_rmse"]]
    a.bar(
        x_a - bw / 2 - 0.02, v1_vals, width=bw, color="#d55e00", label="v1.2.0 baseline"
    )
    a.bar(
        x_a + bw / 2 + 0.02, v2_vals, width=bw, color="#0072b2", label="v2.0 / q50 exc."
    )
    for xi, v1, v2 in zip(x_a, v1_vals, v2_vals, strict=True):
        a.text(
            xi - bw / 2 - 0.02,
            v1 + 0.012,
            f"{v1:.4f}",
            ha="center",
            va="bottom",
            size=7.6,
            color=INK,
        )
        a.text(
            xi + bw / 2 + 0.02,
            v2 + 0.012,
            f"{v2:.4f}",
            ha="center",
            va="bottom",
            size=7.6,
            color=INK,
        )
    a.set_xticks(x_a, ["R9 Eq-Bin RMSE", "R9 Wt RMSE"])
    a.set_xlim(-0.55, 1.55)
    a.set_ylim(0, 0.43)
    a.set_yticks([0.0, 0.1, 0.2, 0.3, 0.4], ["0.00", "0.10", "0.20", "0.30", "0.40"])
    a.set_ylabel("RMSE (d_t / d_0)", size=8.0)
    a.set_title(
        "Panel A: Row 9 Three-Way Binned Difficulty-Ratio RMSE (lower is better)",
        size=8.3,
        loc="left",
        weight="bold",
    )
    a.grid(axis="y", color=GRID, lw=0.6)
    a.tick_params(length=0, pad=4, labelsize=7.8)

    # Panel B: v2.0 empirical strict exceedance vs nominal targets
    x_b = np.arange(len(exc_specs), dtype=float)
    for target in (0.95, 0.50, 0.05):
        b.axhline(target, color="#009e73", lw=1.1, ls="--", zorder=1)
    b.plot(
        [],
        [],
        color="#009e73",
        lw=1.2,
        ls="--",
        label="Nominal targets (0.95, 0.50, 0.05)",
    )
    q_styles = [
        ("exceedance_q05", -0.18, "#56b4e9", "q05 exc. (target 0.95)"),
        ("exceedance_q50", 0.0, "#0072b2", None),
        ("exceedance_q95", 0.18, "#e69f00", "q95 exc. (target 0.05)"),
    ]
    for key_q, off, col, lbl in q_styles:
        ys_q = [sc[key_q] for _, sc in exc_specs]
        b.plot(
            x_b + off,
            ys_q,
            "o",
            ms=5.8,
            mfc=col,
            mec=INK,
            mew=0.6,
            zorder=4,
            label=lbl,
        )
    b.set_xticks(x_b, [lbl for lbl, _ in exc_specs])
    b.set_xlim(-0.55, len(exc_specs) - 0.45)
    b.set_ylim(-0.06, 1.07)
    b.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0], ["0.00", "0.25", "0.50", "0.75", "1.00"])
    b.set_ylabel("Exceedance rate", size=8.0)
    b.set_title(
        "Panel B: v2.0 Empirical Exceedance P(realized > q) vs. Nominal Targets",
        size=8.3,
        loc="left",
        weight="bold",
    )
    b.grid(axis="y", color=GRID, lw=0.6)
    b.tick_params(length=0, pad=4, labelsize=7.5)

    handles_a, labels_a = a.get_legend_handles_labels()
    handles_b, labels_b = b.get_legend_handles_labels()
    fig.legend(
        [*handles_a, *handles_b],
        [*labels_a, *labels_b],
        loc="outside lower center",
        ncols=3,
        frameon=False,
        fontsize=7.3,
        columnspacing=1.1,
        handlelength=1.6,
    )
    return fig


PLOTS = [
    overview,
    literature,
    model,
    epochs,
    fleets,
    pools,
    fees,
    cascade,
    coverage,
    evaluation,
    benchmarks,
    price,
    network,
    bins,
    funds,
    attribution,
    warnings,
    limits,
    findings,
    forecasts,
    risk,
    adjustment,
    year,
    families,
    reach,
    causes,
    others,
    strategies,
    chance,
    crude,
    settings,
    designs,
    swingnets,
    matrix,
    leading,
    bubble,
    rhythm,
    classic,
    worth,
    joint,
    skill,
    storm,
    survivors,
    stormnet,
    atlas,
    blockchain,
    growth,
    danger,
    rules,
    learning,
    textnets,
    honesty,
    century,
    tennets,
    sharealarm,
    rebuilt,
    tops,
    macro,
    regimes,
    simrepair,
    holdout,
]


EXTRA_PLOTS = [
    ("study-28-headline", headline),
    ("study-123-scorecard", scorecard),
]


def all_plots():
    """Return every (file_stem, plot_fn) pair rendered by this module."""
    return [
        *((f"study-{i:02}-{plot.__name__}", plot) for i, plot in enumerate(PLOTS, 1)),
        *EXTRA_PLOTS,
    ]


def render(folder, output):
    mpl.rcdefaults()
    mpl.rcParams.update(
        {
            "font.size": 9,
            "font.family": "DejaVu Sans",
            "axes.labelcolor": INK,
            "text.color": INK,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.edgecolor": GRAY,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.axisbelow": True,
            "pdf.fonttype": 42,
            "path.simplify": False,
        }
    )
    study = Study(folder)
    output.mkdir(parents=True, exist_ok=True)
    for name, plot in all_plots():
        fig = plot(study)
        mpl.rcParams["svg.hashsalt"] = name
        for ext, metadata in [("pdf", {"CreationDate": None}), ("svg", {"Date": None})]:
            path = output / f"{name}.{ext}"
            fig.savefig(path, metadata=metadata)
            if ext == "svg":
                # Matplotlib wraps path commands with a space before the newline.
                path.write_bytes(path.read_bytes().replace(b" \n", b"\n"))
        plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle", type=Path, default=PAPER / "inputs")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    render(args.bundle, args.output)
