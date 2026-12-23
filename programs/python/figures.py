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


PLOTS = [overview, literature, model, epochs, fleets]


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
            "svg.hashsalt": "powsec-figures",
            "path.simplify": False,
        }
    )
    study = Study(folder)
    output.mkdir(parents=True, exist_ok=True)
    for i, plot in enumerate(PLOTS, 1):
        fig = plot(study)
        name = f"study-{i:02}-{plot.__name__}"
        for ext, metadata in [("pdf", {"CreationDate": None}), ("svg", {"Date": None})]:
            fig.savefig(output / f"{name}.{ext}", metadata=metadata)
        plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle", type=Path, default=PAPER / "inputs")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    render(args.bundle, args.output)
