"""Render deterministic vector plates 104-106 for the Round 20 coupled cyclic NN appendix.

Reads all empirical measurements directly from ``research/round-20-coupled-rust/``
and ``configuration/coupled-nn-policy.json``. No model fitting or simulation runs here.
"""

from __future__ import annotations

import argparse
import json
import math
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
    """Frozen Round 20 JSON receipts and policy parameters."""

    def __init__(
        self, r20_dir: Path = ROUND_20, policy_path: Path = POLICY_PATH
    ) -> None:
        self.r20_dir = Path(r20_dir)
        self.policy = json.loads(Path(policy_path).read_bytes())
        self.results = json.loads((self.r20_dir / "results20.json").read_bytes())
        self.ablation = json.loads((self.r20_dir / "ablation20.json").read_bytes())
        self.controls = json.loads((self.r20_dir / "controls20.json").read_bytes())
        self.topology = json.loads((self.r20_dir / "topology20.json").read_bytes())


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


PLOTS = [
    ("study-104-coupled-mechanism", plot_104_mechanism),
    ("study-105-coupled-settling", plot_105_settling),
    ("study-106-coupled-diagnostics", plot_106_diagnostics),
]


def render(
    output: Path = PAPER_FIGURES,
    r20_dir: Path = ROUND_20,
    policy_path: Path = POLICY_PATH,
) -> list[Path]:
    """Render all three deterministic vector figures (.svg and .pdf) to ``output``."""
    _apply_rc()
    data = CoupledData(r20_dir=r20_dir, policy_path=policy_path)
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
    args = parser.parse_args()
    render(output=args.output, r20_dir=args.round20, policy_path=args.policy)


if __name__ == "__main__":
    main()
