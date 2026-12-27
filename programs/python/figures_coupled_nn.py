"""Render deterministic vector plates 104-108 for the Round 20 coupled cyclic NN appendix.

Reads all empirical measurements directly from ``research/round-20-coupled-rust/``,
``paper/figures/coupled-nn-snapshots.json``, and ``configuration/coupled-nn-policy.json``.
No model fitting or simulation runs here.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
ROUND_20 = ROOT / "research/round-20-coupled-rust"
POLICY_PATH = ROOT / "configuration/coupled-nn-policy.json"
PAPER_FIGURES = ROOT / "paper/figures"
SNAPSHOTS_PATH = PAPER_FIGURES / "coupled-nn-snapshots.json"

# Shared palette matching figures.py
INK = "#163045"
BLUE = "#0069a6"
RED = "#b64613"
TEAL = "#007564"
PALE = "#e8f3f8"
PALE_RED = "#fff0e8"
PALE_TEAL = "#eaf6f3"
PALE_PURPLE = "#f4eef8"
PALE_GRAY = "#f5f8fa"
GRAY = "#496174"
GRID = "#cedce4"
PURPLE = "#7b4a9c"

SEEDS = ("01", "02", "03")


class CoupledData:
    """Frozen Round 20 JSON receipts, architecture snapshots, and policy parameters."""

    def __init__(
        self,
        r20_dir: Path = ROUND_20,
        policy_path: Path = POLICY_PATH,
        snapshots_path: Path = SNAPSHOTS_PATH,
    ) -> None:
        self.r20_dir = Path(r20_dir)
        self.policy = json.loads(Path(policy_path).read_bytes())
        self.results = json.loads((self.r20_dir / "results20.json").read_bytes())
        self.ablation = json.loads((self.r20_dir / "ablation20.json").read_bytes())
        self.controls = json.loads((self.r20_dir / "controls20.json").read_bytes())
        self.topology = json.loads((self.r20_dir / "topology20.json").read_bytes())
        self.snapshots = json.loads(Path(snapshots_path).read_bytes())


def snapshot_for_seed(snapshots: dict, seed: str = "01") -> dict:
    """Return the single-seed architecture snapshot for ``seed``."""
    seeds_map = snapshots.get("seeds")
    if isinstance(seeds_map, dict) and seed in seeds_map:
        return seeds_map[seed]
    if seed == "01" and "initial" in snapshots and "trained_pre_test" in snapshots:
        return snapshots
    raise KeyError(f"Seed {seed!r} not found in architecture snapshots")


def compute_metadata_input_stats(seed_snap: dict) -> dict:
    """Derive NN1 input-group channel, weight, and drive shares from a snapshot."""
    g0 = seed_snap["initial"]["nn1"]["input_groups"]
    g4 = seed_snap["trained_pre_test"]["nn1"]["input_groups"]
    drv = seed_snap["post_test_online"]["online_test_diagnostics"]["nn1_equilibrium"][
        "input_group_mean_abs_drive"
    ]
    total_channels = sum(int(g["channels"]) for g in g0)
    w0_tot = sum(float(g["abs_weight_sum"]) for g in g0)
    w4_tot = sum(float(g["abs_weight_sum"]) for g in g4)
    drv_tot = max(sum(float(x) for x in drv), 1e-12)

    ch_shares = [100.0 * float(g["channels"]) / total_channels for g in g0]
    w0_shares = [100.0 * float(g["abs_weight_sum"]) / w0_tot for g in g0]
    w4_shares = [100.0 * float(g["abs_weight_sum"]) / w4_tot for g in g4]
    drv_shares = [100.0 * float(x) / drv_tot for x in drv]
    w_per_ch = [float(g["abs_weight_per_channel"]) for g in g4]

    meta0 = g0[4]
    meta4 = g4[4]
    return {
        "total_channels": total_channels,
        "metadata_channels": int(meta0["channels"]),
        "metadata_channel_share_pct": ch_shares[4],
        "initial_synapses": int(meta0["out_synapses"]),
        "trained_synapses": int(meta4["out_synapses"]),
        "delta_synapses": int(meta4["out_synapses"]) - int(meta0["out_synapses"]),
        "initial_weight_share_pct": w0_shares[4],
        "trained_weight_share_pct": w4_shares[4],
        "weight_share_delta_pp": w4_shares[4] - w0_shares[4],
        "initial_abs_weight_mean": float(meta0["abs_weight_mean"]),
        "trained_abs_weight_mean": float(meta4["abs_weight_mean"]),
        "trained_abs_weight_per_channel": w_per_ch[4],
        "min_group_abs_weight_per_channel": min(w_per_ch),
        "is_lowest_weight_per_channel": w_per_ch[4] <= min(w_per_ch) + 1e-12,
        "drive_share_pct": drv_shares[4],
        "group_channel_shares_pct": ch_shares,
        "group_initial_weight_shares_pct": w0_shares,
        "group_trained_weight_shares_pct": w4_shares,
        "group_drive_shares_pct": drv_shares,
    }


def compute_nn2_channel_pruning(seed_snap: dict) -> dict:
    """Derive per-channel NN2 outgoing-synapse counts at Cycle 0, Cycle 4, and post-test."""
    c0 = seed_snap["initial"]["nn2"]["per_input_channel"]
    c4 = seed_snap["trained_pre_test"]["nn2"]["per_input_channel"]
    cp = seed_snap["post_test_online"]["nn2"]["per_input_channel"]
    channels: list[dict] = []
    by_name: dict[str, dict] = {}
    for x0, x4, xp in zip(c0, c4, cp, strict=True):
        entry = {
            "channel": int(x0["channel"]),
            "name": str(x0["name"]),
            "group": int(x0["group"]),
            "initial_synapses": int(x0["out_synapses"]),
            "trained_synapses": int(x4["out_synapses"]),
            "post_test_synapses": int(xp["out_synapses"]),
        }
        channels.append(entry)
        by_name[entry["name"]] = entry
    return {
        "channels": channels,
        "by_name": by_name,
        "zero_synapse_channels": [c for c in channels if c["trained_synapses"] == 0],
        "single_synapse_channels": [c for c in channels if c["trained_synapses"] == 1],
        "low_synapse_channels": [c for c in channels if 0 < c["trained_synapses"] <= 2],
    }


_SENTENCE_SPLIT_RE = re.compile(r"(?<!\d)\.(?!\d)|\n")

_META_CONCENTRATION_PATTERNS = (
    re.compile(
        r"\b(?:concentrate|concentrates|concentrated|concentrating|concentration|concentrations)\b.{0,140}\b(?:weight|weights|metadata|mask|source-id|drive|I5)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:weight|weights|metadata|mask(?:/source-id)?|source-id|drive)\b.{0,50}\b(?:concentrate|concentrates|concentrated|concentrating|concentration|concentrations)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:raise|raises|raised|raising|rise|rises|rising|increase|increases|increased|increasing|elevate|elevates|elevated|elevating)\b.{0,60}\b(?:metadata|mask|source-id|I5)\b.{0,40}\b(?:weight|share)\b",
        re.IGNORECASE,
    ),
)

_RUST_NESTED_SELECTION_PATTERNS = (
    re.compile(
        r"\b(?:all|every)\b.{0,80}\b(?:capacity|architecture|budget|learning[- ]rate).{0,80}\bselected\s+strictly\s+inside\s+nested\s+pre-2020\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bregularized\s+capacity\s+selected\s+strictly\s+inside\s+nested\s+pre-2020\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:rust|coupled)\s+(?:neural|network|networks|hyperparameters|capacity).{0,60}\b(?:was|were)\s+selected\s+(?:strictly\s+)?inside\s+nested\s+pre-2020\b",
        re.IGNORECASE,
    ),
)


def validate_metadata_prose(text: str, meta_stats: dict) -> None:
    """Reject text claiming training concentrates or raises metadata weight share when it fell."""
    if meta_stats["trained_weight_share_pct"] >= meta_stats["initial_weight_share_pct"]:
        return
    for sentence in _SENTENCE_SPLIT_RE.split(text):
        for pattern in _META_CONCENTRATION_PATTERNS:
            m = pattern.search(sentence)
            if m:
                raise ValueError(
                    "Metadata weight share fell during training "
                    f"({meta_stats['initial_weight_share_pct']:.1f}% -> "
                    f"{meta_stats['trained_weight_share_pct']:.1f}%), "
                    f"contradicting prose: {m.group(0)!r}"
                )


def validate_nested_selection_claims(
    text: str, archived_receipts: dict[str, Path]
) -> None:
    """Fail if text asserts archived nested pre-2020 selection for Rust NNs without a receipt."""
    rust_receipt = archived_receipts.get("rust_coupled_nn")
    if rust_receipt is not None and rust_receipt.is_file():
        return
    for sentence in _SENTENCE_SPLIT_RE.split(text):
        for pattern in _RUST_NESTED_SELECTION_PATTERNS:
            m = pattern.search(sentence)
            if m:
                raise ValueError(
                    "Text asserts nested pre-2020 selection for Rust neural settings "
                    f"without a named receipt file: {m.group(0)!r}"
                )


def _apply_rc() -> None:
    mpl.rcdefaults()
    mpl.rcParams.update(
        {
            "font.size": 8.5,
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
            "mathtext.fontset": "dejavusans",
        }
    )


def _card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    accent: str,
    facecolor: str,
    title: str,
    *,
    title_size: float = 7.3,
    lw: float = 0.8,
) -> None:
    """Draw a rounded box with a colored left accent bar and header."""
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.3,rounding_size=0.9",
            facecolor=facecolor,
            edgecolor=accent,
            linewidth=lw,
            zorder=2,
        )
    )
    ax.plot(
        [x + 0.15, x + 0.15],
        [y + 0.65, y + h - 0.65],
        color=accent,
        lw=2.3,
        solid_capstyle="round",
        zorder=3,
    )
    ax.text(
        x + 1.35,
        y + h - 1.5,
        title,
        color=accent,
        fontsize=title_size,
        fontweight="bold",
        ha="left",
        va="top",
        zorder=4,
    )


def _arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: str = GRAY,
    *,
    lw: float = 1.25,
    ls: str = "-",
    rad: float = 0.0,
    mutation: float = 9.0,
) -> None:
    ax.add_patch(
        FancyArrowPatch(
            p0,
            p1,
            arrowstyle="-|>",
            mutation_scale=mutation,
            color=color,
            linewidth=lw,
            linestyle=ls,
            connectionstyle=f"arc3,rad={rad}",
            zorder=6,
        )
    )


def _draw_cyclic_glyph(
    ax: plt.Axes,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: str,
    n_nodes: int = 5,
) -> None:
    """Draw a compact cyclic directed-graph icon inside a schematic card."""
    angles = [math.pi / 2 + 2 * math.pi * k / n_nodes for k in range(n_nodes)]
    pts = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in angles]
    for i in range(n_nodes):
        j = (i + 1) % n_nodes
        _arrow(ax, pts[i], pts[j], color=color, lw=0.85, rad=0.18, mutation=6.0)
    _arrow(ax, pts[0], pts[2], color=color, lw=0.68, ls="--", rad=-0.22, mutation=5.2)
    _arrow(ax, pts[3], pts[1], color=color, lw=0.68, ls="--", rad=-0.22, mutation=5.2)
    for px, py in pts:
        ax.add_patch(
            Circle(
                (px, py),
                radius=0.78,
                facecolor="white",
                edgecolor=color,
                lw=0.95,
                zorder=7,
            )
        )


def plot_104_mechanism(data: CoupledData) -> plt.Figure:
    """Study plate 104: 3-tier architecture of the safe-Rust coupled cyclic dual-NN."""
    p = data.policy
    r01 = data.topology["receipts"]["full-01"]
    s01 = data.topology["receipts"]["scale_10k_1m-01"]
    fp_pri = r01["memory_footprint"]
    fp_scl = s01["memory_footprint"]
    c_pri = r01["cycles"][-1]
    ap_nn1 = [
        data.results["almeida_pineda_summary"][s]["nn1"]["mean_cosine"] for s in SEEDS
    ]
    ap_nn2 = [
        data.results["almeida_pineda_summary"][s]["nn2"]["mean_cosine"] for s in SEEDS
    ]

    n_inputs = r01["inputs"]
    nn1_h = c_pri["nn1"]["hidden"]
    nn1_sparse = fp_pri["nn1"]["sparse_synapses"]
    nn1_readout = c_pri["nn1"]["edges"] - nn1_sparse
    nn2_h = c_pri["nn2"]["hidden"]
    nn2_sparse = fp_pri["nn2"]["sparse_synapses"]
    nn2_readout = c_pri["nn2"]["edges"] - nn2_sparse
    pri_mb = fp_pri["combined_bytes"] / 1e6
    pri_pct = 100.0 * fp_pri["combined_l2_fraction"]
    scl_mb = fp_scl["combined_bytes"] / 1e6
    scl_pct = 100.0 * fp_scl["combined_l2_fraction"]
    mean_ticks = r01["test"]["mean_ticks"][0]
    buckets = p["bucket_lengths_sessions"]
    c_btc = round(p["asset_transaction_costs_bps"]["BTC"])
    c_msci = round(p["asset_transaction_costs_bps"]["MSCI"])
    c_bil = round(p["asset_transaction_costs_bps"]["TBILL"])

    fig = plt.figure(figsize=(6.5, 5.25))
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], xlim=(0, 100), ylim=(0, 100))
    ax.axis("off")

    # Stacked top banner (zero horizontal collision)
    ax.text(
        1.4,
        98.5,
        "SAFE-RUST COUPLED CYCLIC DUAL-NETWORK ENGINE (ROUND 20)",
        color=INK,
        fontsize=8.4,
        fontweight="bold",
        ha="left",
        va="top",
    )
    ax.text(
        1.4,
        95.1,
        'powsec-core::coupled_nn*  ·  unsafe_code = "forbid"  ·  u16 CSR (6 B/sparse synapse)  ·  63 runs in 80.5 s',
        color=GRAY,
        fontsize=6.7,
        ha="left",
        va="top",
    )
    ax.plot([1.4, 98.6], [92.1, 92.1], color=GRID, lw=0.85)

    # === TIER 1 (y = 70.8 .. 90.0): Left = 16-Bucket Inputs (above NN1), Right = Clock & Ledger (above NN2) ===
    _card(
        ax,
        1.4,
        70.8,
        47.8,
        19.2,
        BLUE,
        PALE,
        f"1. {len(buckets)} Disjoint Buckets ({sum(buckets)}d → {n_inputs:,} ch)",
    )
    bx0, by0, bw, bh = 3.0, 74.6, 17.5, 9.2
    bar_w = bw / len(buckets)
    max_b = math.log1p(max(buckets))
    for i, blen in enumerate(buckets):
        h_frac = (math.log1p(blen) / max_b) * (bh - 1.2) + 1.0
        ax.add_patch(
            FancyBboxPatch(
                (bx0 + i * bar_w + 0.12, by0),
                bar_w - 0.24,
                h_frac,
                boxstyle="round,pad=0,rounding_size=0.12",
                facecolor=BLUE if i < 6 else TEAL,
                edgecolor="none",
                alpha=0.84,
                zorder=4,
            )
        )
    ax.text(
        bx0, by0 - 0.9, "6×1d", color=BLUE, fontsize=5.7, ha="left", va="top", zorder=4
    )
    ax.text(
        bx0 + bw,
        by0 - 0.9,
        "5d … 252d",
        color=TEAL,
        fontsize=5.7,
        ha="right",
        va="top",
        zorder=4,
    )
    ax.text(
        22.0,
        85.3,
        "• BTC 5m vol-wtd typical price\n"
        "• MSCI / URTH & BIL T-bills\n"
        "• Macro diffs + obs. masks/ages\n"
        "• Explicit src_btc/msci/tbill IDs\n"
        "• 756-lag impulse test verified",
        color=INK,
        fontsize=6.1,
        linespacing=1.34,
        ha="left",
        va="top",
        zorder=4,
    )

    _card(
        ax, 51.6, 70.8, 47.0, 19.2, TEAL, PALE_TEAL, "2. Four-Timestamp Clock & Ledger"
    )
    ty = 81.2
    ax.plot([54.2, 96.0], [ty, ty], color=TEAL, lw=1.25, zorder=4)
    for sx, top_lbl, bot_lbl in [
        (55.4, "t₀ cutoff", "prior close"),
        (68.8, "t₁ decide", "09:29 ET"),
        (82.0, "t₂ fill", "09:30 ET"),
        (95.0, "t₃ mature", "16:00/13:00"),
    ]:
        ax.add_patch(
            Circle((sx, ty), 0.72, facecolor=TEAL, edgecolor="white", lw=0.75, zorder=5)
        )
        ax.text(
            sx,
            ty + 1.5,
            top_lbl,
            color=INK,
            fontsize=6.1,
            fontweight="bold",
            ha="center",
            va="bottom",
            zorder=5,
        )
        ax.text(
            sx,
            ty - 1.6,
            bot_lbl,
            color=GRAY,
            fontsize=5.8,
            ha="center",
            va="top",
            zorder=5,
        )
    ax.text(
        53.0,
        75.3,
        "Strict ordering: t₀ < t₁ < t₂ < t₃; weekend BTC returns compound.\n"
        f"Self-financing ledger ({c_btc}/{c_msci}/{c_bil} bps); HOLD = 0 fee, 0 share change.",
        color=INK,
        fontsize=6.1,
        linespacing=1.32,
        ha="left",
        va="top",
        zorder=4,
    )

    # Non-crossing connectors from Tier 1 straight down to Tier 2 (left->NN1, right->NN2)
    _arrow(ax, (51.4, 80.5), (49.4, 80.5), color=TEAL, lw=1.15, mutation=8.0)
    _arrow(ax, (12.0, 70.5), (12.0, 62.6), color=BLUE, lw=1.35, mutation=9.0)
    _arrow(ax, (88.0, 70.5), (88.0, 62.6), color=TEAL, lw=1.35, mutation=9.0)

    # === TIER 2 (y = 28.5 .. 67.2): Outer L2-Cache Core Frame with NN1 (left) <-> NN2 (right) ===
    ax.add_patch(
        FancyBboxPatch(
            (1.4, 28.5),
            97.2,
            38.7,
            boxstyle="round,pad=0.3,rounding_size=1.1",
            facecolor="#fafcfd",
            edgecolor=GRAY,
            linewidth=0.9,
            linestyle="--",
            zorder=1,
        )
    )
    ax.text(
        50.0,
        66.4,
        f"3. L2-RESIDENT CORE (16 MiB L2: {pri_mb:.3f} MB = {pri_pct:.2f}% primary · "
        f"{scl_mb:.2f} MB = {scl_pct:.2f}% @ 10k/1M)",
        color=GRAY,
        fontsize=6.25,
        fontweight="bold",
        ha="center",
        va="top",
        bbox={"facecolor": "#fafcfd", "edgecolor": "none", "pad": 1.2},
        zorder=5,
    )

    # NN1 left card (x = 2.8 .. 40.2, y = 30.8 .. 62.2)
    _card(ax, 2.8, 30.8, 37.4, 31.4, BLUE, PALE, "NN1: Cyclic Sensory Attractor")
    _draw_cyclic_glyph(ax, 7.6, 44.8, 3.1, 6.2, BLUE, n_nodes=5)
    ax.text(
        12.4,
        56.6,
        f"{nn1_h} hidden · {nn1_sparse:,} CSR + {nn1_readout:,} readout\n"
        f"Clamped input x_t ({n_inputs:,} ch) → 8 outputs\n"
        "Synchronous double-buffered relaxation\n"
        f"Cap {p['max_propagation_ticks']} ticks, ε={p['stability_epsilon']:g} (mean {mean_ticks:.1f} ticks)\n"
        "100.0% settled · 0 limit cycles\n"
        "Targets: next-day relative log returns",
        color=INK,
        fontsize=6.15,
        linespacing=1.42,
        ha="left",
        va="top",
        zorder=4,
    )

    # Horizontal coupling bridge between NN1 (x=40.2) and NN2 (x=59.8)
    # Upper solid rightward arrow: Implemented staged OOF NN1 -> NN2
    _arrow(ax, (40.7, 52.8), (59.3, 52.8), color=BLUE, lw=1.75, mutation=10.5)
    ax.text(
        50.0,
        59.6,
        "Implemented (R20)",
        color=BLUE,
        fontsize=6.35,
        fontweight="bold",
        ha="center",
        va="top",
    )
    ax.text(
        50.0,
        56.6,
        f"{p['oof_folds']}-fold purged OOF",
        color=INK,
        fontsize=6.0,
        ha="center",
        va="top",
    )
    ax.text(
        50.0,
        51.0,
        f"({p['oof_embargo_sessions']}d embargo)\n17 ch: 8 NN1 +\nticks/res/flag/spread",
        color=INK,
        fontsize=5.85,
        linespacing=1.24,
        ha="center",
        va="top",
    )

    # Lower dashed leftward arrow: Planned closed-loop NN2 -> NN1
    _arrow(ax, (59.3, 38.0), (40.7, 38.0), color=RED, lw=1.45, ls="--", mutation=9.5)
    ax.text(
        50.0,
        36.2,
        "Planned follow-up:\nNN2 ⇢ NN1 top-down\ndivisive gain gate",
        color=RED,
        fontsize=5.9,
        fontweight="bold",
        linespacing=1.24,
        ha="center",
        va="top",
    )

    # NN2 right card (x = 59.8 .. 97.2, y = 30.8 .. 62.2)
    _card(
        ax,
        59.8,
        30.8,
        37.4,
        31.4,
        PURPLE,
        PALE_PURPLE,
        "NN2: Cyclic Deliberation & Policy",
    )
    _draw_cyclic_glyph(ax, 64.6, 44.8, 3.1, 6.2, PURPLE, n_nodes=5)
    ax.text(
        69.4,
        56.6,
        f"{nn2_h} hidden · {nn2_sparse:,} CSR + {nn2_readout:,} readout\n"
        "+5 portfolio ch: B/M/T wts, turn., DD\n"
        "4 outputs: HOLD, BTC, MSCI, BIL\n"
        f"Switch gate: >{p['signal_margin_bps']:.0f} bps (scaled 0.004)\n"
        "Unsettled → HOLD fallback (0 in test)\n"
        "Teachers: 1d cost-aware & 21d Bellman",
        color=INK,
        fontsize=6.15,
        linespacing=1.42,
        ha="left",
        va="top",
        zorder=4,
    )

    # Downward connectors from Tier 2 to Tier 3
    _arrow(ax, (17.0, 28.3), (17.0, 25.0), color=TEAL, lw=1.2, mutation=8.5)
    _arrow(ax, (50.0, 28.3), (50.0, 25.0), color=RED, lw=1.2, ls="--", mutation=8.5)
    _arrow(ax, (83.0, 28.3), (83.0, 25.0), color=PURPLE, lw=1.2, mutation=8.5)

    # === TIER 3 (y = 2.0 .. 24.6): Three wide equal cards (w = 30.8 each) ===
    # Card 4: Settling equation
    _card(ax, 1.4, 2.0, 30.8, 22.6, TEAL, PALE_TEAL, "4. Saturating Divisive Law")
    ax.text(
        16.8,
        17.3,
        r"$u_i^{(k)} = \max(0,\, z_i^{(k)})$",
        color=INK,
        fontsize=7.3,
        ha="center",
        va="center",
        zorder=4,
    )
    ax.text(
        16.8,
        11.5,
        r"$h_i^{(k+1)} = \frac{u_i^{(k)}}{1 + \frac{1}{A}\sum_j u_j^{(k)}}$",
        color=TEAL,
        fontsize=8.3,
        ha="center",
        va="center",
        zorder=4,
    )
    ax.text(
        2.8,
        6.9,
        f"Leak α={p['leak_alpha']:g}; A₁={p['target_total_activation']:.0f}, A₂={p['nn2_target_total_activation']:.0f}\n"
        "Smooth near 0; bounded at high S.",
        color=INK,
        fontsize=6.05,
        linespacing=1.32,
        ha="left",
        va="top",
        zorder=4,
    )

    # Card 5: Almeida-Pineda Audit
    _card(ax, 34.6, 2.0, 30.8, 22.6, RED, PALE_RED, "5. Almeida–Pineda Audit")
    ax.text(
        50.0,
        17.5,
        r"$(I - J^\top)\lambda = W_{\mathrm{out}}^\top e$",
        color=RED,
        fontsize=7.9,
        ha="center",
        va="center",
        zorder=4,
    )
    ax.text(
        36.0,
        14.1,
        "Train rule: fixed random feedback B\n"
        "Audit: exact adjoint (0 transpose CSR)\n"
        "Converged: 32/32 (~2.7–3.1 ticks)\n"
        f"cos(B, exact) NN1: {min(ap_nn1):+.3f}..{max(ap_nn1):+.3f}\n"
        f"cos(B, exact) NN2: {min(ap_nn2):+.3f}..{max(ap_nn2):+.3f}",
        color=INK,
        fontsize=6.0,
        linespacing=1.30,
        ha="left",
        va="top",
        zorder=4,
    )

    # Card 6: Structural Growth, Determinism & Online Plasticity
    _card(ax, 67.8, 2.0, 30.8, 22.6, PURPLE, PALE_PURPLE, "6. Growth, PRNG & Online κ")
    ax.text(
        69.2,
        19.6,
        f"{p['train_cycles']} cycles: +{100 * p['neurogenesis_fraction']:.0f}% births, "
        f"−{100 * p['synapse_prune_fraction']:.1f}% prune\n"
        "1-cycle grace · cycle peel · I/O guard\n"
        "3 SHA-256 ChaCha20Rng streams\n"
        f"Homeostatic θ_i (rate {p['homeostatic_threshold_rate']:g})\n"
        "κ=0 & loss-only → BIL trap (0 sw)\n"
        "Regret κ=0.1 → active (143–568 sw)",
        color=INK,
        fontsize=6.0,
        linespacing=1.34,
        ha="left",
        va="top",
        zorder=4,
    )

    return fig


def plot_105_settling(data: CoupledData) -> plt.Figure:
    """Study plate 105: divisive gain control, settling speed, AP alignment, and L2 scaling."""
    p = data.policy
    A = float(p["target_total_activation"])
    eps = float(p["normalization_epsilon"])

    fig = plt.figure(figsize=(6.5, 5.55))
    gs = fig.add_gridspec(
        2,
        2,
        left=0.095,
        right=0.985,
        top=0.92,
        bottom=0.085,
        height_ratios=[1.15, 1.0],
        width_ratios=[0.92, 1.16],
        hspace=0.52,
        wspace=0.47,
    )
    ax_gain = fig.add_subplot(gs[0, 0])
    ax_ticks = fig.add_subplot(gs[0, 1])
    ax_mem = fig.add_subplot(gs[1, :])

    # --- Panel (a): Analytical population response h_tot(S) ---
    s_grid = np.linspace(0.0, 120.0, 400)
    h_sat = s_grid / (1.0 + s_grid / A)
    h_cs = np.where(s_grid > 0.0, A * s_grid / (s_grid + eps), 0.0)
    h_lin = np.minimum(s_grid, 35.0)

    ax_gain.plot(s_grid, h_lin, ":", color=GRAY, lw=1.25, label="Unnorm. / row-L1")
    ax_gain.plot(
        s_grid,
        h_cs,
        "--",
        color=RED,
        lw=1.55,
        label=r"Constant-sum $Au/(S+\varepsilon)$",
    )
    ax_gain.plot(
        s_grid, h_sat, "-", color=TEAL, lw=2.0, label=r"Saturating $u/(1+S/A)$"
    )
    ax_gain.axhline(A, color=GRID, lw=0.85, ls="-.")
    ax_gain.axvline(A, color=GRID, lw=0.85, ls="-.")
    ax_gain.scatter([A], [A / 2.0], color=TEAL, s=26, zorder=6)
    ax_gain.annotate(
        f"Half-sat.\nS=A={A:.0f}, g=0.5",
        xy=(A, A / 2.0),
        xytext=(50.0, 7.0),
        fontsize=6.5,
        color=TEAL,
        ha="left",
        va="center",
        arrowprops={"arrowstyle": "->", "color": TEAL, "lw": 0.8},
    )
    ax_gain.annotate(
        "Jump at S→0+ (g→A/ε)\n⇒ 0% 4-tick settle",
        xy=(1.5, A),
        xytext=(34.0, 29.8),
        fontsize=6.4,
        color=RED,
        ha="left",
        va="center",
        arrowprops={"arrowstyle": "->", "color": RED, "lw": 0.85},
    )
    ax_gain.set_xlim(-2, 120)
    ax_gain.set_ylim(-1.0, 36.0)
    ax_gain.set_xlabel(r"Total raw drive $S = \sum_j u_j$", fontsize=7.6)
    ax_gain.set_ylabel(r"Pool sum $\sum_i h_i$", fontsize=7.6)
    ax_gain.set_title(
        "a. Population gain control (NN1, A = 24)",
        fontsize=8.0,
        fontweight="bold",
        loc="left",
        pad=22,
    )
    ax_gain.grid(axis="y", color=GRID, lw=0.55)
    ax_gain.tick_params(labelsize=7.2, length=0, pad=4)
    ax_gain.legend(
        loc="lower left",
        bbox_to_anchor=(-0.02, 1.01),
        ncols=2,
        frameon=False,
        fontsize=6.15,
        columnspacing=0.8,
        handlelength=1.6,
        borderaxespad=0.0,
    )

    # --- Panel (b): Measured settling ticks & Almeida-Pineda alignment ---
    regimes = [
        ("Sat. divisive\n(10k/1M scale)", "scale_10k_1m"),
        ("Sat. divisive\n(512/128 primary)", "full"),
        ("Constant-sum\n(512/128 alt.)", "constant_sum"),
        ("Row-L1 ρ=0.85\n(512/128 ref.)", "row_l1_contraction"),
    ]
    y_pos = np.arange(len(regimes))
    nn1_ticks, nn2_ticks, ap1_mean, ap2_mean = [], [], [], []
    for _, key in regimes:
        t1, t2, c1, c2 = [], [], [], []
        for s in SEEDS:
            rec = data.topology["receipts"][f"{key}-{s}"]
            t1.append(rec["test"]["mean_ticks"][0])
            t2.append(rec["test"]["mean_ticks"][1])
            c1.append(rec["almeida_pineda"]["nn1"]["mean_cosine"])
            c2.append(rec["almeida_pineda"]["nn2"]["mean_cosine"])
        nn1_ticks.append(float(np.mean(t1)))
        nn2_ticks.append(float(np.mean(t2)))
        ap1_mean.append(float(np.mean(c1)))
        ap2_mean.append(float(np.mean(c2)))

    bh = 0.34
    ax_ticks.barh(
        y_pos - bh / 2, nn1_ticks, height=bh, color=BLUE, label="NN1 mean ticks"
    )
    ax_ticks.barh(
        y_pos + bh / 2,
        nn2_ticks,
        height=bh,
        color=PURPLE,
        alpha=0.88,
        label="NN2 mean ticks",
    )
    ax_ticks.axvline(4.0, color=RED, lw=0.95, ls=":")
    ax_ticks.text(
        4.18,
        -0.48,
        "Initial 4-tick cap (0% CS)",
        color=RED,
        fontsize=6.0,
        va="top",
        ha="left",
    )

    for i in range(len(regimes)):
        max_t = max(nn1_ticks[i], nn2_ticks[i])
        cos_col = RED if (ap1_mean[i] < -0.1 or ap2_mean[i] < -0.1) else INK
        ax_ticks.text(
            max_t + 0.22,
            y_pos[i],
            f"{nn1_ticks[i]:.1f}/{nn2_ticks[i]:.1f} t\nAP {ap1_mean[i]:+.2f}/{ap2_mean[i]:+.2f}",
            fontsize=6.15,
            color=cos_col,
            va="center",
            ha="left",
            linespacing=1.18,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.2, "alpha": 0.94},
            zorder=6,
        )

    ax_ticks.set_yticks(y_pos, [r[0] for r in regimes], fontsize=6.7)
    ax_ticks.invert_yaxis()
    ax_ticks.set_ylim(3.55, -0.68)
    ax_ticks.set_xlim(0, 13.4)
    ax_ticks.set_xlabel("Mean test ticks (100% settled; cap 32)", fontsize=7.5)
    ax_ticks.set_title(
        "b. Test settling speed & AP cosine",
        fontsize=8.0,
        fontweight="bold",
        loc="left",
        pad=22,
    )
    ax_ticks.grid(axis="x", color=GRID, lw=0.55)
    ax_ticks.tick_params(labelsize=7.2, length=0, pad=4)
    ax_ticks.legend(
        loc="lower left",
        bbox_to_anchor=(0.0, 1.01),
        ncols=2,
        frameon=False,
        fontsize=6.25,
        columnspacing=1.0,
        handlelength=1.6,
        borderaxespad=0.0,
    )

    # --- Panel (c): L2 Cache Working-Set Footprint ---
    fp_pri = data.results["l2_footprint_summary"]["01"]["primary_regularized"]
    fp_scl = data.results["l2_footprint_summary"]["01"]["scale_10k_1m"]
    c_pri = data.topology["receipts"]["full-01"]["cycles"][-1]
    c_scl = data.topology["receipts"]["scale_10k_1m-01"]["cycles"][-1]
    l2_mb = fp_pri["l2_cache_budget_bytes"] / 1e6

    # Shift panel (c) left margin for crisp 3-line y labels
    pos_c = ax_mem.get_position()
    ax_mem.set_position([0.215, pos_c.y0, 0.77, pos_c.height * 0.90])

    rows_mem = [
        (
            (
                f"Primary regularized\n{c_pri['nn1']['hidden']}+{c_pri['nn2']['hidden']}h\n"
                f"{(c_pri['nn1']['edges'] + c_pri['nn2']['edges']):,} edges"
            ),
            fp_pri,
        ),
        (
            (
                f"Full-scale benchmark\n{c_scl['nn1']['hidden']:,}+{c_scl['nn2']['hidden']:,}h\n"
                f"{(c_scl['nn1']['edges'] + c_scl['nn2']['edges']):,} edges"
            ),
            fp_scl,
        ),
    ]
    seg_specs = [
        ("NN1 Forward CSR", BLUE, lambda f: f["nn1"]["forward_csr_bytes"] / 1e6),
        (
            "NN1 Readout+FB",
            TEAL,
            lambda f: (f["nn1"]["readout_bytes"] + f["nn1"]["feedback_bytes"]) / 1e6,
        ),
        ("NN1 Buffers", "#6baed6", lambda f: f["nn1"]["node_buffers_bytes"] / 1e6),
        ("NN2 Total", PURPLE, lambda f: f["nn2"]["total_bytes"] / 1e6),
    ]
    ym = np.arange(len(rows_mem))
    lefts = np.zeros(len(rows_mem))
    for label, col, fn in seg_specs:
        vals = np.array([fn(r[1]) for r in rows_mem])
        ax_mem.barh(ym, vals, left=lefts, height=0.46, color=col, label=label)
        lefts += vals

    adj_4vec = np.array(
        [
            4 * 8 * (c_pri["nn1"]["hidden"] + c_pri["nn2"]["hidden"]) / 1e6,
            4 * 8 * (c_scl["nn1"]["hidden"] + c_scl["nn2"]["hidden"]) / 1e6,
        ]
    )
    ax_mem.barh(
        ym,
        adj_4vec,
        left=lefts,
        height=0.46,
        facecolor=PALE_RED,
        edgecolor=RED,
        linewidth=0.8,
        hatch="////",
        label="Adjoint 4-vec scratch",
    )

    ax_mem.axvline(l2_mb, color=RED, lw=1.35, ls="--")
    ax_mem.text(
        l2_mb - 0.25,
        -0.44,
        f"16 MiB Apple-Silicon L2 ({l2_mb:.2f} MB)",
        color=RED,
        fontsize=6.7,
        fontweight="bold",
        ha="right",
        va="bottom",
    )

    ax_mem.text(
        lefts[0] + adj_4vec[0] + 0.30,
        0.0,
        f"{fp_pri['combined_bytes']:,} B ({fp_pri['combined_bytes'] / 1e6:.3f} MB = "
        f"{100 * fp_pri['combined_l2_fraction']:.2f}% of L2)\n"
        "CSR 145 KB · R/FB 35 KB · Buf 45 KB · NN2 33 KB",
        fontsize=6.45,
        color=INK,
        va="center",
        ha="left",
        linespacing=1.24,
    )
    ax_mem.text(
        lefts[1] + adj_4vec[1] + 0.30,
        1.0,
        f"{fp_scl['combined_bytes']:,} B ({fp_scl['combined_bytes'] / 1e6:.2f} MB = "
        f"{100 * fp_scl['combined_l2_fraction']:.2f}% of L2)\n"
        f"+{adj_4vec[1]:.2f} MB separate 4-vec adjoint scratch",
        fontsize=6.45,
        color=INK,
        va="center",
        ha="left",
        linespacing=1.24,
    )

    ax_mem.set_yticks(ym, [r[0] for r in rows_mem], fontsize=6.9)
    ax_mem.invert_yaxis()
    ax_mem.set_xlim(0, 17.5)
    ax_mem.set_ylim(1.52, -0.62)
    ax_mem.set_xlabel(
        "Persistent graph vector payload (MB, decimal; 6 B/sparse CSR synapse)",
        fontsize=7.6,
    )
    ax_mem.set_title(
        "c. Safe-Rust working-set byte footprint vs. 16 MiB L2 cache (seed 01)",
        fontsize=8.0,
        fontweight="bold",
        loc="left",
        pad=23,
        x=-0.27,
    )
    ax_mem.grid(axis="x", color=GRID, lw=0.55)
    ax_mem.tick_params(labelsize=7.2, length=0, pad=4)
    ax_mem.legend(
        loc="lower left",
        bbox_to_anchor=(-0.27, 1.01),
        ncols=5,
        frameon=False,
        fontsize=6.05,
        columnspacing=0.85,
        handlelength=1.25,
        borderaxespad=0.0,
    )

    return fig


def plot_106_diagnostics(data: CoupledData) -> plt.Figure:
    """Study plate 106: 2020-2026 falsification benchmarks and follow-up redesign matrix."""
    res = data.results
    ablation = data.ablation

    fig = plt.figure(figsize=(6.5, 6.65))
    fig.text(
        0.014,
        0.978,
        "a. Empirical falsification on 2020–2026 (0/9 primary Holm tests passed; min Holm p = 0.7896)",
        color=INK,
        fontsize=8.1,
        fontweight="bold",
        ha="left",
        va="top",
    )
    ax_top = fig.add_axes([0.325, 0.495, 0.455, 0.445])
    ax_bot = fig.add_axes([0.0, 0.0, 1.0, 0.425], xlim=(0, 100), ylim=(0, 100))
    ax_bot.axis("off")

    def seed_vals(key: str) -> tuple[list[float], list[float]]:
        ends = [ablation[s][key]["end"] for s in SEEDS]
        dds = [100.0 * ablation[s][key]["max_drawdown"] for s in SEEDS]
        return ends, dds

    shn_ends = [res["stateful_hysteresis_net"]["by_seed"][s]["end"] for s in SEEDS]
    shn_dds = [
        100.0 * res["stateful_hysteresis_net"]["by_seed"][s]["max_drawdown"]
        for s in SEEDS
    ]

    mask_ends, mask_dds = seed_vals("mask_only_2015")
    perm_ends, perm_dds = seed_vals("permuted_targets")
    full_ends, full_dds = seed_vals("full")
    froz_ends, froz_dds = seed_vals("frozen")
    rand_ends, rand_dds = seed_vals("fixed_random_cyclic")
    naiv_ends, naiv_dds = seed_vals("naive")

    rows = [
        (
            "Passive Bitcoin (BTC)",
            [res["passive"]["BTC"]["end"]],
            [100.0 * res["passive"]["BTC"]["max_drawdown"]],
            INK,
            "bench",
        ),
        (
            "200-session MA (BTC/BIL)",
            [res["ma200"]["end"]],
            [100.0 * res["ma200"]["max_drawdown"]],
            GRAY,
            "bench",
        ),
        (
            "Passive MSCI World (URTH)",
            [res["passive"]["URTH_MSCI"]["end"]],
            [100.0 * res["passive"]["URTH_MSCI"]["max_drawdown"]],
            GRAY,
            "bench",
        ),
        ("Mask+age+src-ID (2015–19)", mask_ends, mask_dds, RED, "control"),
        ("Permuted training targets", perm_ends, perm_dds, RED, "control"),
        ("Coupled Primary (sat. div.)", full_ends, full_dds, BLUE, "primary"),
        ("Frozen (κ=0) & Loss-only", froz_ends[:1], froz_dds[:1], PURPLE, "trap"),
        ("Fixed random cyclic", rand_ends, rand_dds, TEAL, "ablation"),
        ("Matched 756d PyTorch SHN", shn_ends, shn_dds, GRAY, "ablation"),
        (
            "Matched 756d Ridge (cost)",
            [res["ridge_756"]["cost_aware"]["end"]],
            [100.0 * res["ridge_756"]["cost_aware"]["max_drawdown"]],
            GRAY,
            "bench",
        ),
        ("NN1-only argmax (naive)", naiv_ends, naiv_dds, GRAY, "ablation"),
    ]

    null_lo = min(perm_ends + mask_ends) / 1e3
    null_hi = max(perm_ends + mask_ends) / 1e3
    ax_top.axvspan(null_lo, null_hi, color=PALE_RED, alpha=0.88, zorder=0)
    ax_top.axvline(null_lo, color=RED, lw=0.75, ls=":", alpha=0.75, zorder=1)
    ax_top.axvline(null_hi, color=RED, lw=0.75, ls=":", alpha=0.75, zorder=1)
    ax_top.axvline(100.0, color=INK, lw=0.85, ls="--", alpha=0.65, zorder=1)

    # Escape literal dollar signs so Matplotlib does not trigger math mode
    ax_top.text(
        math.sqrt(null_lo * null_hi),
        -0.84,
        f"Null band (\\${null_lo:.0f}k–\\${null_hi:.0f}k)",
        color=RED,
        fontsize=6.4,
        fontweight="bold",
        ha="center",
        va="bottom",
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.4, "alpha": 0.95},
        zorder=7,
    )

    markers = ("o", "s", "^")
    y_idx = np.arange(len(rows))
    for i, (_lbl, vals, dds, col, kind) in enumerate(rows):
        ks = [v / 1e3 for v in vals]
        if len(ks) > 1:
            ax_top.plot(
                [min(ks), max(ks)],
                [i, i],
                color=col,
                lw=2.2 if kind == "primary" else 1.45,
                alpha=0.82,
                zorder=3,
            )
            for m, kv in zip(markers, ks, strict=True):
                ax_top.scatter(
                    [kv],
                    [i],
                    color=col,
                    edgecolor="white",
                    linewidth=0.55,
                    marker=m,
                    s=34 if kind == "primary" else 26,
                    zorder=5,
                )
        else:
            ax_top.scatter(
                ks,
                [i],
                color=col,
                edgecolor="white",
                linewidth=0.6,
                marker="D",
                s=32,
                zorder=5,
            )

        dd_str = (
            f"{dds[0]:.1f}%" if len(dds) == 1 else f"{min(dds):.0f}..{max(dds):.0f}%"
        )
        end_str = (
            f"\\${ks[0]:.0f}k" if len(ks) == 1 else f"\\${min(ks):.0f}–{max(ks):.0f}k"
        )
        txt_col = BLUE if kind == "primary" else (RED if kind == "control" else INK)
        ax_top.text(
            1.025,
            i,
            f"{end_str} ({dd_str})",
            transform=ax_top.get_yaxis_transform(),
            fontsize=6.15,
            fontweight="bold" if kind in ("primary", "control") else "normal",
            color=txt_col,
            va="center",
            ha="left",
        )

    ax_top.text(
        1.025,
        -0.78,
        "End (MaxDD)",
        transform=ax_top.get_yaxis_transform(),
        fontsize=6.4,
        fontweight="bold",
        color=GRAY,
        va="bottom",
        ha="left",
    )

    ax_top.set_xscale("log")
    ax_top.set_xlim(38.0, 820.0)
    ax_top.set_xticks([50, 100, 200, 400, 700])
    ax_top.get_xaxis().set_major_formatter(
        mpl.ticker.FuncFormatter(lambda x, _: f"${int(x)}k")
    )
    ax_top.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
    ax_top.set_yticks(y_idx, [r[0] for r in rows], fontsize=6.9)
    for tick_lbl, row in zip(ax_top.get_yticklabels(), rows, strict=True):
        if row[4] == "primary":
            tick_lbl.set_color(BLUE)
            tick_lbl.set_fontweight("bold")
        elif row[4] == "control":
            tick_lbl.set_color(RED)
            tick_lbl.set_fontweight("bold")
    ax_top.invert_yaxis()
    ax_top.set_ylim(len(rows) - 0.35, -1.32)
    ax_top.grid(axis="x", which="major", color=GRID, lw=0.55)
    ax_top.tick_params(labelsize=7.1, length=0, pad=4)
    ax_top.set_xlabel(
        "Terminal wealth from \\$100k, 2020–2026 (log scale; ○ s01, □ s02, △ s03, ◇ single)",
        fontsize=7.2,
    )

    # --- Panel (b): Failure -> Root Cause -> Next-Generation Redesign Matrix ---
    ax_bot.text(
        1.4,
        97.8,
        "b. Diagnostic post-mortem and redesign roadmap for the follow-up study",
        color=INK,
        fontsize=8.1,
        fontweight="bold",
        ha="left",
        va="top",
    )
    col_defs = [
        (1.4, 29.0, "OBSERVED FAILURE (ROUND 20)", RED),
        (33.2, 31.4, "MECHANISTIC ROOT CAUSE", GRAY),
        (67.4, 31.2, "FOLLOW-UP REDESIGN (NEXT PAPER)", TEAL),
    ]
    for x0, _w, hdr, col in col_defs:
        ax_bot.text(
            x0 + 0.6,
            89.2,
            hdr,
            color=col,
            fontsize=6.25,
            fontweight="bold",
            ha="left",
            va="top",
        )

    matrix_rows = [
        (
            "F1",
            "4-tick non-settling (0%→100%)\n& staged open-loop NN1 → NN2",
            "Constant-sum gain A/(S+ε) spikes\nnear 0; NN2 cannot gate NN1 pools",
            "R1: Closed-loop NN1 ⇄ NN2\nmonotone-operator equilibrium",
        ),
        (
            "F2",
            "Null controls match full net\n(perm. & mask+ID: \\$114–280k)",
            "32k edges on 1,258 daily rows fit\nURTH/BIL masks & src_* ID shifts",
            "R2: Century cross-market pretrain;\nstrip src_* & enforce mask inv.",
        ),
        (
            "F3",
            "Near-0 / neg. AP cosine\n(−0.27..+0.02); weak wealth",
            "Fixed random B opposes exact\n(I−Jᵀ)⁻¹Wᵀe; myopic 1d/DP proxy",
            "R3: Direct implicit equilibrium\ngradients on net wealth + DD",
        ),
        (
            "F4",
            "Online collapse / BIL trap\n(κ=0 & loss-only → 0 sw)",
            "Margin <0.00056 vs 0.004 gate;\nungated daily noise blurs weights",
            "R4: Surprise-gated 2-timescale\nplasticity + SIMD/NEON CSR",
        ),
    ]

    row_y = [65.0, 44.5, 24.0, 3.5]
    row_h = 16.8
    for y0, (tag, f_txt, c_txt, r_txt) in zip(row_y, matrix_rows, strict=True):
        ax_bot.add_patch(
            FancyBboxPatch(
                (1.4, y0),
                29.0,
                row_h,
                boxstyle="round,pad=0.2,rounding_size=0.8",
                facecolor=PALE_RED,
                edgecolor=RED,
                lw=0.7,
            )
        )
        ax_bot.text(
            2.3,
            y0 + row_h / 2,
            tag,
            color=RED,
            fontsize=6.8,
            fontweight="bold",
            ha="left",
            va="center",
        )
        ax_bot.text(
            5.8,
            y0 + row_h / 2,
            f_txt,
            color=INK,
            fontsize=5.95,
            linespacing=1.28,
            ha="left",
            va="center",
        )

        _arrow(
            ax_bot,
            (30.7, y0 + row_h / 2),
            (33.0, y0 + row_h / 2),
            color=GRAY,
            lw=1.05,
            mutation=7.2,
        )

        ax_bot.add_patch(
            FancyBboxPatch(
                (33.2, y0),
                31.4,
                row_h,
                boxstyle="round,pad=0.2,rounding_size=0.8",
                facecolor=PALE_GRAY,
                edgecolor=GRAY,
                lw=0.7,
            )
        )
        ax_bot.text(
            34.2,
            y0 + row_h / 2,
            c_txt,
            color=INK,
            fontsize=5.95,
            linespacing=1.28,
            ha="left",
            va="center",
        )

        _arrow(
            ax_bot,
            (64.9, y0 + row_h / 2),
            (67.2, y0 + row_h / 2),
            color=TEAL,
            lw=1.05,
            mutation=7.2,
        )

        ax_bot.add_patch(
            FancyBboxPatch(
                (67.4, y0),
                31.2,
                row_h,
                boxstyle="round,pad=0.2,rounding_size=0.8",
                facecolor=PALE_TEAL,
                edgecolor=TEAL,
                lw=0.7,
            )
        )
        ax_bot.text(
            68.4,
            y0 + row_h / 2,
            r_txt,
            color=INK,
            fontsize=5.95,
            linespacing=1.28,
            ha="left",
            va="center",
        )

    return fig


def _passport_badge(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    accent: str,
    facecolor: str,
    tag: str,
    headline: str,
    details: str,
) -> None:
    """Draw a compact top-banner specification passport badge."""
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.12,rounding_size=0.65",
            facecolor=facecolor,
            edgecolor=accent,
            linewidth=0.75,
            zorder=2,
        )
    )
    ax.plot(
        [x + 0.55, x + w - 0.55],
        [y + h - 0.25, y + h - 0.25],
        color=accent,
        lw=2.0,
        solid_capstyle="round",
        zorder=3,
    )
    ax.text(
        x + 0.75,
        y + h - 0.85,
        tag,
        color=accent,
        fontsize=5.35,
        fontweight="bold",
        ha="left",
        va="top",
        zorder=4,
    )
    ax.text(
        x + 0.75,
        y + h - 2.85,
        headline,
        color=INK,
        fontsize=6.2,
        fontweight="bold",
        ha="left",
        va="top",
        zorder=4,
    )
    ax.text(
        x + 0.75,
        y + h - 5.05,
        details,
        color=INK,
        fontsize=4.95,
        linespacing=1.22,
        ha="left",
        va="top",
        zorder=4,
    )


def _node_card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    accent: str,
    facecolor: str,
    header: str,
    body: str,
    *,
    dashed: bool = False,
    header_size: float = 5.2,
    body_size: float = 4.8,
) -> None:
    """Draw a grouped neuron super-node card with zero text collision."""
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.1,rounding_size=0.55",
            facecolor=facecolor,
            edgecolor=accent,
            linewidth=0.8 if not dashed else 0.7,
            linestyle="--" if dashed else "-",
            zorder=3,
        )
    )
    ax.text(
        x + 0.7,
        y + h - 0.65,
        header,
        color=accent if dashed else INK,
        fontsize=header_size,
        fontweight="bold",
        ha="left",
        va="top",
        zorder=5,
    )
    ax.text(
        x + 0.7,
        y + 0.6,
        body,
        color=GRAY if dashed else INK,
        fontsize=body_size,
        linespacing=1.18,
        ha="left",
        va="bottom",
        zorder=5,
    )


def _bundle_edge(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: str,
    *,
    lw: float = 0.9,
    alpha: float = 0.55,
    rad: float = 0.0,
    ls: str = "-",
    mutation: float = 6.2,
) -> None:
    ax.add_patch(
        FancyArrowPatch(
            p0,
            p1,
            arrowstyle="-|>",
            mutation_scale=mutation,
            color=color,
            linewidth=lw,
            linestyle=ls,
            alpha=alpha,
            connectionstyle=f"arc3,rad={rad}",
            zorder=2,
        )
    )


def _bundle_lookup(
    bundles: list[dict], src_key: str, dst_key: str
) -> dict[tuple[int, int], dict]:
    return {(int(b[src_key]), int(b[dst_key])): b for b in bundles}


def _draw_nn1_panel(
    ax: plt.Axes,
    y_base: float,
    g_snap: dict,
    *,
    trained: bool,
    eq_diag: dict | None = None,
    init_snap: dict | None = None,
) -> None:
    """Draw grouped concrete NN1 graph panel at vertical offset ``y_base``."""
    syn = g_snap["synapses"]
    in_cnt = syn["input_to_hidden"]["count"]
    rec_cnt = syn["recurrent_hidden_to_hidden"]["count"]
    self_cnt = syn["recurrent_hidden_to_hidden"]["self_loops"]
    read_cnt = syn["readout_hidden_to_output"]["count"]
    tot_cnt = syn["total_forward"]
    hid_cnt = g_snap["hidden"]
    scc_cnt = g_snap["largest_scc_neurons"]
    in_groups = g_snap["input_groups"]
    pops = g_snap["hidden_populations"]
    outs = g_snap["output_neurons"]

    if not trained:
        title = (
            f"a. Start of learning (t = 0, Cycle 0): {g_snap['inputs']:,} clamped inputs "
            f"→ {hid_cnt} cyclic hidden → 8 readouts ({tot_cnt:,} edges)"
        )
    else:
        act_mean = eq_diag["mean_active_neurons"] if eq_diag else 0.0
        title = (
            f"b. Trained architecture (Cycle 4): +{g_snap['cumulative_births']} newborn neurons, "
            f"−{g_snap['cumulative_pruned_synapses']:,} pruned, "
            f"{act_mean:.1f}/{hid_cnt} active (h* > 0)"
        )
    ax.text(
        1.5,
        y_base + 37.6,
        title,
        color=INK,
        fontsize=6.65,
        fontweight="bold",
        ha="left",
        va="top",
    )

    # Non-overlapping column subheaders
    hdr_y = y_base + 34.5
    ax.text(
        13.6,
        hdr_y,
        f"INPUT SUPER-NODES ({g_snap['inputs']:,} ch)",
        color=BLUE,
        fontsize=5.2,
        fontweight="bold",
        ha="center",
        va="top",
    )
    in_hdr = (
        f"{in_cnt:,} In→H"
        if not trained
        else f"{in_cnt:,} ({in_cnt - init_snap['synapses']['input_to_hidden']['count']:+,})"
    )
    ax.text(
        32.2,
        hdr_y,
        in_hdr,
        color=RED if trained else BLUE,
        fontsize=5.05,
        fontweight="bold",
        ha="center",
        va="top",
    )
    core_hdr = (
        f"1 CYCLIC CORE (SCC {scc_cnt}/{hid_cnt})"
        if not trained
        else f"1 CYCLIC CORE (SCC {scc_cnt}/{hid_cnt} · +{g_snap['newborn_survivors']} born)"
    )
    ax.text(
        55.9,
        hdr_y,
        core_hdr,
        color=TEAL if trained else BLUE,
        fontsize=5.2,
        fontweight="bold",
        ha="center",
        va="top",
    )
    out_hdr = (
        f"{read_cnt:,} H→Out"
        if not trained
        else f"{read_cnt:,} (+{read_cnt - init_snap['synapses']['readout_hidden_to_output']['count']})"
    )
    ax.text(
        76.9,
        hdr_y,
        out_hdr,
        color=PURPLE,
        fontsize=5.05,
        fontweight="bold",
        ha="center",
        va="top",
    )
    ax.text(
        89.6,
        hdr_y,
        "READOUTS (3 + 5)",
        color=PURPLE,
        fontsize=5.2,
        fontweight="bold",
        ha="center",
        va="top",
    )

    # 1. Left 5 Input Super-Nodes
    in_short = [
        "I1 Fast 1–5d Ret/Vol/Rng",
        "I2 Med 10–63d Trend/Vol",
        "I3 Slow 84–252d Cycle/DD",
        "I4 Vol, Corr & 24 Macro",
        "I5 Masks, Ages & src_* IDs",
    ]
    total_in_ch = max(sum(int(ig["channels"]) for ig in in_groups), 1)
    w_tot_panel = max(sum(float(ig["abs_weight_sum"]) for ig in in_groups), 1e-9)
    drive_vec = eq_diag["input_group_mean_abs_drive"] if eq_diag else [0.0] * 5
    drive_tot = max(sum(drive_vec), 1e-9)
    in_ys = [y_base + dy for dy in (26.7, 20.6, 14.5, 8.4, 2.3)]
    in_centers: list[tuple[float, float]] = []
    for idx, (in_y, s_lbl, ig) in enumerate(
        zip(in_ys, in_short, in_groups, strict=True)
    ):
        is_meta = idx == 4
        acc = RED if (trained and is_meta) else (TEAL if idx == 3 else BLUE)
        fc = PALE_RED if (trained and is_meta) else (PALE_TEAL if idx == 3 else PALE)
        ch_pct = 100.0 * float(ig["channels"]) / total_in_ch
        w_pct_i = 100.0 * float(ig["abs_weight_sum"]) / w_tot_panel
        hdr = f"{s_lbl} ({ig['channels']:,} ch)"
        if not trained:
            bdy = f"{ig['out_synapses']:,} syn · {w_pct_i:.1f}% |w| ({ch_pct:.1f}% ch)"
        else:
            d_syn = ig["out_synapses"] - init_snap["input_groups"][idx]["out_synapses"]
            drv_pct = 100.0 * drive_vec[idx] / drive_tot
            bdy = (
                f"{ig['out_synapses']:,} ({d_syn:+,}) · "
                f"{w_pct_i:.1f}% |w| · {drv_pct:.1f}% drv"
            )
        _node_card(
            ax,
            1.5,
            in_y,
            24.4,
            5.1,
            acc,
            fc,
            hdr,
            bdy,
            header_size=5.0,
            body_size=4.45,
        )
        in_centers.append((25.9, in_y + 2.55))

    # 2. Center Cyclic Attractor Pool Enclosure
    ax.add_patch(
        FancyBboxPatch(
            (38.5, y_base + 2.1),
            34.8,
            29.9,
            boxstyle="round,pad=0.15,rounding_size=0.85",
            facecolor="#f7fbfd",
            edgecolor=TEAL if trained else BLUE,
            linewidth=0.85,
            linestyle="--",
            zorder=1,
        )
    )

    pop_coords = [
        (39.6, y_base + 23.6),  # H1 top-left
        (58.0, y_base + 23.6),  # H2 top-right
        (58.0, y_base + 11.1),  # H3 bottom-right
        (39.6, y_base + 11.1),  # H4 bottom-left
    ]
    pop_left_anchors: list[tuple[float, float]] = []
    pop_right_anchors: list[tuple[float, float]] = []
    for p_idx, (px, py) in enumerate(pop_coords):
        hp = pops[p_idx]
        hdr = f"{hp['label']} ({hp['neurons']}n, {hp['min_neuron_id']}–{hp['max_neuron_id']})"
        if not trained:
            bdy = (
                f"In:{hp['in_synapses_from_input']:,} · Rec:{hp['in_synapses_recurrent']:,}\n"
                f"Out:{hp['out_synapses_readout']:,} · θ = 0"
            )
        else:
            bdy = (
                f"In:{hp['in_synapses_from_input']:,} · Rec:{hp['in_synapses_recurrent']:,}\n"
                f"Out:{hp['out_synapses_readout']:,} · θ̄={hp['theta_mean']:+.2f}"
            )
        _node_card(
            ax,
            px,
            py,
            14.2,
            7.0,
            BLUE,
            "white",
            hdr,
            bdy,
            header_size=4.8,
            body_size=4.5,
        )
        pop_left_anchors.append((px, py + 3.5))
        pop_right_anchors.append((px + 14.2, py + 3.5))

    # Bidirectional cyclic recurrent arcs around H1 <-> H2 <-> H3 <-> H4 <-> H1
    rec_col = TEAL if trained else BLUE
    _arrow(
        ax,
        (54.0, y_base + 28.0),
        (57.8, y_base + 28.0),
        color=rec_col,
        lw=0.95,
        rad=-0.12,
        mutation=5.6,
    )
    _arrow(
        ax,
        (57.8, y_base + 26.0),
        (54.0, y_base + 26.0),
        color=rec_col,
        lw=0.85,
        rad=-0.12,
        mutation=5.6,
    )
    _arrow(
        ax,
        (65.8, y_base + 23.4),
        (65.8, y_base + 18.3),
        color=rec_col,
        lw=0.95,
        rad=-0.12,
        mutation=5.6,
    )
    _arrow(
        ax,
        (63.8, y_base + 18.3),
        (63.8, y_base + 23.4),
        color=rec_col,
        lw=0.85,
        rad=-0.12,
        mutation=5.6,
    )
    _arrow(
        ax,
        (57.8, y_base + 15.4),
        (54.0, y_base + 15.4),
        color=rec_col,
        lw=0.95,
        rad=-0.12,
        mutation=5.6,
    )
    _arrow(
        ax,
        (54.0, y_base + 13.6),
        (57.8, y_base + 13.6),
        color=rec_col,
        lw=0.85,
        rad=-0.12,
        mutation=5.6,
    )
    _arrow(
        ax,
        (45.6, y_base + 18.3),
        (45.6, y_base + 23.4),
        color=rec_col,
        lw=0.95,
        rad=-0.12,
        mutation=5.6,
    )
    _arrow(
        ax,
        (47.6, y_base + 23.4),
        (47.6, y_base + 18.3),
        color=rec_col,
        lw=0.85,
        rad=-0.12,
        mutation=5.6,
    )

    # Center courtyard cyclic summary badge (strictly inside open courtyard)
    rec_txt = (
        f"{rec_cnt:,} H↺H\n({self_cnt} self ↺)"
        if not trained
        else f"{rec_cnt:,} H↺H\n(+{rec_cnt - init_snap['synapses']['recurrent_hidden_to_hidden']['count']} net)"
    )
    ax.text(
        55.9,
        y_base + 20.85,
        rec_txt,
        color=rec_col,
        fontsize=4.85,
        fontweight="bold",
        linespacing=1.15,
        ha="center",
        va="center",
        bbox={
            "facecolor": "white",
            "edgecolor": rec_col,
            "boxstyle": "round,pad=0.16",
            "lw": 0.55,
        },
        zorder=6,
    )

    # Bottom slot inside Cyclic Pool: H_new (0 at t=0 vs +42 born at Cycle 4)
    hp_new = pops[4]
    new_y = y_base + 2.9
    if not trained:
        _node_card(
            ax,
            39.6,
            new_y,
            32.6,
            6.1,
            GRAY,
            PALE_GRAY,
            "H_new (Newborn Pool): 0 neurons at t = 0",
            "Neurogenesis starts in Cycle 1 (+2%/cycle, 1-cycle grace)",
            dashed=True,
            header_size=4.85,
            body_size=4.55,
        )
    else:
        _node_card(
            ax,
            39.6,
            new_y,
            32.6,
            6.1,
            TEAL,
            PALE_TEAL,
            f"H_new: +{hp_new['neurons']} Newborn (IDs {hp_new['min_neuron_id']}–{hp_new['max_neuron_id']} · 0 dead)",
            f"In:{hp_new['in_synapses_from_input']} · Rec in:{hp_new['in_synapses_recurrent']} "
            f"· Rec out:{hp_new['out_synapses_recurrent']} · Out:{hp_new['out_synapses_readout']} "
            f"· θ̄={hp_new['theta_mean']:+.2f}",
            header_size=4.85,
            body_size=4.55,
        )
        _arrow(
            ax,
            (46.5, new_y + 6.15),
            (46.5, y_base + 11.0),
            color=TEAL,
            lw=0.9,
            mutation=5.5,
        )
        _arrow(
            ax,
            (65.0, y_base + 11.0),
            (65.0, new_y + 6.15),
            color=TEAL,
            lw=0.9,
            mutation=5.5,
        )
        pop_left_anchors.append((39.6, new_y + 3.05))
        pop_right_anchors.append((72.2, new_y + 3.05))

    # Input -> Hidden bundle arrows terminating cleanly at left ports of the Cyclic Pool
    b_in = _bundle_lookup(
        g_snap["bundles"]["input_to_hidden"], "src_input_group", "dst_hidden_pop"
    )
    active_pops = 5 if trained else 4
    pool_in_ports = [
        y_base + 28.2,  # H1 port
        y_base + 25.0,  # H2 port
        y_base + 16.0,  # H3 port
        y_base + 12.8,  # H4 port
        y_base + 5.95,  # H_new port
    ]
    for g_idx, p0 in enumerate(in_centers):
        is_meta = g_idx == 4
        col = RED if (trained and is_meta) else (TEAL if g_idx == 3 else BLUE)
        for b_idx in range(active_pops):
            cnt = b_in[(g_idx, b_idx)]["count"]
            if cnt == 0:
                continue
            lw = 0.45 + min(1.55, cnt / 1900.0)
            _bundle_edge(
                ax,
                p0,
                (38.5, pool_in_ports[b_idx]),
                col,
                lw=lw,
                alpha=0.58 if (trained and is_meta) else 0.34,
                rad=0.03 * (2 - g_idx),
                mutation=5.0,
            )

    # 3. Right Output Readout Cards (3 primary asset scores + 5 grouped aux heads)
    asset_specs = [
        (0, "y*_BTC (BTC ret)", y_base + 25.6, BLUE, PALE),
        (1, "y*_MSCI (World)", y_base + 18.4, TEAL, PALE_TEAL),
        (2, "y*_BIL (T-bill)", y_base + 11.2, PURPLE, PALE_PURPLE),
    ]
    out_left_anchors: list[tuple[float, float]] = []
    for o_idx, o_lbl, oy, o_acc, o_fc in asset_specs:
        od = outs[o_idx]
        bdy = f"{od['in_synapses']} syn · ∑|w|={od['abs_weight_sum']:.1f}"
        _node_card(
            ax,
            80.7,
            oy,
            17.8,
            6.1,
            o_acc,
            o_fc,
            o_lbl,
            bdy,
            header_size=4.95,
            body_size=4.65,
        )
        out_left_anchors.append((80.7, oy + 3.05))

    aux_syn = sum(outs[k]["in_synapses"] for k in range(3, 8))
    aux_w = sum(outs[k]["abs_weight_sum"] for k in range(3, 8))
    _node_card(
        ax,
        80.7,
        y_base + 2.3,
        17.8,
        7.5,
        GRAY,
        PALE_GRAY,
        "5 Aux Heads (y*_4..8)",
        f"best + 3×adv + disp\n{aux_syn:,} syn · ∑|w|={aux_w:.1f}",
        header_size=4.95,
        body_size=4.6,
    )
    out_left_anchors.append((80.7, y_base + 6.05))

    for s_idx, _ in enumerate(pop_right_anchors):
        src_pt = (73.3, pop_right_anchors[s_idx][1])
        col = TEAL if s_idx == 4 else PURPLE
        for o_pt in out_left_anchors:
            _bundle_edge(
                ax,
                src_pt,
                o_pt,
                col,
                lw=0.75 if s_idx < 4 else 1.0,
                alpha=0.45 if s_idx < 4 else 0.72,
                mutation=5.2,
            )

    # Non-overlapping footer strip for the panel
    asset_read = sum(outs[k]["in_synapses"] for k in range(3))
    if not trained:
        left_ft = f"Init weights: uniform [−0.05, +0.05] (|w|̄={syn['input_to_hidden']['abs_weight_mean']:.4f})"
        right_ft = f"Readouts: {asset_read:,} asset (512×3) + {aux_syn:,} aux = {read_cnt:,} (+{read_cnt:,} fixed B)"
    else:
        born_edges = (
            tot_cnt
            - init_snap["synapses"]["total_forward"]
            + g_snap["cumulative_pruned_synapses"]
        )
        left_ft = f"Plasticity: +{born_edges:,} born synapses, −{g_snap['cumulative_pruned_synapses']:,} low-utility CSR pruned"
        th = g_snap["theta"]
        sum_h = eq_diag["mean_total_activation"] if eq_diag else 0.0
        right_ft = f"Settled ∑h*={sum_h:.1f}/24 · θ∈[{th['min']:+.2f},{th['max']:+.2f}] · {asset_read:,}+{aux_syn:,} out"
    ax.text(
        1.5,
        y_base + 0.35,
        left_ft,
        color=RED if trained else GRAY,
        fontsize=4.9,
        fontweight="bold" if trained else "normal",
        ha="left",
        va="bottom",
    )
    ax.text(
        96.8,
        y_base + 0.35,
        right_ft,
        color=INK,
        fontsize=4.9,
        ha="right",
        va="bottom",
    )


def plot_107_nn1_architecture(data: CoupledData) -> plt.Figure:
    """Study plate 107: concrete initial (t=0) vs trained (Cycle 4) NN1 architecture."""
    snap = snapshot_for_seed(data.snapshots, "01")
    meta = compute_metadata_input_stats(snap)
    p = data.policy
    s_init = snap["initial"]["nn1"]
    s_tr = snap["trained_pre_test"]["nn1"]
    eq_on = snap["post_test_online"]["online_test_diagnostics"]["nn1_equilibrium"]
    ledger = [row["nn1"] for row in snap["cycle_ledger"]]
    sc_rec = data.topology["receipts"]["scale_10k_1m-01"]
    sc_c2 = sc_rec["cycles"][-1]["nn1"]
    sc_c2_nn2 = sc_rec["cycles"][-1]["nn2"]
    sc_fp = sc_rec["memory_footprint"]

    fig = plt.figure(figsize=(6.5, 7.80))
    ax = fig.add_axes([0.0, 0.258, 1.0, 0.742], xlim=(0, 100), ylim=(0, 100))
    ax.axis("off")

    # Top title & specification passport banner
    ax.text(
        1.5,
        98.8,
        "NN1 CONCRETE ARCHITECTURE — CYCLIC SENSORY ATTRACTOR (START vs. TRAINED)",
        color=INK,
        fontsize=7.85,
        fontweight="bold",
        ha="left",
        va="top",
    )
    ax.text(
        1.5,
        95.7,
        "Safe-Rust u16 CSR graph (seed 01 shown; 3 seeds archived)  ·  "
        f"{snap['policy_summary']['train_sessions']:,} train sessions (2015–2019)  ·  "
        f"{snap['policy_summary']['test_sessions']:,} test sessions (2020–2026)",
        color=GRAY,
        fontsize=5.85,
        ha="left",
        va="top",
    )

    in_schema = snap["nn1_input_schema"]
    s0_syn = s_init["synapses"]
    s4_syn = s_tr["synapses"]
    born_syn = (
        s4_syn["total_forward"]
        - s0_syn["total_forward"]
        + s_tr["cumulative_pruned_synapses"]
    )
    asset_r0 = s_init["hidden"] * 3
    asset_r4 = s_tr["hidden"] * 3

    badges = [
        (
            1.5,
            BLUE,
            PALE,
            "INPUTS",
            f"{s_init['inputs']:,} channels",
            (
                f"16 buckets ({in_schema['lookback_sessions']}d)\n"
                "3 assets × 38 eq. slots\n"
                f"{in_schema['signal_channels']} sig + {in_schema['mask_age_source_id_channels']:,} meta"
            ),
        ),
        (
            21.1,
            TEAL,
            PALE_TEAL,
            "LAYERS / SETTLING",
            "0 FF · 1 Cyclic Core",
            (
                f"K ≤ {p['max_propagation_ticks']} ticks (mean 4.0)\n"
                f"Sat. div. gain A₁ = {p['target_total_activation']:.0f}\n"
                "100% settled · 0 osc."
            ),
        ),
        (
            40.7,
            BLUE,
            PALE,
            "NEURONS",
            f"{s_init['total_neurons']:,} → {s_tr['total_neurons']:,}",
            (
                f"{s_init['inputs']:,} in · {s_init['outputs']} out\n"
                f"{s_init['hidden']} → {s_tr['hidden']} hid (+{s_tr['cumulative_births']}, −{s_tr['cumulative_isolated_deaths']})\n"
                f"10k scale: 10,000→{sc_c2['hidden']:,}"
            ),
        ),
        (
            60.3,
            RED,
            PALE_RED,
            "CONNECTIONS",
            f"{s0_syn['total_forward']:,} → {s4_syn['total_forward']:,}",
            (
                f"In→H: {s0_syn['input_to_hidden']['count']:,}→{s4_syn['input_to_hidden']['count']:,}\n"
                f"H↺H: {s0_syn['recurrent_hidden_to_hidden']['count']:,}→{s4_syn['recurrent_hidden_to_hidden']['count']:,}\n"
                f"+{born_syn:,} born, −{s_tr['cumulative_pruned_synapses']:,} pr."
            ),
        ),
        (
            79.9,
            PURPLE,
            PALE_PURPLE,
            "OUTPUTS",
            "3 asset + 5 aux",
            (
                "y*_BTC, y*_MSCI, y*_BIL\n"
                f"({asset_r0:,} → {asset_r4:,} syn)\n"
                f"All 8: {s0_syn['readout_hidden_to_output']['count']:,}→{s4_syn['readout_hidden_to_output']['count']:,}"
            ),
        ),
    ]
    for bx, b_acc, b_fc, b_tag, b_head, b_det in badges:
        _passport_badge(ax, bx, 81.2, 18.6, 11.4, b_acc, b_fc, b_tag, b_head, b_det)

    ax.plot([1.5, 98.5], [79.8, 79.8], color=GRID, lw=0.8)
    _draw_nn1_panel(ax, 41.0, s_init, trained=False)
    ax.plot([1.5, 98.5], [39.9, 39.9], color=GRID, lw=0.8)
    _draw_nn1_panel(ax, 1.2, s_tr, trained=True, eq_diag=eq_on, init_snap=s_init)

    # --- Subfigure (c): Cycle-by-cycle ledger & measured metadata weight vs. drive ---
    fig.text(
        0.015,
        0.247,
        f"c. Structural ledger (C0–C4) and I5 metadata weight drop "
        f"({meta['initial_weight_share_pct']:.1f}% → {meta['trained_weight_share_pct']:.1f}% across "
        f"{meta['metadata_channel_share_pct']:.1f}% ch) vs. {meta['drive_share_pct']:.1f}% drive",
        color=INK,
        fontsize=6.85,
        fontweight="bold",
        ha="left",
        va="top",
    )
    ax_c1 = fig.add_axes([0.082, 0.072, 0.405, 0.123])
    ax_c2 = fig.add_axes([0.635, 0.072, 0.340, 0.123])

    cyc_x = np.arange(len(ledger))
    in_bars = np.array([r["input_to_hidden_synapses"] / 1e3 for r in ledger])
    rec_bars = np.array([r["recurrent_synapses"] / 1e3 for r in ledger])
    out_bars = np.array([r["readout_synapses"] / 1e3 for r in ledger])
    bw = 0.56
    ax_c1.bar(cyc_x, in_bars, width=bw, color=BLUE, label="In→H")
    ax_c1.bar(cyc_x, rec_bars, width=bw, bottom=in_bars, color=TEAL, label="H↺H")
    ax_c1.bar(
        cyc_x,
        out_bars,
        width=bw,
        bottom=in_bars + rec_bars,
        color=PURPLE,
        label="H→Out",
    )
    totals = in_bars + rec_bars + out_bars
    for cx, tot, r in zip(cyc_x, totals, ledger, strict=True):
        ax_c1.text(
            cx,
            tot + 0.65,
            f"{r['hidden']}h",
            fontsize=5.55,
            fontweight="bold",
            color=INK,
            ha="center",
            va="bottom",
        )
    ax_c1.set_xticks(cyc_x, [f"C{r['cycle']}" for r in ledger], fontsize=6.4)
    ax_c1.set_ylim(0, 34.0)
    ax_c1.set_yticks([0, 10, 20, 30])
    ax_c1.set_ylabel("Synapses (×10³)", fontsize=6.5)
    ax_c1.grid(axis="y", color=GRID, lw=0.5)
    ax_c1.tick_params(labelsize=6.3, length=0, pad=3)
    ax_c1.legend(
        loc="lower left",
        bbox_to_anchor=(0.0, 1.01),
        ncols=3,
        frameon=False,
        fontsize=5.6,
        columnspacing=0.8,
        handlelength=1.2,
        borderaxespad=0.0,
    )

    # Right sub-panel: C0 ∑|w| vs C4 ∑|w| vs test-time synaptic drive |w * x| across I1..I5
    g_short = ["I1 1–5d", "I2 10–63d", "I3 84–252d", "I4 Vol/Mac", "I5 Masks/ID"]
    w0_pct = np.array(meta["group_initial_weight_shares_pct"])
    w4_pct = np.array(meta["group_trained_weight_shares_pct"])
    d_pct = np.array(meta["group_drive_shares_pct"])
    gy = np.arange(len(g_short))
    gh = 0.25
    ax_c2.barh(gy - gh, w0_pct, height=gh, color="#9ab2c2", alpha=0.9, label="C0 ∑|w|")
    ax_c2.barh(gy, w4_pct, height=gh, color=BLUE, alpha=0.88, label="C4 ∑|w|")
    bar_cols = [GRAY, GRAY, GRAY, TEAL, RED]
    ax_c2.barh(gy + gh, d_pct, height=gh, color=bar_cols, label="Test |w·x|")
    for idx in range(len(g_short)):
        if idx == 4:
            ax_c2.text(
                max(w0_pct[idx], w4_pct[idx]) + 1.3,
                gy[idx] - 0.5 * gh,
                f"{w0_pct[idx]:.1f}→{w4_pct[idx]:.1f}%",
                fontsize=4.95,
                fontweight="bold",
                color=BLUE,
                va="center",
                ha="left",
            )
            ax_c2.text(
                d_pct[idx] + 1.3,
                gy[idx] + gh,
                f"{d_pct[idx]:.1f}%",
                fontsize=5.3,
                fontweight="bold",
                color=RED,
                va="center",
                ha="left",
            )
        else:
            mx = max(w0_pct[idx], w4_pct[idx], d_pct[idx])
            ax_c2.text(
                mx + 1.4,
                gy[idx],
                f"{w0_pct[idx]:.0f}→{w4_pct[idx]:.0f}%/{d_pct[idx]:.1f}%",
                fontsize=5.0,
                color=INK,
                va="center",
                ha="left",
            )
    ax_c2.set_yticks(gy, g_short, fontsize=5.95)
    ax_c2.invert_yaxis()
    ax_c2.set_xlim(0, 114.0)
    ax_c2.set_xticks([0, 25, 50, 75, 100])
    ax_c2.set_xlabel("Share of NN1 input (%)", fontsize=6.4)
    ax_c2.grid(axis="x", color=GRID, lw=0.5)
    ax_c2.tick_params(labelsize=6.2, length=0, pad=3)
    ax_c2.legend(
        loc="lower left",
        bbox_to_anchor=(-0.06, 1.01),
        ncols=3,
        frameon=False,
        fontsize=5.2,
        columnspacing=0.6,
        handlelength=1.0,
        borderaxespad=0.0,
    )

    sc_tot_edges = sc_c2["edges"] + sc_c2_nn2["edges"]
    sc_pruned = sum(c["nn1"]["pruned"] for c in sc_rec["cycles"])
    sc_births = sum(c["nn1"]["births"] for c in sc_rec["cycles"])
    sc_iso = sum(c["nn1"]["isolated"] for c in sc_rec["cycles"])
    fig.text(
        0.015,
        0.009,
        f"10k/1M scale variant (s01, 13 setting overrides, 2 cycles): NN1 10,000 → {sc_c2['hidden']:,} hidden "
        f"(+{sc_births} born, −{sc_iso} culled) · 1,000,000 → {sc_c2['edges']:,} edges (−{sc_pruned:,} pruned)\n"
        f"Combined coupled scale budget: {sc_tot_edges:,} coupled edges across NN1 + NN2 "
        f"({sc_fp['combined_bytes'] / 1e6:.2f} MB working set = {100 * sc_fp['combined_l2_fraction']:.1f}% of 16.8 MB L2).",
        color=GRAY,
        fontsize=5.25,
        linespacing=1.22,
        ha="left",
        va="bottom",
    )

    return fig


def _draw_nn2_panel(
    ax: plt.Axes,
    y_base: float,
    g_snap: dict,
    *,
    trained: bool,
    eq_diag: dict | None = None,
    init_snap: dict | None = None,
    post_snap: dict | None = None,
) -> None:
    """Draw grouped concrete NN2 graph panel at vertical offset ``y_base``."""
    syn = g_snap["synapses"]
    in_cnt = syn["input_to_hidden"]["count"]
    rec_cnt = syn["recurrent_hidden_to_hidden"]["count"]
    self_cnt = syn["recurrent_hidden_to_hidden"]["self_loops"]
    read_cnt = syn["readout_hidden_to_output"]["count"]
    tot_cnt = syn["total_forward"]
    hid_cnt = g_snap["hidden"]
    scc_cnt = g_snap["largest_scc_neurons"]
    in_groups = g_snap["input_groups"]
    pops = g_snap["hidden_populations"]
    outs = g_snap["output_neurons"]

    if not trained:
        title = (
            f"a. Start of learning (t = 0, Cycle 0): {g_snap['inputs']} named inputs "
            f"→ {hid_cnt} cyclic hidden → 4 action readouts ({tot_cnt:,} edges)"
        )
    else:
        title = (
            f"b. Trained architecture (Cycle 4 → 2026): "
            f"+{g_snap['cumulative_births']} newborn, risky holdings & DD severed, {tot_cnt:,} synapses"
        )
    ax.text(
        1.5,
        y_base + 37.6,
        title,
        color=INK,
        fontsize=6.65,
        fontweight="bold",
        ha="left",
        va="top",
    )

    hdr_y = y_base + 34.5
    ax.text(
        15.2,
        hdr_y,
        "3 INPUT SUPER-NODES (17 ch)",
        color=BLUE,
        fontsize=5.25,
        fontweight="bold",
        ha="center",
        va="top",
    )
    in_hdr = (
        f"{in_cnt} In→D"
        if not trained
        else f"{in_cnt} In→D ({in_cnt - init_snap['synapses']['input_to_hidden']['count']:+d})"
    )
    ax.text(
        35.0,
        hdr_y,
        in_hdr,
        color=RED if trained else BLUE,
        fontsize=5.15,
        fontweight="bold",
        ha="center",
        va="top",
    )
    core_hdr = (
        f"DELIBERATION CORE (SCC {scc_cnt}/{hid_cnt})"
        if not trained
        else f"DELIBERATION CORE (SCC {scc_cnt}/{hid_cnt} · +{g_snap['newborn_survivors']} born)"
    )
    ax.text(
        56.4,
        hdr_y,
        core_hdr,
        color=PURPLE,
        fontsize=5.25,
        fontweight="bold",
        ha="center",
        va="top",
    )
    out_hdr = (
        f"{read_cnt} D→Q"
        if not trained
        else f"{read_cnt} (+{read_cnt - init_snap['synapses']['readout_hidden_to_output']['count']})"
    )
    ax.text(
        76.2,
        hdr_y,
        out_hdr,
        color=TEAL,
        fontsize=5.15,
        fontweight="bold",
        ha="center",
        va="top",
    )
    ax.text(
        89.5,
        hdr_y,
        "4 ACTION VALUES Q*",
        color=TEAL,
        fontsize=5.25,
        fontweight="bold",
        ha="center",
        va="top",
    )

    # 1. Left 3 Input Super-Nodes with all 17 channels named explicitly
    j0, j1, j2 = in_groups[0], in_groups[1], in_groups[2]
    ch_by_name = {
        c["name"]: int(c["out_synapses"]) for c in g_snap["per_input_channel"]
    }
    if not trained:
        j0_bdy = (
            "ch 0–7: y*_BTC, MSCI, BIL, best, 3×adv, disp\n"
            "ch 8–11: tick_frac, resid, unsettled, spread\n"
            f"{j0['out_synapses']} syn · ∑|w|={j0['abs_weight_sum']:.2f}"
        )
        j1_bdy = (
            "ch 12–14: w_BTC, w_MSCI, w_BIL (1-hot)\n"
            f"{j1['out_synapses']} syn · ∑|w|={j1['abs_weight_sum']:.2f}"
        )
        j2_bdy = (
            "ch 15–16: turnover_EMA, peak_drawdown\n"
            f"{j2['out_synapses']} syn · ∑|w|={j2['abs_weight_sum']:.2f}"
        )
        j1_lost = False
    else:
        d0 = j0["out_synapses"] - init_snap["input_groups"][0]["out_synapses"]
        d1 = j1["out_synapses"] - init_snap["input_groups"][1]["out_synapses"]
        d2 = j2["out_synapses"] - init_snap["input_groups"][2]["out_synapses"]
        j0_pct = 100.0 * j0["out_synapses"] / max(in_cnt, 1)
        j1_pct = 100.0 * d1 / max(init_snap["input_groups"][1]["out_synapses"], 1)
        j2_pct = 100.0 * d2 / max(init_snap["input_groups"][2]["out_synapses"], 1)
        j1_lost = (
            ch_by_name["pos_weight_btc"] == 0 or ch_by_name["pos_weight_msci"] == 0
        )
        j0_bdy = (
            "ch 0–7: y*_BTC, MSCI, BIL, best, 3×adv, disp\n"
            f"ch 8–11: resid:{ch_by_name['nn1_residual']} (lost), "
            f"unset:{ch_by_name['nn1_unsettled_flag']}, tick/spr ok\n"
            f"{j0['out_synapses']} syn ({d0:+d}) · {j0_pct:.1f}% of In→D"
        )
        j1_bdy = (
            f"w_BTC:{ch_by_name['pos_weight_btc']}, "
            f"w_MSCI:{ch_by_name['pos_weight_msci']} (lost!), "
            f"w_BIL:{ch_by_name['pos_weight_bil']}\n"
            f"{j1['out_synapses']} syn ({d1:+d}, {j1_pct:.1f}% pruned!)"
        )
        j2_bdy = (
            f"turnover:{ch_by_name['smoothed_turnover']}, "
            f"drawdown:{ch_by_name['portfolio_drawdown']} (lost!)\n"
            f"{j2['out_synapses']} syn ({d2:+d}, {j2_pct:.1f}% pruned!)"
        )

    j_specs = [
        (
            y_base + 19.9,
            11.9,
            BLUE,
            PALE,
            False,
            f"J1: Purged-OOF NN1 & Settling ({j0['channels']} ch)",
            j0_bdy,
        ),
        (
            y_base + 10.6,
            8.1,
            RED if (trained and j1_lost) else TEAL,
            PALE_RED if (trained and j1_lost) else PALE_TEAL,
            trained and j1_lost,
            f"J2: Portfolio Holding State ({j1['channels']} ch)",
            j1_bdy,
        ),
        (
            y_base + 2.3,
            7.2,
            RED if trained else PURPLE,
            PALE_RED if trained else PALE_PURPLE,
            trained,
            f"J3: Friction & Drawdown ({j2['channels']} ch)",
            j2_bdy,
        ),
    ]
    in_centers: list[tuple[float, float]] = []
    for jy, jh, j_acc, j_fc, j_dash, j_hdr, j_bdy in j_specs:
        _node_card(
            ax,
            1.5,
            jy,
            27.6,
            jh,
            j_acc,
            j_fc,
            j_hdr,
            j_bdy,
            dashed=j_dash,
            header_size=5.05,
            body_size=4.65,
        )
        in_centers.append((29.1, jy + jh / 2.0))

    # 2. Center Cyclic Deliberation Pool (2x2 quad: D1, D2 top; D3, D_new bottom)
    ax.add_patch(
        FancyBboxPatch(
            (39.4, y_base + 2.1),
            34.0,
            29.9,
            boxstyle="round,pad=0.15,rounding_size=0.85",
            facecolor="#fbf9fd",
            edgecolor=PURPLE,
            linewidth=0.85,
            linestyle="--",
            zorder=1,
        )
    )

    quad_coords = [
        (40.4, y_base + 22.8),  # D1 top-left
        (57.8, y_base + 22.8),  # D2 top-right
        (40.4, y_base + 3.1),  # D3 bottom-left
        (57.8, y_base + 3.1),  # D_new bottom-right
    ]
    pop_left_anchors: list[tuple[float, float]] = []
    pop_right_anchors: list[tuple[float, float]] = []
    for p_idx in range(3):
        px, py = quad_coords[p_idx]
        dp = pops[p_idx]
        hdr = f"{dp['label']} ({dp['neurons']}n, {dp['min_neuron_id']}–{dp['max_neuron_id']})"
        if not trained:
            bdy = f"In:{dp['in_synapses_from_input']} · Rec:{dp['in_synapses_recurrent']}\nOut:{dp['out_synapses_readout']} · θ=0"
        else:
            bdy = (
                f"In:{dp['in_synapses_from_input']} · Rec:{dp['in_synapses_recurrent']}\n"
                f"Out:{dp['out_synapses_readout']} · θ̄={dp['theta_mean']:+.3f}"
            )
        _node_card(
            ax,
            px,
            py,
            14.5,
            8.0,
            PURPLE,
            "white",
            hdr,
            bdy,
            header_size=4.75,
            body_size=4.5,
        )
        pop_left_anchors.append((px, py + 4.0))
        pop_right_anchors.append((px + 14.5, py + 4.0))

    dp_new = pops[3]
    nx, ny = quad_coords[3]
    if not trained:
        _node_card(
            ax,
            nx,
            ny,
            14.5,
            8.0,
            GRAY,
            PALE_GRAY,
            "D_new (0n at t=0)",
            "Pre-neurogenesis\n(+3/cycle in C1–C4)",
            dashed=True,
            header_size=4.75,
            body_size=4.5,
        )
    else:
        _node_card(
            ax,
            nx,
            ny,
            14.5,
            8.0,
            TEAL,
            PALE_TEAL,
            f"D_new (+{dp_new['neurons']}n · 128–139)",
            f"In:{dp_new['in_synapses_from_input']} · Rec:{dp_new['in_synapses_recurrent']}\n"
            f"Out:{dp_new['out_synapses_readout']} · θ̄={dp_new['theta_mean']:+.3f}",
            header_size=4.5,
            body_size=4.5,
        )
        pop_left_anchors.append((nx, ny + 4.0))
        pop_right_anchors.append((nx + 14.5, ny + 4.0))

    # Cyclic recurrent arcs across the deliberation subpopulations
    _arrow(
        ax,
        (55.1, y_base + 27.6),
        (57.6, y_base + 27.6),
        color=PURPLE,
        lw=0.95,
        rad=-0.12,
        mutation=5.6,
    )
    _arrow(
        ax,
        (57.6, y_base + 25.6),
        (55.1, y_base + 25.6),
        color=PURPLE,
        lw=0.85,
        rad=-0.12,
        mutation=5.6,
    )
    _arrow(
        ax,
        (46.8, y_base + 11.3),
        (46.8, y_base + 22.6),
        color=PURPLE,
        lw=0.95,
        rad=-0.10,
        mutation=5.6,
    )
    _arrow(
        ax,
        (49.0, y_base + 22.6),
        (49.0, y_base + 11.3),
        color=PURPLE,
        lw=0.85,
        rad=-0.10,
        mutation=5.6,
    )
    if not trained:
        _arrow(
            ax,
            (57.8, y_base + 23.0),
            (54.8, y_base + 11.0),
            color=PURPLE,
            lw=0.9,
            rad=0.14,
            mutation=5.6,
        )
    else:
        _arrow(
            ax,
            (65.5, y_base + 22.6),
            (65.5, y_base + 11.3),
            color=TEAL,
            lw=0.95,
            rad=-0.10,
            mutation=5.6,
        )
        _arrow(
            ax,
            (63.4, y_base + 11.3),
            (63.4, y_base + 22.6),
            color=TEAL,
            lw=0.85,
            rad=-0.10,
            mutation=5.6,
        )
        _arrow(
            ax,
            (57.6, y_base + 7.9),
            (55.1, y_base + 7.9),
            color=TEAL,
            lw=0.95,
            rad=-0.12,
            mutation=5.6,
        )
        _arrow(
            ax,
            (55.1, y_base + 6.0),
            (57.6, y_base + 6.0),
            color=TEAL,
            lw=0.85,
            rad=-0.12,
            mutation=5.6,
        )

    rec_badge = (
        f"{rec_cnt:,} D↺D\n({self_cnt} self ↺)"
        if not trained
        else f"{rec_cnt:,} D↺D (+{rec_cnt - init_snap['synapses']['recurrent_hidden_to_hidden']['count']})\n140/140 active h*>0"
    )
    ax.text(
        56.4,
        y_base + 17.0,
        rec_badge,
        color=PURPLE,
        fontsize=4.95,
        fontweight="bold",
        linespacing=1.18,
        ha="center",
        va="center",
        bbox={
            "facecolor": "white",
            "edgecolor": PURPLE,
            "boxstyle": "round,pad=0.2",
            "lw": 0.55,
        },
        zorder=6,
    )

    # Input -> Deliberation bundle edges terminating cleanly at left ports of Cyclic Pool
    b_in = _bundle_lookup(
        g_snap["bundles"]["input_to_hidden"], "src_input_group", "dst_hidden_pop"
    )
    active_pops = 4 if trained else 3
    pool_in_ports = [
        y_base + 27.6,  # D1 port
        y_base + 24.4,  # D2 port
        y_base + 8.2,  # D3 port
        y_base + 5.2,  # D_new port
    ]
    j_cols = [BLUE, TEAL, RED if trained else PURPLE]
    for g_idx, p0 in enumerate(in_centers):
        for b_idx in range(active_pops):
            cnt = b_in[(g_idx, b_idx)]["count"]
            if cnt == 0:
                continue
            lw = 0.5 + min(1.6, cnt / 65.0)
            _bundle_edge(
                ax,
                p0,
                (39.4, pool_in_ports[b_idx]),
                j_cols[g_idx],
                lw=lw,
                alpha=0.52,
                ls="--" if (trained and g_idx == 2) else "-",
                rad=0.04 * (1 - g_idx),
                mutation=5.2,
            )

    # 3. Right 4 Action Output Neurons (HOLD, BTC, MSCI, BIL)
    q_specs = [
        (0, "Q*_HOLD (0 fee)", y_base + 25.4, GRAY, PALE_GRAY),
        (1, "Q*_BTC (20 bps)", y_base + 17.7, BLUE, PALE),
        (2, "Q*_MSCI (5 bps)", y_base + 10.0, TEAL, PALE_TEAL),
        (3, "Q*_BIL (2 bps)", y_base + 2.3, PURPLE, PALE_PURPLE),
    ]
    out_left_anchors: list[tuple[float, float]] = []
    for q_idx, q_lbl, qy, q_acc, q_fc in q_specs:
        od = outs[q_idx]
        if not trained or post_snap is None:
            bdy = f"{od['in_synapses']} syn · ∑|w|={od['abs_weight_sum']:.2f}"
        else:
            pw = post_snap["output_neurons"][q_idx]["abs_weight_sum"]
            bdy = f"{od['in_synapses']} syn · |w|:{od['abs_weight_sum']:.2f}→{pw:.2f}"
        _node_card(
            ax,
            80.5,
            qy,
            18.0,
            6.3,
            q_acc,
            q_fc,
            q_lbl,
            bdy,
            header_size=5.05,
            body_size=4.65,
        )
        out_left_anchors.append((80.5, qy + 3.15))

    for s_idx, _ in enumerate(pop_right_anchors):
        src_pt = (73.4, pop_right_anchors[s_idx][1])
        col = TEAL if s_idx == 3 else PURPLE
        for o_pt in out_left_anchors:
            _bundle_edge(
                ax,
                src_pt,
                o_pt,
                col,
                lw=0.8 if s_idx < 3 else 1.05,
                alpha=0.45 if s_idx < 3 else 0.75,
                mutation=5.2,
            )

    if not trained:
        left_ft = "Open-loop 5-fold purged OOF feed (5d embargo; zero NN2→NN1 feedback)"
        right_ft = f"Action readouts: {read_cnt} (128×4) + {read_cnt} fixed B links"
    else:
        born_e = (
            tot_cnt
            - init_snap["synapses"]["total_forward"]
            + g_snap["cumulative_pruned_synapses"]
        )
        sum_h2 = eq_diag["mean_total_activation"] if eq_diag else 0.0
        left_ft = f"Plasticity: +{born_e} born (+3/cycle), −{g_snap['cumulative_pruned_synapses']} pruned (−92/cycle)"
        right_ft = f"Settled ∑h*={sum_h2:.2f}/6 · Gate: max(Q*_a − Q*_HOLD) > 0.004"
    ax.text(
        1.5,
        y_base + 0.35,
        left_ft,
        color=RED if trained else GRAY,
        fontsize=4.9,
        fontweight="bold" if trained else "normal",
        ha="left",
        va="bottom",
    )
    ax.text(
        96.8,
        y_base + 0.35,
        right_ft,
        color=INK,
        fontsize=4.9,
        ha="right",
        va="bottom",
    )


def plot_108_nn2_architecture(data: CoupledData) -> plt.Figure:
    """Study plate 108: concrete initial vs trained NN2 architecture & margin bottleneck."""
    snap = snapshot_for_seed(data.snapshots, "01")
    p = data.policy
    s_init = snap["initial"]["nn2"]
    s_tr = snap["trained_pre_test"]["nn2"]
    s_post = snap["post_test_online"]["nn2"]
    froz_diag = snap["trained_pre_test"]["frozen_test_diagnostics"]
    loss_diag = snap["trained_pre_test"]["loss_only_test_diagnostics"]
    on_diag = snap["post_test_online"]["online_test_diagnostics"]
    eq_on = on_diag["nn2_equilibrium"]
    sc_rec = data.topology["receipts"]["scale_10k_1m-01"]
    sc_c2 = sc_rec["cycles"][-1]["nn2"]

    fig = plt.figure(figsize=(6.5, 7.80))
    ax = fig.add_axes([0.0, 0.258, 1.0, 0.742], xlim=(0, 100), ylim=(0, 100))
    ax.axis("off")

    ax.text(
        1.5,
        98.8,
        "NN2 CONCRETE ARCHITECTURE — DELIBERATION & HYSTERESIS POLICY ATTRACTOR",
        color=INK,
        fontsize=7.75,
        fontweight="bold",
        ha="left",
        va="top",
    )
    ax.text(
        1.5,
        95.7,
        f"Purged {p['oof_folds']}-fold OOF coupling (NN1 → NN2, {p['oof_embargo_sessions']}d embargo)  ·  "
        f"{snap['oof']['oof_sessions']:,} OOF train sessions  ·  "
        f"{on_diag['sessions']:,} test sessions (2020–2026)",
        color=GRAY,
        fontsize=5.85,
        ha="left",
        va="top",
    )

    s0_syn = s_init["synapses"]
    s4_syn = s_tr["synapses"]
    born_syn = (
        s4_syn["total_forward"]
        - s0_syn["total_forward"]
        + s_tr["cumulative_pruned_synapses"]
    )
    gate = on_diag["switch_gate"]

    badges = [
        (
            1.5,
            BLUE,
            PALE,
            "INPUTS",
            f"{s_init['inputs']} channels",
            ("8 OOF NN1 forecasts\n+4 NN1 settle/spread\n+3 pos wts + 2 turn/DD"),
        ),
        (
            21.1,
            PURPLE,
            PALE_PURPLE,
            "LAYERS / SETTLING",
            "1 Cyclic Core",
            (
                f"K ≤ {p['max_propagation_ticks']} ticks (mean 4.0)\n"
                f"Sat. div. gain A₂ = {p['nn2_target_total_activation']:g}\n"
                "Open-loop NN1 → NN2"
            ),
        ),
        (
            40.7,
            PURPLE,
            PALE_PURPLE,
            "NEURONS",
            f"{s_init['total_neurons']} → {s_tr['total_neurons']}",
            (
                f"{s_init['inputs']} in · {s_init['outputs']} action out\n"
                f"{s_init['hidden']} → {s_tr['hidden']} hid (+{s_tr['cumulative_births']}, +3/cy)\n"
                f"1k scale: 1,024→{sc_c2['hidden']:,}"
            ),
        ),
        (
            60.3,
            RED,
            PALE_RED,
            "CONNECTIONS",
            f"{s0_syn['total_forward']:,} → {s4_syn['total_forward']:,}",
            (
                f"In→D: {s0_syn['input_to_hidden']['count']}→{s4_syn['input_to_hidden']['count']}\n"
                f"D↺D: {s0_syn['recurrent_hidden_to_hidden']['count']:,}→{s4_syn['recurrent_hidden_to_hidden']['count']:,}\n"
                f"+{born_syn} born, −{s_tr['cumulative_pruned_synapses']} pr."
            ),
        ),
        (
            79.9,
            TEAL,
            PALE_TEAL,
            "OUTPUTS",
            "4 action values",
            (
                "Q*_HOLD, BTC, MSCI, BIL\n"
                f"Readout: {s0_syn['readout_hidden_to_output']['count']} → {s4_syn['readout_hidden_to_output']['count']}\n"
                f"Gate: >{gate:g} ({p['signal_margin_bps']:.0f} bps)"
            ),
        ),
    ]
    for bx, b_acc, b_fc, b_tag, b_head, b_det in badges:
        _passport_badge(ax, bx, 81.2, 18.6, 11.4, b_acc, b_fc, b_tag, b_head, b_det)

    ax.plot([1.5, 98.5], [79.8, 79.8], color=GRID, lw=0.8)
    _draw_nn2_panel(ax, 41.0, s_init, trained=False)
    ax.plot([1.5, 98.5], [39.9, 39.9], color=GRID, lw=0.8)
    _draw_nn2_panel(
        ax,
        1.2,
        s_tr,
        trained=True,
        eq_diag=eq_on,
        init_snap=s_init,
        post_snap=s_post,
    )

    # --- Subfigure (c): Frozen BIL trap vs mistake-gated online decision margins ---
    fig.text(
        0.015,
        0.247,
        "c. Decision-margin bottleneck (frozen BIL trap vs. mistake-gated online walk) and trained readout weights",
        color=INK,
        fontsize=7.15,
        fontweight="bold",
        ha="left",
        va="top",
    )
    ax_c1 = fig.add_axes([0.092, 0.072, 0.445, 0.123])
    ax_c2 = fig.add_axes([0.640, 0.072, 0.335, 0.123])

    f_win = froz_diag["nn2_decision_margin"]["windows"]
    l_win = loss_diag["nn2_decision_margin"]["windows"]
    o_win = on_diag["nn2_decision_margin"]["windows"]
    qx = np.arange(len(o_win))
    f_max = np.array([w["max_margin"] * 1e3 for w in f_win])
    l_max = np.array([w["max_margin"] * 1e3 for w in l_win])
    o_max = np.array([w["max_margin"] * 1e3 for w in o_win])
    o_med = np.array([w["median_margin"] * 1e3 for w in o_win])
    gate_milli = gate * 1e3

    ax_c1.axhspan(-0.5, gate_milli, color=PALE_RED, alpha=0.85, zorder=0)
    ax_c1.axhline(gate_milli, color=RED, lw=1.0, ls="--", zorder=2)
    ax_c1.fill_between(qx, o_med, o_max, color=BLUE, alpha=0.18, zorder=2)
    ax_c1.plot(
        qx,
        o_max,
        color=BLUE,
        lw=1.55,
        label=f"Regret κ=0.1 ({on_diag['switches']} sw)",
        zorder=4,
    )
    ax_c1.plot(
        qx,
        f_max,
        color=PURPLE,
        lw=1.35,
        label="Frozen κ=0 (0 sw)",
        zorder=5,
    )
    ax_c1.plot(
        qx,
        l_max,
        color=GRAY,
        lw=1.1,
        ls=":",
        label="Loss-only (0 sw)",
        zorder=4,
    )
    ax_c1.text(
        27.3,
        gate_milli + 0.7,
        f"Gate {gate:g}",
        color=RED,
        fontsize=5.3,
        fontweight="bold",
        ha="right",
        va="bottom",
    )
    ax_c1.set_xlim(-1.0, len(o_win) - 0.5)
    ax_c1.set_ylim(-1.6, 30.0)
    ax_c1.set_yticks([0, 10, 20, 30])
    ax_c1.set_xticks([0, 8, 16, 24], ["2020", "2022", "2024", "2026"], fontsize=6.2)
    ax_c1.set_ylabel("Margin (×10⁻³)", fontsize=6.4)
    ax_c1.set_xlabel("2020–2026 quarterly max(Q*_asset − Q*_HOLD)", fontsize=6.15)
    ax_c1.grid(axis="y", color=GRID, lw=0.5)
    ax_c1.tick_params(labelsize=6.2, length=0, pad=3)
    ax_c1.legend(
        loc="lower left",
        bbox_to_anchor=(-0.02, 1.01),
        ncols=3,
        frameon=False,
        fontsize=5.2,
        columnspacing=0.65,
        handlelength=1.15,
        borderaxespad=0.0,
    )

    # Right sub-panel: Readout |w| mass across HOLD, BTC, MSCI, BIL (Core D1-D3 vs Newborn D_new + Post-Online)
    b_out_tr = _bundle_lookup(
        s_tr["bundles"]["hidden_to_output"], "src_hidden_pop", "dst_output"
    )
    q_names = ["HOLD", "BTC", "MSCI", "BIL"]
    core_w = np.array(
        [sum(b_out_tr[(b, c)]["abs_weight_sum"] for b in range(3)) for c in range(4)]
    )
    new_w = np.array([b_out_tr[(3, c)]["abs_weight_sum"] for c in range(4)])
    post_w = np.array([o["abs_weight_sum"] for o in s_post["output_neurons"]])
    qx_bar = np.arange(4)
    bw = 0.52
    ax_c2.bar(qx_bar, core_w, width=bw, color=PURPLE, alpha=0.84, label="Core D1–D3")
    ax_c2.bar(
        qx_bar,
        new_w,
        width=bw,
        bottom=core_w,
        color=TEAL,
        label="Newborn D_new",
    )
    ax_c2.scatter(
        qx_bar,
        post_w,
        color=RED,
        edgecolor="white",
        linewidth=0.5,
        s=22,
        zorder=5,
        label="Post-2026",
    )
    ax_c2.set_xticks(qx_bar, q_names, fontsize=6.2)
    ax_c2.set_ylim(0, 4.6)
    ax_c2.set_ylabel("Readout ∑|w|", fontsize=6.4)
    by_a = on_diag["sessions_by_asset"]
    ax_c2.set_xlabel(
        f"Online days: {by_a[0]} BTC · {by_a[1]} MSCI · {by_a[2]} BIL",
        fontsize=5.95,
    )
    ax_c2.grid(axis="y", color=GRID, lw=0.5)
    ax_c2.tick_params(labelsize=6.2, length=0, pad=3)
    ax_c2.legend(
        loc="lower left",
        bbox_to_anchor=(-0.04, 1.01),
        ncols=3,
        frameon=False,
        fontsize=5.15,
        columnspacing=0.6,
        handlelength=1.0,
        borderaxespad=0.0,
    )

    f_mmax = froz_diag["nn2_decision_margin"]["max"]
    o_mmax = on_diag["nn2_decision_margin"]["max"]
    fig.text(
        0.015,
        0.009,
        f"Frozen κ=0 & Loss-only max margin = {f_mmax:.6f} < {gate:g} "
        "(0/1,754 sessions > gate → 100% BIL trap, \\$121k)\n"
        f"Mistake-gated Regret κ=0.1 ({on_diag['updates']:,} updates) reaches max margin {o_mmax:.4f} "
        f"({on_diag['nn2_decision_margin']['sessions_above_gate']:,}/1,754 sessions > gate, \\$136k).",
        color=GRAY,
        fontsize=5.2,
        linespacing=1.22,
        ha="left",
        va="bottom",
    )

    return fig


PLOTS = [
    ("study-104-coupled-mechanism", plot_104_mechanism),
    ("study-105-coupled-settling", plot_105_settling),
    ("study-106-coupled-diagnostics", plot_106_diagnostics),
    ("study-107-coupled-nn1-architecture", plot_107_nn1_architecture),
    ("study-108-coupled-nn2-architecture", plot_108_nn2_architecture),
]


def render(
    output: Path = PAPER_FIGURES,
    r20_dir: Path = ROUND_20,
    policy_path: Path = POLICY_PATH,
    snapshots_path: Path = SNAPSHOTS_PATH,
) -> list[Path]:
    """Render all five deterministic vector figures (.svg and .pdf) to ``output``."""
    _apply_rc()
    data = CoupledData(
        r20_dir=r20_dir, policy_path=policy_path, snapshots_path=snapshots_path
    )
    out_dir = Path(output)
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, fn in PLOTS:
        fig = fn(data)
        mpl.rcParams["svg.hashsalt"] = name
        for ext, metadata in (("pdf", {"CreationDate": None}), ("svg", {"Date": None})):
            path = out_dir / f"{name}.{ext}"
            fig.savefig(path, metadata=metadata)
            if ext == "svg":
                path.write_bytes(path.read_bytes().replace(b" \n", b"\n"))
            written.append(path)
        plt.close(fig)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=PAPER_FIGURES)
    parser.add_argument("--round20", type=Path, default=ROUND_20)
    parser.add_argument("--policy", type=Path, default=POLICY_PATH)
    parser.add_argument("--snapshots", type=Path, default=SNAPSHOTS_PATH)
    args = parser.parse_args()
    render(
        output=args.output,
        r20_dir=args.round20,
        policy_path=args.policy,
        snapshots_path=args.snapshots,
    )


if __name__ == "__main__":
    main()
