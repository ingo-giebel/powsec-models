"""Render disposable, vector-only views of the frozen study. No simulation or fitting."""

import argparse
import csv
import hashlib
import json
from datetime import date
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "paper/figures"
INK = "#163045"
BLUE = "#0069a6"
RED = "#b64613"
TEAL = "#007564"
PALE = "#e8f3f8"
GRAY = "#496174"
GRID = "#cedce4"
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


def data(name, key):
    return json.loads((ROOT / "data" / f"{name}-2026.json").read_bytes())[key]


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
        "table3-scorecard.json",
    ]:
        raw = (folder / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != hashes[name]:
            raise ValueError(f"Checksum mismatch: {name}")
        out[name] = (
            json.loads(raw)["rows"]
            if name.endswith(".json")
            else list(csv.DictReader(raw.decode().splitlines()))
        )
    return out


class Study:
    def __init__(self, folder):
        files = sealed(folder)
        self.rows = files["table3-scorecard.json"]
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
    note(a, s.days[i], 100 * s.hp[i] / base, "Jul 22   Lowest hashrate", -22, -52)
    timeline(a, s)
    key(a)
    return fig


def literature(s):
    fig, a = panel(2.9, "Literature review  /  schematic")
    for i, (number, title) in enumerate(
        [
            ("2,635", "Records found"),
            ("2,628", "Unique works"),
            ("1,161", "Studies included"),
        ]
    ):
        x = 1 + i * 34
        box(a, x, 65, 29, 21, number, title)
        if i < 2:
            arrow(a, x + 30, 75, x + 33, 75)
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
    fig, a = panel(3.05, "Model  /  schematic  •  selected feedbacks")
    box(a, 1, 67, 27, 19, "External driver", "BTC and equity shocks")
    box(a, 36, 67, 27, 19, "5   Liquidity", "Sales move price", RED)
    box(a, 71, 67, 28, 19, "2   Miners", "Power use and sales")
    arrow(a, 29, 77, 35, 77)
    arrow(a, 64, 80, 70, 80)
    arrow(a, 70, 72, 64, 72)
    box(a, 71, 8, 28, 21, "1   Block production", "Time and difficulty")
    box(a, 36, 8, 27, 21, "4   Fees", "Queue and revenue")
    box(a, 1, 8, 27, 21, "3   Pools", "Control and signaling")
    arrow(a, 80, 65, 80, 31)
    arrow(a, 91, 31, 91, 65)
    a.text(75, 48, "Hashrate", ha="right", va="center")
    a.text(92, 48, "Cost per\nblock", va="center", size=8)
    arrow(a, 70, 19, 64, 19)
    arrow(a, 29, 19, 35, 19)
    a.plot([50, 50, 73], [29, 56, 56], color=GRAY, lw=1.2)
    arrow(a, 73, 56, 73, 65)
    a.text(51, 58, "Fee income", size=8)
    a.plot([76, 76, 15], [67, 39, 39], color=GRAY, lw=1.2)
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
        (b, delta, 0, TEAL, "Next change (%)"),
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
    a.set_ylabel("Thousand USD per BTC")
    a.set_ylim(37, 94)
    note(a, s.days[i], s.spot[i] / 1000, "Dec 5   $43,023", -45, -7, BLUE)
    timeline(a, s)
    a.plot([], [], ls="--", color=GRAY, label="Marginal break-even at Dec 5 conditions")
    key(a)
    return fig


def pools(s):
    pools = [
        r
        for r in data("mining-pools-and-bip110-2023", "daily_pool_snapshots")
        if r["date_utc"] > CUTOFF
    ]
    fig, (a, b) = chart(3.2, 2, sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    lo = series(pools, "hhi_entity_lower_bound")
    hi = series(pools, "hhi_entity_upper_bound")
    a.fill_between(s.days, lo, hi, color="#c5dfea")
    a.plot(s.days, hi, color=BLUE, lw=1, label="Upper bound")
    a.plot(s.days, lo, color=INK, lw=0.85, ls="--", label="Lower bound")
    a.set_ylabel("Entity concentration\n(sum of squared shares)")
    key(a)
    counts = series(pools, "entity_nakamoto_coefficient_51")
    b.step(s.days, counts, color=TEAL, lw=1, where="mid")
    b.set_yticks([2, 3])
    b.set_ylim(1.7, 3.3)
    b.set_ylabel("Entities for\n51% of blocks")
    timeline(b, s)
    return fig


def fees(s):
    fig, a = chart(2.6)
    # Fixed illustration only: February scenario, engine4_fee_thermostat.
    x = np.linspace(0, 4, 201)
    y = 1 + 8 * x**1.35
    a.plot(x, y, color=TEAL, lw=2)
    for i in [0, 1, 2, 3, 4]:
        a.scatter(i, y[i * 50], color=TEAL)
        a.annotate(
            f"{y[i * 50]:.1f}",
            (i, y[i * 50]),
            xytext=(-9, 8),
            ha="right",
            textcoords="offset points",
        )
    a.set_ylim(0, 60)
    a.set_xlim(-0.3, 4.1)
    a.set_xticks(range(5))
    a.set_ylabel("Next fee (satoshis per virtual byte)")
    a.set_xlabel("Closing backlog (usable blocks)")
    a.text(
        0.03,
        0.93,
        "SCHEMATIC   /   Calibrated fee rule",
        transform=a.transAxes,
        weight="bold",
        color=GRAY,
        va="top",
    )
    a.text(0.03, 0.77, "Fee = 1 + 8 × backlog¹·³⁵", transform=a.transAxes)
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
    fig, a = panel(2.85, "Evaluation  /  schematic")
    for i, (name, method, question, limit) in enumerate(
        [
            (
                "1   Frozen baseline",
                "February grids · v1.2.0",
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
        ]
    ):
        y = 62 - i * 29
        box(a, 1, y, 39, 23, name, method)
        arrow(a, 41, y + 11, 45, y + 11)
        box(a, 46, y, 53, 23, question, limit, TEAL)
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
    result = [
        row(
            "R1   Price · last close",
            rmse("row1_spot_btc", "v2_spot_btc_close_usd"),
            s.spot,
            s.start,
        ),
        row(
            "R2a   Hashrate · initial fleet",
            rmse("row2_hashrate_and_difficulty", "v2_daily_active_hashrate_ehs"),
            s.hr,
            s.cut["estimated_active_hashrate_ehs"],
        ),
        row(
            "R2b   Difficulty · last value",
            rmse("row2_hashrate_and_difficulty", "v2_daily_difficulty_close"),
            s.diff,
            s.cut["difficulty_close"],
        ),
        row(
            "R3   Epoch length · target",
            rmse("row3_epoch_duration", "v2_epoch_duration_seconds"),
            durations,
            TARGET,
        ),
        row(
            "R5   Mining equity spread · zero",
            rmse("row5_ai_equity_spread", "v2_equity_spread_log_return"),
            spread,
        ),
        row(
            "R6   Positive fund outflow · zero",
            rmse("row6_spot_etf_redemption", "v2_positive_part_redemption_btc"),
            np.maximum(-flow, 0),
        ),
        row(
            "R6   Net fund outflow · zero",
            rmse("row6_spot_etf_redemption", "v2_signed_net_outflow_btc"),
            -flow,
        ),
        row(
            "R7a   Futures basis · last value",
            rmse("row7_cme_basis_and_unwind", "v2_cme_annualized_basis_pct"),
            *sessions(funds, "cme_annualized_basis_pct"),
        ),
        row(
            "R8a   Strategy premium · last value",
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
        ("unchanged", 1),
        ("prior year", trailing),
        ("Feb 19*", s.diff[1] / s.diff[0]),
    ]:
        for weight, metric, w in [
            ("Equal bins", "equal_bin_rmse", None),
            ("Day weights", "reference_weighted_rmse", series(bins, "reference_count")),
        ]:
            result.append(
                row(
                    f"R9   {weight} · {name}",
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
    a.set_xlabel("Model error / simple error  ·  log scale")
    a.text(0.45, -1, "Model lower", size=8, weight="bold", color=TEAL)
    a.text(1.25, -1, "Simple benchmark lower", size=8, weight="bold", color=RED)
    for i, (_, ratio) in enumerate(rows):
        if i % 2 == 0:
            a.axhspan(i - 0.48, i + 0.48, color=PALE, zorder=-2)
        color = RED if ratio > 1 else TEAL
        a.plot([1, ratio], [i, i], color=color, lw=1.6)
        a.plot(ratio, i, "o" if ratio > 1 else "D", color=color, ms=5)
        a.text(
            1.02,
            i,
            f"{ratio:.3f}×",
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


def bins(s):
    fig, a = chart(3.2)
    curve = s.rows["row9_binned_difficulty_curve"]
    v2 = curve["v2_hindcast_vs_realized"]["matched_bins"]
    old = curve["legacy_v1_vs_realized"]["matched_bins"]
    x = np.arange(len(v2))
    a.axhline(1, color=GRAY, lw=1.2, ls=":", label="Unchanged")
    baseline = (
        np.mean(
            series(
                [r for r in s.chain if r["date_utc"] <= CUTOFF][-365:],
                "difficulty_close",
            )
        )
        / s.cut["difficulty_close"]
    )
    a.axhline(baseline, color=TEAL, ls="--", lw=1, label="Prior year")
    for rows, field, name, color, mark, offset in [
        (old, "candidate_mean", "v1.2.0", GRAY, "s", 0),
        (v2, "candidate_mean", "v2", RED, "^", 0.09),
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
    key(a, 5)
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
    fig, (a, b) = chart(2.95, 1, ncols=2, sharey=True)
    for ax, metric, unit, scale in [
        (a, "max_log_price_drawdown", "Maximum price drawdown\n(log points)", 1),
        (
            b,
            "min_active_hashrate_fraction",
            "Minimum active hashrate\n(percentage points)",
            100,
        ),
    ]:
        rows = [
            r
            for r in s.shapley
            if r["record_type"] == "main_effect" and r["estimand"] == metric
        ]
        ax.grid(False)
        ax.axvline(0, color=INK, lw=0.9)
        for i, r in enumerate(rows):
            v = float(r["shapley_mean"]) * scale
            if i % 2 == 0:
                ax.axhspan(i - 0.45, i + 0.45, color=PALE, zorder=-2)
            ax.barh(i, v, color=BLUE if v >= 0 else RED, height=0.36)
            ax.text(
                0.95 if ax == a else 0.05,
                i,
                f"{v:+.6f}" if ax == a else f"{v:+.3f}" if v else "0",
                transform=ax.get_yaxis_transform(),
                ha="right" if ax == a else "left",
                va="center",
                size=8.5,
                color="white" if i == 4 else INK,
                weight="bold",
            )
        ax.set_xlabel(unit)
        ax.set_ylim(4.5, -0.5)
    a.set_xlim(-0.04, 1.22)
    b.set_xlim(-6, 0.55)
    a.set_yticks(
        range(5),
        [
            "1   Difficulty",
            "2   Equity link",
            "3   Pool routing",
            "4   Fees",
            "5   Liquidity",
        ],
    )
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


def findings(s):
    fig, a = panel(
        3.8, "Observations and implications  /  February 18 – December 6, 2026"
    )
    for i, (left, right) in enumerate(
        [
            (
                f"Price fell {100 * (1 - s.spot.min() / s.spot.max()):.1f}% from peak to low.",
                f"Difficulty ended {100 * (s.diff[-1] / s.cut['difficulty_close'] - 1):.1f}% above its starting level. It did not track the sell-off.",
            ),
            (
                "All four fleets fell below marginal break-even on December 5.",
                f"The network still ran at an estimated {s.hr[s.spot.argmin()]:.0f} EH/s. A cost threshold is not a price floor.",
            ),
            (
                "Fund flows moved with price in the same session.",
                "The association weakened in the next session. Timing matters.",
            ),
            (
                "The model depleted the funds almost completely.",
                "The simulated collapse depended on selling without offsetting inflows.",
            ),
            (
                "Slow blocks flagged all nine downward difficulty changes.",
                "The alerts concerned mining conditions, not the next Bitcoin price.",
            ),
        ]
    ):
        y = 72 - i * 17
        box(a, 1, y, 98, 15, f"{i + 1}   {left}", right, color=TEAL if i != 3 else RED)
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
    for i, plot in enumerate(PLOTS, 1):
        fig = plot(study)
        name = f"study-{i:02}-{plot.__name__}"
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
