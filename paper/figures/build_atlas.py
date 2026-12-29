"""Build the 56 plates of the neural network field guide: each network before and after training.

Usage: build_atlas.py [output directory] or build_atlas.py --export-starts

Every plate states where its two network drawings come from:
  - "Real": the trained state is archived in `research/`, and the cached starting state
    comes from the recorded seed. Only the optional cache export needs PyTorch.
  - "Measured": counts, shares or maps are read from the archived results.
  - "Schematic": the architecture follows the published code, but trained weights or the final
    evolved graph were not archived. Such drawings give all links equal width instead of
    inventing strengths.
  - "Illustrative": correlation links on `study-86` are an illustrative 400-link schematic ring
    because the thresholded industry correlation graph and trained weights were not archived.

Writes `atlas-specs.json`, `study-62-atlas` .. `study-103-atlas`, `study-109-atlas` ..
`study-122-atlas` (PDF and SVG) and the reading copy `atlas-r16.pdf` (two plates per page).
Stops if a text leaves its box, falls below the 6-point printed floor, two texts overlap,
a schematic plate caption omits disclosure, or an output is not a reproducible vector file.
"""

from __future__ import annotations

import json
import math
import re
import sys
import textwrap
import xml.etree.ElementTree as ET
from datetime import date
from itertools import pairwise
from pathlib import Path
from typing import Any

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

mpl.rcParams.update(
    {
        "svg.hashsalt": "nn-atlas",
        "pdf.fonttype": 42,
        "font.family": "DejaVu Sans",
        "text.parse_math": False,
    }
)

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1] / "research"

WIDTH_PT = 468.0
HEIGHT_PT = 288.0
Y_BASE = -5.0  # drawing coordinates run from -5 to 283
MIN_FONT_PT = 6.55  # >= 6.02pt printed at width=92% of 6.5 in textwidth

# Span both cohorts for Round 11 (coins from 2019, Bitcoin from 2020)
# and Round 15 (equities from 1990, coins from 2020).
TEST_PERIODS = {
    **dict.fromkeys(("4", "5", "7", "9", "16", "17", "18", "19"), "2020–2026"),
    "11": "2019–2026",
    **dict.fromkeys(("12", "13", "15"), "1990–2026"),
}

NAVY = "#142F48"
BLUE = "#24639A"
TEAL = "#006C65"
EMERALD = "#0B7A5C"
PURPLE = "#5B2C83"
RUST = "#B44723"
AMBER = "#9A6700"
GREY = "#496174"
MUTED = "#8FA1B0"
PALE_BLUE = "#EEF3F7"
PALE_TEAL = "#EAF5F2"
PALE_PURPLE = "#F5EFFB"
PALE_RUST = "#FDF0EC"
PANEL_BG = "#FAFBFD"
PANEL_BG_MOD = "#FCF9FF"
BORDER_BLUE = "#CFDCE6"
BORDER_PURPLE = "#CBB6E2"
BORDER_TEAL = "#B8DCD4"
WHITE = "#FFFFFF"
SHAPE_COLORS = {
    "linear": BLUE,
    "gated_linear": BLUE,
    "tanh": TEAL,
    "relu": RUST,
    "sin": PURPLE,
    "sin_damped": PURPLE,
    "gaussian": AMBER,
    "softsign": AMBER,
}

PDF_META = {
    "CreationDate": None,
    "ModDate": None,
    "Title": "Neural network field guide: before and after training",
}

# Where a drawing comes from. The first word decides the color of the line on the plate.
EV_SEED = "Real start weights (recorded seed)"
EV_TRAINED = "Real trained weights (archived)"
EV_CODE = "Schematic: random start weights"
EV_LOST = "Schematic: weights not archived"
EV_COUNT = "Measured counts (layout illustrative)"
EV_ILLUST = "Illustrative: graph not archived"

INPUTS_27 = [
    "swing",
    "1 week",
    "1 month",
    "3 months",
    "1 year",
    "1y high",
    "2y high",
    "1m/1y sw",
    "3m/2y sw",
    "sw/median",
    "falls",
    "skew",
    "days high",
    "mkt 1m",
    "mkt 1y",
    "mkt high",
    "mkt swing",
    "correl.",
    "Δ correl.",
    "absorb.",
    "Δ absorb.",
    "turbul.",
    "> 200 d",
    "spread",
    "banks",
    "cyclical",
    "lows",
]


def study_id_for_index(i: int) -> int:
    """Map the card index 0..55 to the figure number 62..103 and 109..122."""
    return (62 + i) if i < 42 else (109 + (i - 42))


def load_empirical_sources() -> dict[str, Any]:
    """Read the sealed results of Rounds 4 to 19."""
    files = {
        "r4": "round-4-neural/results.json",
        "r5": "round-5-networks/results-first-run.json",
        "comb8": "round-8-strategy/comb8.json",
        "comb8b": "round-8-strategy/comb8b.json",
        "swing8": "round-8-strategy/swing8.json",
        "bubble9": "round-9-strategy/bubble-network.json",
        "eval9": "round-9-strategy/eval9.json",
        "btc11": "round-11-strategy/bitcoin11.json",
        "eval11": "round-11-strategy/eval11.json",
        "test12": "round-12-strategy/test12-test.json",
        "info12": "round-12-strategy/info12-test.json",
        "table12": "round-12-strategy/table12.json",
        "test13": "round-13-strategy/test13.json",
        "test15": "round-15-selfmod/test15.json",
        "crypto15": "round-15-selfmod/crypto15.json",
        "info15": "round-15-selfmod/info15-structures.json",
        "val16": "round-16-tdnn/val16.json",
        "test16": "round-16-tdnn/test16.json",
        "ctrl16": "round-16-tdnn/controls16.json",
        "info16": "round-16-tdnn/info16-kernels.json",
        "test17": "round-17-policy/test17.json",
        "info17": "round-17-policy/info17-policies.json",
        "test18": "round-18-horizons/test18.json",
        "ab18": "round-18-horizons/ablation18.json",
        "test19": "round-19-selforg/test19.json",
        "corr19": "round-19-selforg/correction19.json",
        "topo19": "round-19-selforg/topology19.json",
    }
    src = {
        k: json.loads((RESEARCH / f).read_text(encoding="utf-8"))
        for k, f in files.items()
    }
    src["comb8"] = src["comb8"]["models"] | src["comb8b"]
    assert (
        src["test16"]["locked_windows_per_architecture"]
        == src["val16"]["locked_windows_per_architecture"]
    )
    return src


STARTS = HERE / "inputs" / "atlas-starts.npz"
R15_CLASSES = {
    "HYPERNET": "Hyper",
    "FASTWEIGHT": "Fast",
    "SELFSURGERY": "Surgery",
    "MORPHACT": "Morph",
    "MODULAR_SPLIT": "Modular",
}


def export_starts() -> None:
    """Optional CPU replay. Store only untrained arrays and parameter counts, never fitted metrics."""
    import torch

    arrays = {}
    # Round 9, first of nine runs, 2026: nets8.Net draws W, then B, then O from one generator.
    g = torch.Generator().manual_seed(20261224 + 2026)
    scale = [1 / 14**0.5, 1 / 24**0.5, 0.1 / 12**0.5]

    def draw(a, b, sd):
        return (torch.randn(5, a, b, generator=g) * sd).numpy()

    w1, w2 = draw(14, 24, scale[0]), draw(24, 12, scale[1])
    draw(1, 24, 0.1), draw(1, 12, 0.1)
    w3 = draw(12, 7, scale[2])
    for i, weights in enumerate((w1, w2, w3)):
        arrays[f"bubble_{i}"] = weights[0]

    # Round 12, sparse rewiring, refit 2025, run 1: the starting mask is archived as well.
    g = torch.Generator().manual_seed(20261225 + 2025 * 7 + 31 * 3)
    layers = [(27, 96), (96, 48), (48, 1)]
    for a, b in layers:
        torch.randn(4, a, b, generator=g)
    masks = [
        (torch.rand(4, a, b, generator=g) < (0.1 if b > 1 else 0.5)).numpy()[0]
        for a, b in layers
    ]
    for i, mask in enumerate(masks):
        arrays[f"mask_{i}"] = mask

    # Round 15: verify all five architectures against the archive across all 12 members.
    code = (
        (RESEARCH / "round-15-selfmod" / "nets15.py")
        .read_text(encoding="utf-8")
        .split("\nNEW = {")[0]
    )
    ns: dict[str, Any] = {}
    exec(compile(code, "nets15.py", "exec"), ns)  # noqa: S102 - sealed file of this repository
    for key, cls in R15_CLASSES.items():
        nets = []
        for member in range(12):
            torch.manual_seed(15000 + 2025 + 100 * member)
            nets.append(ns[cls]())
        arrays[key] = np.stack([net.base.weight.detach().numpy() for net in nets])
        arrays[f"{key}_counts"] = np.array(
            [sum(p.numel() for p in net.parameters()) for net in nets]
        )
        if key == "MORPHACT":
            arrays["gates"] = np.stack([(net.gate > 0).numpy() for net in nets])
            arrays["mix"] = (5 * nets[0].mix).softmax(1).detach().numpy()
    np.savez_compressed(STARTS, allow_pickle=False, **arrays)


def starting_states(src: dict[str, Any]) -> dict[str, Any]:
    """Check the seed replay against the archived masks, shapes, counts, and trained networks."""
    with np.load(STARTS, allow_pickle=False) as archive:
        arrays = dict(archive)
    out: dict[str, Any] = {}
    sizes = (14, 24, 12, 7)
    out["bubble"] = [arrays[f"bubble_{i}"] for i in range(3)]
    trained = [
        np.asarray(q["weights"])[0] for q in src["bubble9"]["years"]["2026"]["layers"]
    ]
    assert [q.shape for q in trained] == list(pairwise(sizes))
    out["bubble_r"] = [
        float(np.corrcoef(a.ravel(), b.ravel())[0, 1])
        for a, b in zip(out["bubble"], trained)
    ]
    assert out["bubble_r"][0] > 0.7, (
        "seed of the bubble network does not match the archive"
    )

    masks = [arrays[f"mask_{i}"] for i in range(3)]
    archived = src["info12"]["REWIRING|2025|0"]["before"]
    assert all(
        (m == np.asarray(q, bool)).all() for m, q in zip(masks, archived, strict=True)
    )

    # Round 12, evolution, refit 2025, run 2: first of the 120 starting candidates (before any selection).
    rng = np.random.default_rng(20261225 + 1000 + 2025 * 7 + 31 * 5)
    out["evolution"] = [
        [int(i), 16, float(rng.normal(0, 0.5))]
        for i in rng.choice(27, 4, replace=False)
    ]

    # Round 12, reservoir, refit 2025, run 1: number of fixed connections.
    rng = np.random.default_rng(20261225 + 2025 * 7 + 31 * 2)
    rng.normal(0, 1, (300, 300))
    out["reservoir_links"] = int((rng.random((300, 300)) < 0.05).sum()) + 27 * 300

    for key in R15_CLASSES:
        weights = arrays[key]
        archived_members = src["info15"]["last"]["test"][key]
        assert len(archived_members) == len(weights) == 12
        assert arrays[f"{key}_counts"].tolist() == [
            m["allocated_parameters"] for m in archived_members
        ]
        assert all(
            w.shape[0] == m["hidden"]
            for w, m in zip(weights, archived_members, strict=True)
        )
        state = {"w": weights[0]}
        if key == "MORPHACT":
            state["gate"] = arrays["gates"][0]
            state["mix"] = arrays["mix"]
            state["open_mean"] = float(np.mean([int(g.sum()) for g in arrays["gates"]]))
        out[key] = state
        hub = archived_members[0]["hub_graph"]
        state["r"] = float(
            np.corrcoef([state["w"][j, i] for i, j, _ in hub], [v for *_, v in hub])[
                0, 1
            ]
        )
        if key in ("HYPERNET", "FASTWEIGHT", "MORPHACT"):
            assert state["r"] > 0.8, f"seed of {key} does not match the archive"
        elif key == "MODULAR_SPLIT":
            # Trace split module lineage (dst -> src) back to initial modules 0..1 across all 12 members.
            lineage_rs = []
            for w_m, rec_m in zip(weights, archived_members, strict=True):
                parent = {m: m for m in range(6)}
                for ev in rec_m["history"]:
                    if ev["destination"] is not None:
                        parent[ev["destination"]] = parent[ev["source"]]
                mapped = [
                    (w_m[parent[j // 6] * 6 + (j % 6), i], v)
                    for i, j, v in rec_m["hub_graph"]
                ]
                lineage_rs.append(
                    float(
                        np.corrcoef([a for a, _ in mapped], [b for _, b in mapped])[
                            0, 1
                        ]
                    )
                )
            state["r_lineage_min"] = min(lineage_rs)
            assert state["r_lineage_min"] > 0.8, (
                f"lineage seed of {key} does not match the archive"
            )
        elif key == "SELFSURGERY":
            # Verify width conservation across all 12 members and seed correlation on zero-reset members.
            zero_reset_rs = []
            for w_m, rec_m in zip(weights, archived_members, strict=True):
                w_cur = 8
                for ev in rec_m["history"]:
                    w_cur += ev["split"] - ev["pruned"]
                    assert w_cur == ev["width"]
                assert w_cur == rec_m["width"]
                if sum(ev["reset"] for ev in rec_m["history"]) == 0:
                    orig = [(w_m[j, i], v) for i, j, v in rec_m["hub_graph"] if j < 8]
                    zero_reset_rs.append(
                        float(
                            np.corrcoef([a for a, _ in orig], [b for _, b in orig])[
                                0, 1
                            ]
                        )
                    )
            assert zero_reset_rs, "expected at least one zero-reset SELFSURGERY member"
            state["r_zero_reset_min"] = min(zero_reset_rs)
            assert state["r_zero_reset_min"] > 0.9, (
                f"zero-reset seed of {key} does not match the archive"
            )
    return out


def live_slots(history: list[dict[str, int]], start: int = 8) -> list[int]:
    """Replay the archived surgery log. Splits fill the lowest free slot (nets15.py)."""
    live = set(range(start))
    for step in history:
        for _ in range(step["split"] - step["pruned"]):
            live.add(next(i for i in range(24) if i not in live))
        assert len(live) == step["width"]
    return sorted(live)


def usd(x: float) -> str:
    return f"${x / 1e6:.2f}m"


def signed(x: float, digits: int = 3) -> str:
    return f"{x:+.{digits}f}".replace("-", "−")


def pct(x: float, digits: int = 1) -> str:
    return f"{100 * x:.{digits}f}%".replace("-", "−")


def panel(
    kind: str, top: str, bottom: str, evidence: str, tag: str = "", **options: Any
) -> dict[str, Any]:
    return {
        "kind": kind,
        "top_note": top,
        "bottom_note": bottom,
        "evidence": evidence,
        "tag": tag,
        **options,
    }


def card(
    modifies, status, inputs, layers, neurons, links, output, start, trained
) -> dict[str, Any]:
    two = lambda q: {"short": q[0], "detail": q[1]}
    return {
        "self_modifying": modifies,
        "status_tag": status,
        "input_spec": two(inputs),
        "layers_spec": two(layers),
        "neurons_spec": two(neurons),
        "connections_spec": two(links),
        "output_spec": two(output),
        "init_graph": start,
        "trained_graph": trained,
    }


def cards_round_5(src) -> dict[str, Any]:
    fits = src["r5"]["fits"]
    zero = {
        k: float(np.mean([y["zero_epoch_share"] for y in v]))
        for k, v in fits.items()
        if v and "epochs" in v[0]
    }
    epochs = {
        k: float(np.mean([y["epochs"] for y in v]))
        for k, v in fits.items()
        if v and "epochs" in v[0]
    }
    size = {
        k: v[-1]["parameters"] for k, v in fits.items() if v and "parameters" in v[-1]
    }
    four = ("4 log swings", "2 measures, 1 & 7 d")
    kept = lambda k: f"{pct(zero[k], 0)} of outputs never left zero"
    length = lambda k: f"Mean training length: {epochs[k]:.1f} epochs"
    begin = "Output layer is 0: a pure regression"
    skip = {"skip": "linear regression (68 weights)"}

    def net(layers, labels, k, top, **more):
        return (
            panel(
                "mlp",
                top,
                begin,
                EV_CODE,
                layers=layers,
                labels=labels,
                zero_head=True,
                **skip,
                **more,
            ),
            panel(
                "mlp",
                kept(k),
                length(k),
                EV_LOST,
                tag=f"zero: {pct(zero[k], 0)}",
                layers=layers,
                labels=labels,
                trained=True,
                **skip,
                **more,
            ),
        )

    gate = src["r5"]["gate"]
    names = [
        "HAR",
        "2 regimes",
        "up/down",
        "jumps",
        "HARQ",
        "GJR",
        "R-GARCH",
        "30-day",
        "90-day",
    ]
    w_day = [float(v) for v in gate["mean_weight"]["gk1"]]
    gru = {
        "cells": ["−63 d", "−42 d", "−21 d", "today"],
        "skip": "linear regression (68 weights)",
    }
    out = {
        "gru-16": card(
            False,
            "HISTORICAL REPLAY",
            ("64 days × 30", "+ 16 HAR inputs"),
            ("GRU + 2 dense", "beside a regression"),
            ("32 hidden", "16 GRU + 16 dense"),
            (f"{size['gru-16']:,} weights", "68 of them linear"),
            four,
            panel(
                "gru",
                "64 days → GRU → dense → 4 outputs",
                begin,
                EV_CODE,
                label="16 GRU units, 64 steps",
                zero_head=True,
                **gru,
            ),
            panel(
                "gru",
                kept("gru-16"),
                length("gru-16"),
                EV_LOST,
                tag=f"zero: {pct(zero['gru-16'], 0)}",
                label="16 GRU units, 64 steps",
                trained=True,
                **gru,
            ),
        ),
        "patch-60": card(
            False,
            "HISTORICAL REPLAY",
            ("240 patches × 12", "60 days + 16 HAR inputs"),
            ("2 attention + 2", "beside a regression"),
            ("32 wide, 4 heads", "+ 32 dense units"),
            (f"{size['patch-60']:,} weights", "68 of them linear"),
            four,
            panel(
                "attention",
                "240 six-hour patches, 4 heads",
                begin,
                EV_CODE,
                zero_head=True,
            ),
            panel(
                "attention",
                kept("patch-60"),
                length("patch-60"),
                EV_LOST,
                tag=f"zero: {pct(zero['patch-60'], 0)}",
                trained=True,
            ),
        ),
        "mlp-32": card(
            False,
            "HISTORICAL REPLAY",
            ("24 × 30 values", "3 time scales + 16 HAR"),
            ("6 dense layers", "2 residual blocks + skip"),
            ("160 hidden", "5 layers × 32 units"),
            (f"{size['mlp-32']:,} weights", "68 of them linear"),
            four,
            *net(
                [6, 5, 5, 5, 3],
                ["736", "32", "2 × 32", "2 × 32", "4"],
                "mlp-32",
                "736 inputs → 5 layers of 32 → 4",
            ),
        ),
        "img-s": card(
            False,
            "HISTORICAL REPLAY",
            ("2 × 30 × 144", "price image + 16 HAR"),
            ("3 conv + 2 dense", "beside a regression"),
            ("28 maps + 16", "4, 8, 16 feature maps"),
            (f"{size['img-s']:,} weights", "68 of them linear"),
            four,
            panel(
                "image",
                "30 days × 144 ten-minute steps",
                begin,
                EV_CODE,
                zero_head=True,
            ),
            panel(
                "image",
                kept("img-s"),
                length("img-s"),
                EV_LOST,
                tag=f"zero: {pct(zero['img-s'], 0)}",
                trained=True,
            ),
        ),
        "level-32": card(
            False,
            "HISTORICAL REPLAY",
            ("16 HAR + 13", "13 past forecast errors"),
            ("4 dense layers", "1 residual block + skip"),
            ("96 hidden", "3 layers × 32 units"),
            (f"{size['level-32']:,} weights", "+ 60-day error shift"),
            four,
            panel(
                "mlp",
                "29 inputs → 3 layers of 32 → 4",
                begin,
                EV_CODE,
                layers=[5, 5, 5, 5, 3],
                labels=["29", "32", "32", "32", "4"],
                zero_head=True,
                skip="linear regression (120 weights)",
            ),
            panel(
                "mlp",
                kept("level-32"),
                "Then shifted by the errors of 60 days",
                EV_LOST,
                tag=f"zero: {pct(zero['level-32'], 0)}",
                layers=[5, 5, 5, 5, 3],
                labels=["29", "32", "32", "32", "4 + shift"],
                trained=True,
                skip="linear regression (120 weights)",
            ),
        ),
        "gate-16": card(
            False,
            "HOLM P = 0.08",
            ("16 HAR inputs", "+ 9 model forecasts"),
            ("2 dense layers", "softmax over 9 models"),
            ("16 hidden", "+ 36 weights as output"),
            (f"{size['gate-16']:,} weights", "272 + 612"),
            ("4 blended swings", "4 mixes of 9 models"),
            panel(
                "gate",
                "All nine models start equal",
                "Every weight is 1/9 = 11.1%",
                "Schematic: equal start weights",
                names=names,
                weights=[1 / 9] * 9,
                in_label="16",
                hid_label="16",
            ),
            panel(
                "gate",
                "Mean weights, one-day swing",
                f"GJR {pct(max(w_day), 0)}, 30-day mean {pct(min(w_day), 0)}",
                "Measured: mean weights 2017–2026",
                tag="learned mix",
                names=names,
                weights=w_day,
                in_label="16",
                hid_label="16",
                trained=True,
            ),
        ),
        "pooled-large": card(
            False,
            "LARGEST NETWORK",
            ("64 days × 30", "17 coins + 16 HAR"),
            ("2 GRU + 2 dense", "beside a regression"),
            ("896 hidden", "2 × 384 GRU + 128"),
            (f"{size['pooled-large']:,}", "weights/member, 3 nets"),
            four,
            panel(
                "gru",
                "64 days → 2 GRU layers → dense → 4",
                begin,
                EV_CODE,
                label="2 × 384 GRU units",
                zero_head=True,
                **gru,
            ),
            panel(
                "gru",
                kept("pooled-large"),
                "Trained on 17 coins, tuned on Bitcoin",
                EV_LOST,
                tag=f"zero: {pct(zero['pooled-large'], 0)}",
                label="2 × 384 GRU units",
                trained=True,
                **gru,
            ),
        ),
        "arch-ens": card(
            False,
            "AVERAGE OF SIX",
            ("daily, hourly, 10 min", "each net its own view"),
            ("6 parallel nets", "mean of log forecasts"),
            ("6 families", "3–10 members each"),
            ("sum of 6 nets", "no extra weights"),
            four,
            panel(
                "ensemble",
                "All six start as a regression",
                "Corrections are 0, so errors are equal",
                EV_CODE,
            ),
            panel(
                "ensemble",
                "Trained errors still agree",
                "One-day errors correlate at 0.98",
                "Measured: 2-net error correlation",
                tag="r = 0.98",
                trained=True,
            ),
        ),
    }
    return out


def cards_round_7(src) -> dict[str, Any]:
    wins = lambda k: (
        f"{src['comb8'][k]['runs_better_than_rhythm']}/9 runs beat the rhythm"
    )
    trust = src["comb8"]["TRUST"]["weights_january"]
    small = "Random start with small output weights"
    ins, one = (
        ("88 indicators", "economy and markets"),
        ("1 forecast", "Bitcoin in 30 days"),
    )
    hyb = lambda n_in, n_hid, join, **m: dict(
        in_n=n_in, hid_n=n_hid, partner="Rhythm", join=join, **m
    )
    both = lambda k, top_a, top_b, h, tag="": (
        panel("hybrid", top_a, small, EV_CODE, **h),
        panel("hybrid", top_b, wins(k), EV_LOST, tag=tag, trained=True, **h),
    )
    rules = ["rhythm", "stress", "rates", "liquidity", "dollar", "price", "no change"]
    return {
        "NET": card(
            False,
            "TRAINED ONCE, UNTIL 2019",
            ins,
            ("2 dense layers", "88 → 16 → 6"),
            ("16 hidden", "tanh"),
            ("1,526 weights", "1,424 + 102"),
            ("6 returns", "2 assets, 30/60/90d"),
            panel(
                "mlp",
                "88 inputs → 16 units → 6 outputs",
                small,
                EV_CODE,
                layers=[8, 8, 6],
                labels=["88", "16", "6"],
            ),
            panel(
                "mlp",
                "Frozen on December 31, 2019",
                wins("NET"),
                EV_LOST,
                tag="frozen",
                layers=[8, 8, 6],
                labels=["88", "16", "6"],
                trained=True,
            ),
        ),
        "AVERAGE": card(
            False,
            "FIXED BLEND",
            ins,
            ("2 dense layers", "then a plain average"),
            ("16 hidden", "tanh"),
            ("1,526 weights", "+ 2 fixed halves"),
            one,
            *both(
                "AVERAGE",
                "Untrained network + rhythm",
                "Half network, half rhythm",
                hyb("88", "16", "½ + ½"),
                "½ + ½",
            ),
        ),
        "RESIDUAL": card(
            False,
            "LEARNS THE REST",
            ins,
            ("2 dense layers", "added to the rhythm"),
            ("16 hidden", "tanh"),
            ("1,441 weights", "1,424 + 17"),
            one,
            *both(
                "RESIDUAL",
                "Correction starts near zero",
                "Refitted every January",
                hyb("88", "16", "sum"),
                "refit yearly",
            ),
        ),
        "SMALL REST": card(
            False,
            "ADDED AFTERWARD",
            ("12 indicators", "stress, rates, volatility"),
            ("2 dense layers", "added to the rhythm"),
            ("4 hidden", "tanh"),
            ("57 weights", "52 + 5"),
            one,
            *both(
                "SMALL REST",
                "Correction starts near zero",
                "57 weights nudge the rhythm",
                hyb("12", "4", "sum", small=True),
                "refit yearly",
            ),
        ),
        "TRUST": card(
            False,
            "ADDED AFTERWARD",
            ins,
            ("2 dense layers", "+ 2 trust weights"),
            ("16 hidden", "tanh"),
            ("1,441 + 2 weights", "trust refitted in 21 days"),
            one,
            panel(
                "hybrid",
                "Untrained network + rhythm",
                "Trust is estimated from past errors",
                EV_CODE,
                **hyb("88", "16", "trust"),
            ),
            panel(
                "hybrid",
                f"2026: rhythm {trust['2026'][0]:.2f}, network {trust['2026'][1]:.2f}",
                f"2020: rhythm {trust['2020'][0]:.2f}, network {trust['2020'][1]:.2f}",
                "Measured: trust weights (9-run mean)",
                tag="little trust",
                trained=True,
                partner_w=trust["2026"][0],
                net_w=trust["2026"][1],
                **hyb("88", "16", "trust"),
            ),
        ),
        "GATE": card(
            False,
            "SEVEN RULES",
            ("12 indicators", "+ 7 rule forecasts"),
            ("2 dense layers", "softmax over 7 rules"),
            ("8 hidden", "+ 7 weights as output"),
            ("167 weights", "104 + 63"),
            one,
            panel(
                "gate",
                "All seven rules start equal",
                "Every weight is 1/7 = 14.3%",
                "Schematic: equal start weights",
                names=rules,
                weights=[1 / 7] * 7,
                in_label="12",
                hid_label="8",
            ),
            panel(
                "gate",
                "Weights now depend on the day",
                wins("GATE"),
                EV_LOST,
                tag="7 votes",
                names=rules,
                weights=None,
                in_label="12",
                hid_label="8",
                trained=True,
            ),
        ),
        "THREE COINS": card(
            False,
            "POOLED COINS",
            ("90 inputs", "88 + 2 rhythm values"),
            ("3 dense layers", "90 → 32 → 16 → 3"),
            ("48 hidden", "32 + 16, tanh"),
            ("3,491 weights", "2,912 + 528 + 51"),
            ("3 returns", "30, 60 and 90 days"),
            panel(
                "mlp",
                "90 → 32 → 16 → 3 outputs",
                small,
                EV_CODE,
                layers=[8, 8, 6, 3],
                labels=["90", "32", "16", "3"],
            ),
            panel(
                "mlp",
                "Bitcoin, Ether, Litecoin together",
                wins("THREE COINS"),
                EV_LOST,
                tag="3 coins",
                layers=[8, 8, 6, 3],
                labels=["90", "32", "16", "3"],
                trained=True,
            ),
        ),
        "CLASSIFIER": card(
            False,
            "NAMES THE WINNER",
            ("90 inputs", "88 + 2 rhythm values"),
            ("2 dense layers", "90 → 16 → 3"),
            ("16 hidden", "tanh"),
            ("1,507 weights", "1,456 + 51"),
            ("3 chances", "Bitcoin, shares, bills"),
            panel(
                "mlp",
                "90 inputs → 16 units → 3 classes",
                "Starts near one third per class",
                EV_CODE,
                layers=[8, 8, 3],
                labels=["90", "16", "3"],
            ),
            panel(
                "mlp",
                "Learns only who wins",
                wins("CLASSIFIER"),
                EV_LOST,
                tag="3 classes",
                layers=[8, 8, 3],
                labels=["90", "16", "3"],
                trained=True,
            ),
        ),
        "FEATURES": card(
            False,
            "FROZEN FEATURES",
            ins,
            ("2 dense layers", "then a ridge regression"),
            ("16 hidden", "frozen after 2019"),
            ("1,441 + 18", "18 refitted in 21 days"),
            one,
            panel(
                "hybrid",
                "Untrained features",
                small,
                EV_CODE,
                **hyb("88", "16", "ridge"),
            ),
            panel(
                "hybrid",
                "16 features frozen, 18 weights move",
                wins("FEATURES"),
                EV_LOST,
                tag="frozen",
                trained=True,
                **hyb("88", "16", "ridge"),
            ),
        ),
    }


def cards_round_12(src, start) -> dict[str, Any]:
    info = src["info12"]
    crash, ins = (
        ("1 crash chance", "10% fall in 3 months"),
        ("27 weekly inputs", "13 own + 14 market"),
    )
    rew = info["REWIRING|2025|0"]
    before = [np.asarray(m, bool) for m in rew["before"]]
    after = [np.asarray(m, bool) for m in rew["after"]]
    total = sum(int(m.sum()) for m in before)
    assert total == sum(int(m.sum()) for m in after)
    kept = sum(int((a & b).sum()) for a, b in zip(before, after))
    grow = [v for k, v in info.items() if k.startswith("GROWING")]
    final = [n for g in grow for n in g["final"]]
    run = info["GROWING|2025|0"]
    top, end = max(run["sizes"][0]), run["final"][0]
    evo = [v for k, v in info.items() if k.startswith("EVOLUTION")]
    hid = [n for v in evo for n in v["neurons"]]
    links = [n for v in evo for n in v["connections"]]
    genome = info["EVOLUTION|2025|1"]
    memory = src["table12"]["test"]["with_memory"]
    plastic = info["PLASTIC|None|0"]
    renewals = plastic["replaced"] / plastic["units"]
    weights = lambda n: 29 * n + 1
    dense = {"layers": [8, 8, 6, 1], "labels": ["27", "24", "12", "1"]}
    base = "Output starts at the usual frequency"
    fixed = (
        ("3 dense layers", "27 → 24 → 12 → 1"),
        ("36 hidden", "24 + 12, tanh"),
        ("985 weights", "672 + 300 + 13"),
        crash,
    )
    return {
        "DENSE": card(
            False,
            "FIXED REFERENCE",
            ins,
            *fixed,
            panel("mlp", "27 → 24 → 12 → 1", base, EV_CODE, **dense),
            panel(
                "mlp",
                "Same links, new strengths",
                "Refitted every five years",
                EV_LOST,
                tag="985 links",
                trained=True,
                **dense,
            ),
        ),
        "MEMORY": card(
            False,
            "52-WEEK MEMORY",
            ("52 weeks × 27", "1,404 values"),
            ("GRU + 1 dense", "52 time steps"),
            ("16 GRU units", "2 gates per unit"),
            ("2,177 weights", "2,160 + 17"),
            crash,
            panel(
                "gru",
                "52 weeks → GRU → 1 output",
                base,
                EV_CODE,
                cells=["−51 w", "−34 w", "−17 w", "today"],
                label="16 GRU units, 52 steps",
            ),
            panel(
                "gru",
                "The gates choose what to keep",
                "Refitted every five years",
                EV_LOST,
                tag="2,177 weights",
                cells=["−51 w", "−34 w", "−17 w", "today"],
                label="16 GRU units, 52 steps",
                trained=True,
            ),
        ),
        "RESERVOIR": card(
            False,
            "FIXED RANDOM POOL",
            ins,
            ("1 pool + readout", "pool never learns"),
            ("300 fixed units", "leak 0.15, radius 0.90"),
            ("328 trained", f"+ {start['reservoir_links']:,} fixed links"),
            crash,
            panel(
                "reservoir",
                "300 random units echo the past",
                "Readout starts at 0",
                "Schematic: fixed random pool",
                readout="0",
            ),
            panel(
                "reservoir",
                "Only the readout learns",
                "300 echoes + 27 inputs + 1 constant",
                EV_LOST,
                tag="328 trained",
                trained=True,
                readout="328",
            ),
        ),
        "REWIRING": card(
            True,
            "SPARSE, REWIRES ITSELF",
            ins,
            ("3 sparse layers", "27 → 96 → 48 → 1"),
            ("144 → 144 hidden", "96 + 48, tanh"),
            (f"{total} → {total} links", f"{total - kept} of them replaced"),
            crash,
            panel(
                "masks",
                f"{total} of 7,248 links, at random",
                "Refit 2025, run 1, first network",
                "Real start links (archived)",
                state="before",
                _masks=(before, after),
            ),
            panel(
                "masks",
                f"{kept} kept, {total - kept} regrown (green)",
                "Cut where weak, regrown by gradient",
                "Real trained links (archived)",
                tag=f"{total - kept} new links",
                state="after",
                _masks=(before, after),
            ),
        ),
        "GROWING": card(
            True,
            "GROWS UNIT BY UNIT",
            ins,
            ("2 dense layers", "one growing layer"),
            (
                f"2 → {min(final)} to {max(final)}",
                f"mean {np.mean(final):.1f} over {len(final)} nets",
            ),
            (
                f"{weights(2)} → {weights(min(final))}–{weights(max(final))}",
                "29 weights per unit + 1",
            ),
            crash,
            panel(
                "slots",
                "Two units, room for 24",
                "59 weights",
                EV_CODE,
                slots=["live"] * 2 + ["idle"] * (top - 2),
                per_col=8,
                n_out=1,
                label="2 units",
            ),
            panel(
                "slots",
                f"Grew to {top} units, kept the best {end}",
                "Refit 2025, run 1, first network",
                EV_COUNT,
                tag=f"2 → {top} → {end}",
                slots=["live"] * 2 + ["new"] * (end - 2) + ["cut"] * (top - end),
                per_col=8,
                n_out=1,
                label=f"{end} units kept",
                trained=True,
            ),
        ),
        "EVOLUTION": card(
            True,
            "120 CANDIDATES, 60 ROUNDS",
            ("27 inputs + 1", "1 constant"),
            ("free graph", "2 passes per week"),
            (
                f"0 → {min(hid)} to {max(hid)}",
                f"mean {np.mean(hid):.1f} over {len(hid)} nets",
            ),
            (f"5 → {min(links)} to {max(links)}", f"mean {np.mean(links):.1f} links"),
            crash,
            panel(
                "genome",
                "Candidate 1 of 120: no hidden unit",
                "4 random inputs + constant",
                EV_SEED,
                edges=start["evolution"] + [[27, 16, None]],
                scheme="r12",
            ),
            panel(
                "genome",
                "Best of 60 rounds, run 2 of 3",
                f"Loop = memory: only {memory} of 24 runs has it",
                EV_TRAINED,
                tag=f"1 unit, {len(genome['best'])} links",
                edges=genome["best"],
                scheme="r12",
                trained=True,
            ),
        ),
        "PLASTIC": card(
            True,
            "SELECTED IN ROUND 12",
            ins,
            ("3 dense layers", "27 → 48 → 24 → 1"),
            ("72 → 72 hidden", f"{plastic['replaced']:,.0f} replacements"),
            ("2,545 weights", "count never changes"),
            crash,
            panel(
                "slots",
                "72 new units in 1926",
                "Learns every week, never restarts",
                EV_CODE,
                slots=["live"] * 72,
                per_col=12,
                n_out=1,
                label="48 + 24 units",
            ),
            panel(
                "slots",
                f"Each unit renewed about {renewals:.0f} times",
                "Least useful unit goes first",
                EV_COUNT,
                tag=f"{plastic['replaced']:,.0f} renewed",
                slots=["new"] * 72,
                per_col=12,
                n_out=1,
                label="48 + 24 units",
                trained=True,
            ),
        ),
        "GRAPH": card(
            False,
            "NETWORK OF INDUSTRIES",
            ("50 series × 27", "+ map of correlations"),
            ("2 graph + 1 dense", "24 → 12 → 1 per node"),
            ("36 per industry", "shared by all 50"),
            ("1,921 weights", "+ 400 correlation links"),
            ("50 crash chances", "one per industry"),
            panel(
                "industries",
                "8 schematic neighbors per node",
                "Illustrative 400-link ring; not archived",
                EV_ILLUST,
            ),
            panel(
                "industries",
                "Weights shared by all 50 industries",
                "Thresholded graph & weights not archived",
                "Illustrative: weights/graph unarchived",
                tag="schematic",
                trained=True,
            ),
        ),
        "SIMULATED WORLDS": card(
            False,
            "PRETRAINED ON SIMULATIONS",
            ("27 weekly inputs", "40 artificial markets first"),
            *fixed,
            panel(
                "mlp",
                "Random start on artificial markets",
                "40 markets with clustered shocks",
                EV_CODE,
                **dense,
            ),
            panel(
                "mlp",
                "Then tuned on real shares",
                "Refitted every five years",
                EV_LOST,
                tag="2 stages",
                trained=True,
                **dense,
            ),
        ),
        "WORST DECADE": card(
            False,
            "LEARNS FROM ITS WORST DECADE",
            ("27 weekly inputs", "+ decade of each case"),
            *fixed,
            panel("mlp", "All decades count the same", base, EV_CODE, **dense),
            panel(
                "mlp",
                "Decades with high errors count more",
                "Same wiring, other training goal",
                EV_LOST,
                tag="reweighted",
                trained=True,
                **dense,
            ),
        ),
    }


def cards_round_15(src, start) -> dict[str, Any]:
    first = {k: v[0] for k, v in src["info15"]["last"]["test"].items()}
    refit = src["info15"]["refits"]["test"]["2025"]
    crash, ins = (
        ("1 crash chance", "shares or six coins"),
        ("27 inputs", "own + market"),
    )
    spread = lambda k, f: f"{refit[k][f]['min']:.0f} to {refit[k][f]['max']:.0f}"
    mean = lambda k, f: refit[k][f]["mean"]
    slots = live_slots(first["SELFSURGERY"]["history"])
    traffic = first["MODULAR_SPLIT"]["traffic"]
    modules = [i for i, t in enumerate(traffic) if t > 0]

    def pair(
        key, top_a, top_b, bottom_a, bottom_b, tag, live_a, live_b, n_hidden, **more
    ):
        w = start[key]["w"]
        hub = [[i, j, float(v)] for i, j, v in first[key]["hub_graph"]]
        gate = start[key].get("gate")
        old = [
            [
                i,
                j,
                float(w[j, i]) if j in live_a and (gate is None or gate[j, i]) else 0.0,
            ]
            for i, j, _ in hub
        ]
        a = {k[2:]: v for k, v in more.items() if k.startswith("a_")}
        b = {k[2:]: v for k, v in more.items() if k.startswith("b_")}
        return (
            panel(
                "hubs",
                top_a,
                bottom_a,
                EV_SEED,
                edges=old,
                live=list(live_a),
                n_hidden=n_hidden,
                **a,
            ),
            panel(
                "hubs",
                top_b,
                bottom_b,
                EV_TRAINED,
                tag=tag,
                edges=hub,
                live=list(live_b),
                n_hidden=n_hidden,
                trained=True,
                **b,
            ),
        )

    open0, open1 = start["MORPHACT"]["open_mean"], mean("MORPHACT", "input_edges")
    strongest = "24 strong links of the 6 top inputs"
    return {
        "HYPERNET": card(
            True,
            "WRITES ITS OWN WEIGHTS",
            ("27 inputs", "4 of them steer"),
            ("2 + 2 layers", "main net + side net"),
            ("16 + 8 hidden", "main + side, fixed"),
            ("892 weights", "432 links shift per case"),
            crash,
            *pair(
                "HYPERNET",
                "Base weights before training",
                "Base weights + shift for one case",
                strongest,
                f"Mean size of the shift: {mean('HYPERNET', 'delta_norm'):.2f}",
                "weights shift",
                range(16),
                range(16),
                16,
                a_side="side net\n4→8→43",
                b_side="side net\n4→8→43",
            ),
        ),
        "FASTWEIGHT": card(
            True,
            "SHORT-TERM TRACE",
            ("6 steps × 27", "a short window"),
            ("2 dense layers", "+ fast matrix"),
            ("12 hidden", "fixed"),
            ("685 weights", "+ 336 fast values"),
            crash,
            *pair(
                "FASTWEIGHT",
                "Slow weights, trace is empty",
                "Slow weights + trace after 6 steps",
                strongest,
                f"Size of the trace: 0 → {mean('FASTWEIGHT', 'trace_norm'):.2f}",
                "trace fills",
                range(12),
                range(12),
                12,
                a_side="trace\n= 0",
                b_side=f"trace\n{first['FASTWEIGHT']['trace_norm']:.2f}",
            ),
        ),
        "SELFSURGERY": card(
            True,
            "SPLITS AND PRUNES",
            ins,
            ("2 dense layers", "24 slots"),
            (
                f"8 → {mean('SELFSURGERY', 'width'):.1f} units",
                f"12 nets: {spread('SELFSURGERY', 'width')}",
            ),
            (
                f"216 → {mean('SELFSURGERY', 'input_edges'):.0f} links",
                f"12 nets: {spread('SELFSURGERY', 'input_edges')}",
            ),
            crash,
            *pair(
                "SELFSURGERY",
                "8 of 24 slots in use",
                f"Network 1 of 12: {len(slots)} units",
                "216 input links",
                f"{first['SELFSURGERY']['input_edges']} input links left, the fewest of 12",
                f"8 → {len(slots)} units",
                range(8),
                slots,
                24,
                b_born=[s for s in slots if s >= 8],
            ),
        ),
        "MORPHACT": card(
            True,
            "CHANGES ITS ACTIVATION",
            ins,
            ("2 dense layers", "gated links, 5 shapes"),
            ("16 → 16 hidden", "each mixes 5 shapes"),
            (f"{open0:.0f} → {open1:.0f} open", "of 432 gated links, mean"),
            crash,
            *pair(
                "MORPHACT",
                "Nearly equal mix of five shapes",
                "Every unit has its own mix",
                f"{int(start['MORPHACT']['gate'].sum())} of 432 gates open",
                f"{first['MORPHACT']['input_edges']} of 432 gates open",
                "own shapes",
                range(16),
                range(16),
                16,
                a_mix=start["MORPHACT"]["mix"].round(4).tolist(),
                b_mix=np.round(first["MORPHACT"]["mixtures"], 4).tolist(),
            ),
        ),
        "MODULAR_SPLIT": card(
            True,
            "SELECTED IN ROUND 15",
            ins,
            ("router + modules", "up to 6 modules of 6"),
            (
                f"12 → {mean('MODULAR_SPLIT', 'width'):.0f} units",
                f"2 → {mean('MODULAR_SPLIT', 'modules'):.1f} modules (mean)",
            ),
            (
                f"324 → {mean('MODULAR_SPLIT', 'input_edges'):.0f} links",
                f"12 nets: {spread('MODULAR_SPLIT', 'input_edges')}",
            ),
            crash,
            *pair(
                "MODULAR_SPLIT",
                "2 of 6 modules in use",
                f"Network 1 of 12: {len(modules)} modules",
                "12 units, 324 input links",
                "Right: share of the cases per module",
                f"2 → {len(modules)} modules",
                range(12),
                [m * 6 + u for m in modules for u in range(6)],
                36,
                a_traffic=[None] * 2 + [0] * 4,
                b_traffic=traffic,
            ),
        ),
    }


def cards_round_16(src) -> dict[str, Any]:
    info = src["info16"]
    window = src["val16"]["locked_windows_per_architecture"]
    ens = src["val16"].get("ensemble_members", 5)
    tap = info["classic_tdnn_delay_taps"]
    share = tap["layer1_normalized_share_by_delay"]
    fast = info["dilated_multiscale_branch_profile"][
        "mean_fast_branch_gate_in_vol_burst"
    ]
    patch = info["patch_delay_gating_profile"]
    attention = patch["gate_weights_compressed_regime"]
    lag = patch["patch_lag_offset_days"][int(np.argmax(patch["learned_delay_bias"]))]
    plastic = info["plastic_rewiring_tap_evolution"]
    d0, d1 = plastic["initial_density_by_lag"], plastic["final_rewired_density_by_lag"]
    taps = round(float(np.mean(d1)) * 21 * 12 * 48)
    moved = max(abs(v) for v in plastic["net_density_change_by_lag"])
    shuffled = src["ctrl16"]["shuffled_outcome_check"]["models"]["SEQ2SEQ_WINDOW_TDNN"][
        "q2_H30_span_qlike_red_vs_baserate_pct"
    ]
    outs = ("24 numbers", "swing, range, direction")
    channels = lambda k: (f"{window[k]} days × 12", "+ 18 summary values")
    member = f"per net, {ens} nets"
    return {
        "CLASSIC_TDNN": card(
            False,
            "SELECTED IN ROUND 16",
            channels("CLASSIC_TDNN"),
            ("2 tap + 2 dense", "beside a regression"),
            ("32 + 32 + 32", "8 taps, then 4 taps"),
            ("12,608 weights", member),
            outs,
            panel(
                "bars",
                "Eight taps: today to 21 days ago",
                "Random start: about 12.5% per tap",
                "Expected shares of a random start",
                values=[1 / 8] * 8,
                ends=("today", "−21 d"),
                chain=["32", "32", "32"],
                out="24",
            ),
            panel(
                "bars",
                "Learned share of each tap",
                f"{pct(min(share))} to {pct(max(share))}: nearly unchanged",
                "Measured: share of the weights per tap",
                tag="hardly moved",
                values=share,
                ends=("today", "−21 d"),
                chain=["32", "32", "32"],
                out="24",
                trained=True,
            ),
        ),
        "DILATED_MULTISCALE_TDNN": card(
            False,
            "TWO TIME SCALES",
            channels("DILATED_MULTISCALE_TDNN"),
            ("2 × 3 conv + 3", "fast branch, slow branch"),
            ("2 × 32 channels", "+ 32 gate + 32 dense"),
            ("26,624 weights", member),
            outs,
            panel(
                "branches",
                "Fast and slow branch, one gate",
                "The gate starts near one half",
                EV_CODE,
                gate=0.5,
            ),
            panel(
                "branches",
                f"Fast {fast:.2f}, slow {1 - fast:.2f}",
                "The gate hardly left one half",
                "Measured: mean gate in volatile weeks",
                tag="gate ≈ ½",
                gate=fast,
                trained=True,
            ),
        ),
        "SEQ2SEQ_WINDOW_TDNN": card(
            False,
            "FAILED ITS CONTROL",
            channels("SEQ2SEQ_WINDOW_TDNN"),
            ("2 tap + decoder", "3 steps into the future"),
            ("32 per step", "encoder and decoder"),
            ("17,668 weights", member),
            outs,
            panel(
                "decoder",
                "126 days → three future blocks",
                "Anchored at the past range",
                EV_CODE,
            ),
            panel(
                "decoder",
                f"Gains {shuffled:.1f}% even on shuffled data",
                "So its gain is no evidence",
                EV_LOST,
                tag="control failed",
                trained=True,
            ),
        ),
        "PATCH_DELAY_NET": card(
            False,
            "COMPARES WEEKS",
            channels("PATCH_DELAY_NET"),
            ("2 dense + attention", "newest week asks 19"),
            ("32 per patch", "19 overlapping weeks"),
            ("11,315 weights", "19 of them delay biases"),
            outs,
            panel(
                "bars",
                "Attention to 19 past weeks",
                "Delay biases are 0: 5.3% each",
                "Expected shares when all patches tie",
                values=[1 / 19] * 19,
                ends=("today", "−54 d"),
                chain=["32"],
                out="24",
            ),
            panel(
                "bars",
                f"Delay bias peaks at {lag} days",
                f"{pct(min(attention))} to {pct(max(attention))}: nearly even",
                "Measured: quiet-week attention",
                tag="almost flat",
                values=attention,
                ends=("today", "−54 d"),
                chain=["32"],
                out="24",
                trained=True,
            ),
        ),
        "PLASTIC_REWIRING_TDNN": card(
            True,
            "REWIRES ITS DELAYS",
            channels("PLASTIC_REWIRING_TDNN"),
            ("1 sparse + 2 dense", "beside a regression"),
            ("48 → 48 units", "+ 32 dense units"),
            (
                f"{taps:,} → {taps:,} taps",
                f"{plastic['mean_rewired_connections_per_member']:,.0f} moves in training",
            ),
            outs,
            panel(
                "bars",
                "Density of taps by day",
                "20% of 12,096 possible taps",
                "Measured: density at the start",
                values=d0,
                ends=("today", "−20 d"),
                chain=["48", "32"],
                out="24",
            ),
            panel(
                "bars",
                "Density after rewiring",
                f"Largest change per day: {100 * moved:.1f} points",
                "Measured: density after training",
                tag="same budget",
                values=d1,
                change=plastic["net_density_change_by_lag"],
                ends=("today", "−20 d"),
                chain=["48", "32"],
                out="24",
                trained=True,
            ),
        ),
    }


def cards_round_17(src) -> dict[str, Any]:
    surf = src["info17"]["decision_surfaces"]
    s17 = src["test17"]["strategies"]
    graph = src["info17"]["neat_evolved_graphs"]
    first, nine = graph["seed0_final_refit"], graph["ensemble_9seeds_pre2020_summary"]
    lag = src["info17"]["tdnn_temporal_profile"]["total_saliency_by_lag"]
    three = ("3 weights", "Bitcoin, shares, bills")
    turn = lambda k: f"{s17[k]['ann_turnover']:.1f} times a year"
    held = surf["STATEFUL_HYSTERESIS_NET"]
    stay = float(np.mean(held["stay_gate_when_holding_BTC"]))
    s0 = 1 / (1 + math.exp(-1.0))
    flat = lambda v: [[v] * 21 for _ in range(21)]
    actions = np.asarray(surf["COST_AWARE_Q_POLICY"]["action_when_holding_BTC"])
    bills = s17["COST_AWARE_Q_POLICY"]["mean_weights"][2]
    assert set(np.unique(actions)) <= {1, 2}  # never Bitcoin
    shares = lambda grid: (grid == 1).astype(float).tolist()
    maps = "Measured: BTC share (trend × stress)"
    edges = [[e["src"], e["dst"], e["weight"]] for e in first["edges"]]
    return {
        "DIFF_WEALTH_POLICY": card(
            False,
            "NO MEMORY OF ITS POSITION",
            ("24 indicators", "Bitcoin and economy"),
            ("3 dense layers", "24 → 24 → 12 → 3"),
            ("36 hidden", "24 + 12, tanh"),
            ("939 weights", "600 + 300 + 39"),
            three,
            panel(
                "policy",
                "Every day: about one third each",
                "Map: Bitcoin share, all days alike",
                EV_CODE,
                layers=[6, 6, 4, 3],
                labels=["24", "24", "12", "3"],
                maps=[["share", flat(1 / 3)]],
            ),
            panel(
                "policy",
                "Buys on trend, sells on stress",
                f"Trades {turn('DIFF_WEALTH_POLICY')}",
                maps,
                tag="refit 2026",
                layers=[6, 6, 4, 3],
                labels=["24", "24", "12", "3"],
                maps=[["share", surf["DIFF_WEALTH_POLICY"]["w_BTC"]]],
                trained=True,
            ),
        ),
        "STATEFUL_HYSTERESIS_NET": card(
            False,
            "KNOWS ITS POSITION",
            ("24 indicators + 3", "3 = position of yesterday"),
            ("3 dense layers", "+ gate that holds"),
            ("36 hidden", "24 + 12, tanh"),
            ("1,024 weights", "672 + 300 + 39 + 13"),
            three,
            panel(
                "policy",
                f"Keeps {s0:.2f} of its position",
                "Maps: held Bitcoin or held bills",
                EV_CODE,
                layers=[6, 6, 4, 4],
                labels=["27", "24", "12", "3+1"],
                maps=[
                    ["held BTC", flat(s0 + (1 - s0) / 3)],
                    ["held bills", flat((1 - s0) / 3)],
                ],
            ),
            panel(
                "policy",
                f"Keeps {stay:.2f}: position matters",
                f"Trades {turn('STATEFUL_HYSTERESIS_NET')}",
                maps,
                tag="refit 2026",
                layers=[6, 6, 4, 4],
                labels=["27", "24", "12", "3+1"],
                maps=[
                    ["held BTC", held["w_BTC_when_holding_BTC"]],
                    ["held bills", held["w_BTC_when_holding_TBILL"]],
                ],
                trained=True,
            ),
        ),
        "TDNN_DIRECT_POLICY": card(
            False,
            "FROM WINDOW TO WEIGHTS",
            ("63 days × 8", "8 daily channels"),
            ("3 conv + 2 dense", "gaps of 1, 3 and 9 days"),
            ("3 × 16 channels", "+ 16 dense units"),
            ("2,803 weights", "1,968 + 835"),
            three,
            panel(
                "bars",
                "63 days pass through three filters",
                "Starts near one third each",
                EV_CODE,
                values=None,
                n=63,
                ends=("today", "−62 d"),
                chain=["16", "16", "16", "16"],
                out="3",
            ),
            panel(
                "bars",
                "How strongly each day counts",
                f"Trades {turn('TDNN_DIRECT_POLICY')}",
                "Measured: sensitivity to each past day",
                tag="refit 2026",
                values=lag,
                ends=("today", "−62 d"),
                chain=["16", "16", "16", "16"],
                out="3",
                trained=True,
            ),
        ),
        "COST_AWARE_Q_POLICY": card(
            False,
            "STAYS IN BILLS",
            ("24 indicators + 3", "3 = asset held now"),
            ("3 dense layers", "27 → 32 → 16 → 15"),
            ("48 hidden", "32 + 16, tanh"),
            ("1,679 weights", "896 + 528 + 255"),
            ("3 × 5 values", "5 outcomes per action"),
            panel(
                "policy",
                "All actions are worth about 0",
                "Map is empty: no preference yet",
                EV_CODE,
                layers=[6, 6, 5, 5],
                labels=["27", "32", "16", "3×5"],
                maps=[["no choice", None]],
            ),
            panel(
                "policy",
                "Holds Bitcoin? It sells everywhere",
                f"In bills {pct(bills, 0)} of the time",
                "Measured: next asset holding BTC",
                tag="refit 2026",
                layers=[6, 6, 5, 5],
                labels=["27", "32", "16", "3×5"],
                maps=[["shares", shares(actions)]],
                map_note="dark: shares/bills",
                trained=True,
            ),
        ),
        "NEAT_TINY_POLICY": card(
            True,
            "AT MOST 20 LINKS",
            ("24 indicators + 1", "1 = last risky weight"),
            ("free graph", "no loops"),
            ("0–4 → up to 4", "4 kinds of activation"),
            (
                f"5–14 → {nine['mean_edges']:.1f}",
                f"9 nets: {min(nine['edge_counts'])} to {max(nine['edge_counts'])} links",
            ),
            three,
            panel(
                "evolve",
                "A few random links",
                "5 to 10 at first, room for 4 hidden units",
                "Schematic: example candidate",
                n_in=25,
                n_out=3,
                hidden=0,
                slots=4,
                links=7,
            ),
            panel(
                "genome",
                f"Run 1 in 2026: {first['n_edges']} links",
                "Hollow units lead nowhere or get no input",
                EV_TRAINED,
                tag=f"{first['n_edges']} links",
                edges=edges,
                scheme="r17",
                trained=True,
            ),
        ),
    }


def cards_new(src, start) -> dict[str, Any]:
    topo = {
        k: v["annual_refits"]["2026"] for k, v in src["topo19"]["architectures"].items()
    }
    three = ("3 weights", "Bitcoin, shares, bills")
    ins = ("28 indicators", "Bitcoin and economy")
    ksom, gas, oja = (
        topo[k]
        for k in (
            "KOHONEN_KSOM_REGIME",
            "GROWING_NEURAL_GAS_POLICY",
            "FASTWEIGHT_OJA_HOMEOSTATIC",
        )
    )
    cut, act, mod = (
        topo[k]
        for k in (
            "SELFSURGERY_GROW_PRUNE",
            "MORPHACT_BASIS_POLICY",
            "MODULAR_SPLIT_ROUTER",
        )
    )
    neat, tap = topo["NEAT_RECURRENT_POLICY"], topo["PLASTIC_REWIRING_TDNN"]
    fixed = src["corr19"]["core"]["morphact_repaired"]
    real = [
        np.asarray(q["weights"])[0] for q in src["bubble9"]["years"]["2026"]["layers"]
    ]
    top = int(np.argmax(np.abs(real[0]).mean(1)))
    top_name = src["bubble9"]["inputs"][top]
    zero4 = {
        k: src["r4"]["candidates"][k]["zero_epoch_share"] for k in ("N1", "N2", "N3")
    }
    dominant = act["dominant_basis_totals_across_9_seeds"]
    n5 = round((mod["final_active_modules_mean"] - mod["final_active_modules_min"]) * 9)
    share5 = [
        act["basis_mean_shares"][k]
        for k in ("gated_linear", "tanh", "relu", "sin_damped", "softsign")
    ]
    repaired = round(fixed["edge_density_mean"] * 560)
    n_links = round(tap["active_synapses_mean"])
    mean9 = "mean of 9 runs"
    refit9 = "Measured: refit 2026, mean of 9 runs"
    trunk = {"trunk": "64\n64", "state": "own\nposition", "market": "72\nvalues"}
    g18 = 1 / (1 + math.exp(-1.1))
    short = {8: "distance from the 2-year low"}.get(top, top_name)
    return {
        "BUBBLE_R9": card(
            False,
            "PART OF THE LEADING MODEL",
            ("14 price ratios", "returns, highs, swings"),
            ("3 dense layers", "14 → 24 → 12 → 7"),
            ("36 hidden", "24 + 12, tanh"),
            ("751 weights", "91 refitted on Bitcoin"),
            ("7 chances", "30-day return class"),
            panel(
                "real",
                "All 708 links; width = strength",
                "Blue: positive, orange: negative",
                EV_SEED,
                labels=["14", "24", "12", "7"],
                ref="round-9-strategy/bubble-network.json, 2026, network 1 of 5",
                _weights=start["bubble"],
            ),
            panel(
                "real",
                "Same network after training",
                f"Most used: {short}",
                EV_TRAINED,
                tag="98 markets",
                labels=["14", "24", "12", "7"],
                ref="round-9-strategy/bubble-network.json, 2026, network 1 of 5",
                _weights=real,
                trained=True,
            ),
        ),
        "STORM_R11": card(
            False,
            "NO CALENDAR, NO CYCLE",
            ("14 price ratios", "returns, highs, swings"),
            ("3 dense layers", "14 → 24 → 12 → 1"),
            ("36 hidden", "24 + 12, tanh"),
            ("673 weights", "per net, 15 nets"),
            ("1 chance", "1.5-swing fall, 30d"),
            panel(
                "mlp",
                "14 → 24 → 12 → 1",
                "Random start with small output weights",
                EV_CODE,
                layers=[8, 8, 6, 1],
                labels=["14", "24", "12", "1"],
            ),
            panel(
                "mlp",
                "Trained on markets and coins",
                "Holds less when the chance is high",
                EV_LOST,
                tag="15 networks",
                layers=[8, 8, 6, 1],
                labels=["14", "24", "12", "1"],
                trained=True,
            ),
        ),
        "RISK_R4": card(
            False,
            "0 OF 16 TESTS BETTER",
            ("12 to 18 values", "+ 64 days × 30 (N2, N3)"),
            ("3 dense / 5 conv", "N1, N2, N3 + 3 dense"),
            ("32 / 80 + 16", "N1 / N2 and N3"),
            ("599 to 5,095", "599 / 4,999 / 5,095"),
            ("7 corrections", "swings, range, fall"),
            panel(
                "risk",
                "Every correction starts at 0",
                "Forecast = published formula",
                EV_CODE,
            ),
            panel(
                "risk",
                "Small corrections remain",
                f"At zero: N1 {pct(zero4['N1'], 0)}, N2 {pct(zero4['N2'], 0)}, N3 {pct(zero4['N3'], 0)}",
                EV_LOST,
                tag="0 of 16 better",
                trained=True,
            ),
        ),
        "MACRO_R13": card(
            True,
            "SELECTED IN ROUND 13",
            ("41 weekly inputs", "27 shares + 14 economy"),
            ("free graph", "2 passes per week"),
            ("0 → up to 16", "final size not archived"),
            ("5 → evolved", "final links not archived"),
            ("1 crash chance", "10% fall in 3 months"),
            panel(
                "evolve",
                "4 random inputs + constant",
                "120 candidates, no hidden units",
                "Schematic: example candidate",
                n_in=42,
                n_out=1,
                hidden=0,
                slots=5,
                links=5,
                in_name="41 + 1",
            ),
            panel(
                "evolve",
                "Best of 60 rounds, limit 16 units",
                "Chosen on 1960 to 1989",
                "Schematic: final graph not archived",
                tag="not archived",
                n_in=42,
                n_out=1,
                hidden=0,
                slots=5,
                links=0,
                unknown=True,
                trained=True,
                in_name="41 + 1",
            ),
        ),
        "HORIZON_END_R18": card(
            False,
            "WINDOW 63, HORIZON 252",
            ("72 values + 3", "18 ch + own position"),
            ("3 dense layers", "+ gate that holds"),
            ("128 hidden", "64 + 64, GELU"),
            ("9,540 weights", "with layer norms"),
            three,
            panel(
                "holdgate",
                f"Keeps {g18:.2f} of its position",
                "Then about one third each",
                EV_CODE,
                gate=f"{g18:.2f}",
                **trunk,
            ),
            panel(
                "holdgate",
                "Learns when to let go",
                "Goal: wealth after costs in one year",
                EV_LOST,
                tag="1-year goal",
                gate="learned",
                trained=True,
                **trunk,
            ),
        ),
        "HORIZON_EXCURSION": card(
            False,
            "GAIN BEFORE LOSS LIMIT",
            ("72 values + 3", "18 ch + own position"),
            ("3 dense layers", "+ gate that holds"),
            ("128 hidden", "64 + 64, GELU"),
            ("9,540 weights", "with layer norms"),
            three,
            panel(
                "holdgate",
                f"Keeps {g18:.2f} of its position",
                "Same network, other training goal",
                EV_CODE,
                gate=f"{g18:.2f}",
                **trunk,
            ),
            panel(
                "holdgate",
                "Learns the path, not the end",
                "Goal: gain first, loss limit not hit",
                EV_LOST,
                tag="path goal",
                gate="learned",
                trained=True,
                **trunk,
            ),
        ),
        "KOHONEN_KSOM_REGIME": card(
            True,
            "SELECTED IN ROUND 19",
            ins,
            ("1 map + readout", "6 × 6 lattice"),
            ("36 → 36 units", f"{ksom['dead_units_mean']:.1f} unused at the end"),
            ("1,119 weights", "1,008 map + 111 readout"),
            three,
            panel(
                "lattice",
                "36 random days, not yet ordered",
                "Neighbors do not resemble each other",
                EV_CODE,
            ),
            panel(
                "lattice",
                "Neighbors stand for similar days",
                f"Order errors: {pct(ksom['topographic_error_mean'], 0)} of days",
                refit9,
                tag="ordered",
                trained=True,
            ),
        ),
        "GROWING_NEURAL_GAS_POLICY": card(
            True,
            "GROWS TO 24 UNITS",
            ins,
            ("1 graph + readout", "a unit every 60 steps"),
            (
                f"{gas['init_nodes_mean']:.0f} → {gas['final_nodes_mean']:.0f} units",
                "24 in all 9 runs",
            ),
            (
                f"4 → {gas['final_edges_mean']:.0f} links",
                f"9 runs: {gas['final_edges_min']:.0f} to {gas['final_edges_max']:.0f}",
            ),
            three,
            panel(
                "gas",
                "4 units in a ring",
                "127 weights with the readout",
                EV_CODE,
                nodes=4,
                links=4,
            ),
            panel(
                "gas",
                f"{gas['final_nodes_mean']:.0f} units, {gas['final_edges_mean']:.0f} links",
                f"{gas['edges_pruned_by_age_mean']:,.0f} old links were removed",
                EV_COUNT,
                tag="4 → 24 units",
                nodes=24,
                links=round(gas["final_edges_mean"]),
                trained=True,
            ),
        ),
        "FASTWEIGHT_OJA_HOMEOSTATIC": card(
            True,
            "FAST AND SLOW WEIGHTS",
            ins,
            ("2 dense layers", "+ fast matrix + gate"),
            (f"{oja['hidden_units_mean']:.0f} hidden", "fixed"),
            ("980 weights", "+ 448 fast values"),
            three,
            panel(
                "fast",
                "The fast matrix is empty",
                "Slow weights are random",
                EV_CODE,
                n_in=28,
                trace="0",
            ),
            panel(
                "fast",
                "Fast matrix at its limit of 2.5",
                f"Mean size {oja['trace_spectral_norm_mean_mean']:.2f}; keeps {oja['stay_gate_mean_mean']:.2f} of its position",
                refit9,
                tag="limit reached",
                n_in=28,
                trace=f"{oja['trace_spectral_norm_mean_mean']:.2f}",
                trained=True,
            ),
        ),
        "SELFSURGERY_GROW_PRUNE": card(
            True,
            "SPLITS AND PRUNES",
            ins,
            ("2 dense layers", "32 slots"),
            (
                f"12 → {cut['final_active_units_mean']:.1f} units",
                f"9 runs: {cut['final_active_units_min']:.0f} to {cut['final_active_units_max']:.0f}",
            ),
            (
                f"372 → {cut['active_input_edges_mean'] + cut['active_output_edges_mean']:.0f} links",
                f"{cut['synaptic_cuts_mean']:.0f} cut, splits add new",
            ),
            three,
            panel(
                "slots",
                "12 of 32 slots in use",
                "336 input + 36 output links",
                EV_CODE,
                slots=["live"] * 12 + ["idle"] * 20,
                per_col=8,
                n_out=3,
                label="12 units",
            ),
            panel(
                "slots",
                f"{cut['mitosis_splits_mean']:.0f} splits: 18 of 32 slots in use",
                f"{cut['synaptic_cuts_mean']:.0f} weak links were cut",
                EV_COUNT,
                tag="12 → 18 units",
                slots=["live"] * 12 + ["new"] * 6 + ["idle"] * 14,
                per_col=8,
                n_out=3,
                label="18 units",
                trained=True,
            ),
        ),
        "MORPHACT_BASIS_POLICY": card(
            True,
            "CHANGES ITS ACTIVATION",
            ins,
            ("2 dense layers", "5 shapes per unit"),
            (
                f"{act['hidden_units_mean']:.0f} → {act['hidden_units_mean']:.0f} hidden",
                "each mixes 5 shapes",
            ),
            (
                f"560 → {act['active_edges_mean']:.0f} links",
                f"*repaired run: {repaired}",
            ),
            three,
            panel(
                "shapes",
                "All units: one fifth of each shape",
                "560 links open",
                EV_CODE,
                shares=[0.2] * 5,
                names=["linear", "tanh", "ReLU", "sine", "softsign"],
            ),
            panel(
                "shapes",
                "Mean mix of the 20 units",
                f"Leading shape: ReLU {dominant['relu']}, sine {dominant['sin_damped']} of 180",
                refit9,
                tag="own shapes",
                shares=share5,
                names=["linear", "tanh", "ReLU", "sine", "softsign"],
                trained=True,
            ),
        ),
        "MODULAR_SPLIT_ROUTER": card(
            True,
            "SPECIALISTS SPLIT",
            ins,
            ("router + modules", "best 2 of up to 6"),
            (
                f"16 → {8 * mod['final_active_modules_mean']:.0f} units",
                f"2 → {mod['final_active_modules_mean']:.1f} modules of 8",
            ),
            (f"576 → {mod['active_parameters_mean']:,.0f}", "weights in use, mean"),
            three,
            panel(
                "modules",
                "2 of 6 modules in use",
                "8 units each",
                EV_CODE,
                states=["live"] * 2 + ["idle"] * 4,
            ),
            panel(
                "modules",
                f"{mod['module_splits_mean']:.0f} splits: 4 or 5 modules",
                f"A fifth module in {n5} of 9 runs",
                EV_COUNT,
                tag="2 → 4 or 5",
                states=["live"] * 2 + ["new"] * 2 + ["some", "idle"],
                trained=True,
            ),
        ),
        "NEAT_RECURRENT_POLICY": card(
            True,
            "EVOLVED GRAPH",
            ins,
            ("free graph", "4 ticks per day"),
            (
                f"0 → {neat['hidden_nodes_evolved_mean']:.1f} hidden",
                f"9 runs: {neat['hidden_nodes_evolved_min']:.0f} to {neat['hidden_nodes_evolved_max']:.0f}",
            ),
            (
                f"18 → {neat['enabled_edges_mean']:.1f} links",
                f"9 runs: {neat['enabled_edges_min']:.0f} to {neat['enabled_edges_max']:.0f}",
            ),
            three,
            panel(
                "evolve",
                "6 random inputs per output",
                "48 candidates, no hidden units",
                "Schematic: example candidate",
                n_in=28,
                n_out=3,
                hidden=0,
                slots=3,
                links=18,
            ),
            panel(
                "evolve",
                f"{neat['hidden_nodes_evolved_mean']:.0f} hidden units, {neat['enabled_edges_mean']:.0f} links (mean)",
                f"Links that run backward: {neat['recurrent_cyclic_edges_mean']:.1f} on average",
                EV_COUNT,
                tag="30 rounds",
                n_in=28,
                n_out=3,
                hidden=3,
                slots=3,
                links=18,
                trained=True,
            ),
        ),
        "PLASTIC_REWIRING_TDNN_R19": card(
            True,
            "COMPANION, NOT A MAIN TEST",
            ("63 days × 8", "8 daily channels"),
            ("3 sparse conv + 1", "gaps of 1, 3 and 9 days"),
            ("3 × 16 channels", "+ mean of 63 days"),
            (
                f"{n_links} → {n_links} links",
                f"{tap['synapses_reborn_total_mean']:.0f} moves in training",
            ),
            three,
            panel(
                "sparse",
                "Half of 1,920 links, at random",
                f"{n_links} links ({mean9})",
                EV_COUNT,
                share=n_links / 1920,
            ),
            panel(
                "sparse",
                f"{tap['synapses_reborn_total_mean']:.0f} times cut and regrown",
                "Weakest links go, new places are random",
                EV_COUNT,
                tag="same budget",
                share=n_links / 1920,
                moved=tap["synapses_reborn_total_mean"] / 1920,
                trained=True,
            ),
        ),
    }


def delay_bars(
    values: dict[str, float], bitcoin: float, limit: float
) -> dict[str, Any]:
    """Use the same unrounded delay mean for the Bitcoin bar and its reference."""
    return {
        "chart": "named_bars",
        "axis_note": "End value, mean of 0–5 days delay",
        "ref": bitcoin / 1e6,
        "bars": [
            {"label": label, "val": value / 1e6, "max": limit}
            for label, value in (values | {"Bitcoin": bitcoin}).items()
        ],
        "capstyle": "butt",
    }


def metrics_for(rd: str, key: str, src: dict[str, Any]) -> tuple[dict[str, Any], str]:
    """Panel (c) and the verdict line. All numbers come from the archived results."""
    kpi = lambda label, val, sub, good: {
        "label": label,
        "val": val,
        "sub": sub,
        "good": bool(good),
    }
    rhythm = src["comb8"]["RHYTHM"]

    if rd == "5":
        model = "C2" if key == "arch-ens" else key
        d1, d7 = (
            src["r5"]["all_models"][h][model]["gain_vs_present"]["A+B"]
            for h in ("gk1", "gk7")
        )
        end = src["swing8"][model]["rhythm"]
        worst = max(3.0, 1.15 * max(abs(d1), abs(d7)))
        return (
            {
                "chart": "bars_zero",
                "axis_note": "Lower error than the formula?",
                "bars": [
                    {"label": "1 day", "val": d1, "max_abs": worst},
                    {"label": "7 days", "val": d7, "max_abs": worst},
                ],
                "kpi1": kpi("1 DAY", f"{signed(d1, 2)}%", "error reduction", d1 > 0),
                "kpi2": kpi("7 DAYS", f"{signed(d7, 2)}%", "error reduction", d7 > 0),
                "foot": "Right of the line: better than the formula",
            },
            (
                f"Verdict: {signed(d1, 2)}% (1d) and {signed(d7, 2)}% (7d) vs. published formula. "
                f"With rhythm {usd(end)}; rhythm alone {usd(rhythm['final'])}."
            ),
        )
    if rd == "7":
        row = src["comb8"][key]
        ref, wins = rhythm["mean_later"], int(row["runs_better_than_rhythm"])
        return (
            {
                "chart": "dots_rhythm",
                "axis_note": "Nine runs against the rhythm",
                "runs": [round(v / 1e6, 3) for v in row["runs_mean_later"]],
                "ref": round(ref / 1e6, 3),
                "kpi1": kpi(
                    "END VALUE",
                    usd(row["mean_later"]),
                    f"no delay: {usd(row['final'])}",
                    row["mean_later"] > ref,
                ),
                "kpi2": kpi(
                    "RUNS AHEAD", f"{wins} / 9", f"rhythm {usd(ref)}", wins >= 5
                ),
                "foot": "$100,000 in 2020, mean of 0–5 days delay",
            },
            f"Verdict: {usd(row['mean_later'])} on average over delays of 0 to 5 days, rhythm alone {usd(ref)}. {wins} of 9 runs beat the rhythm.",
        )
    if rd == "12":
        test = src["test12"]
        auc = test["detection"][key]["gain_over_swing"]
        row = test["protection"][key]
        first, last = map(date.fromisoformat, test["days"])
        years = (last - first).days / 365.25
        growth = 100 * (row["growth"] - row["growth_constant"]) / years
        return (
            {
                "chart": "bars_dual_scale",
                "axis_note": "Gain in ranking and in growth",
                "bars": [
                    {"label": "ranking", "val": auc, "scale": 0.035},
                    {"label": "growth", "val": growth, "scale": 0.65},
                ],
                "kpi1": kpi("RANKING", signed(auc), "AUC vs. swing", auc > 0),
                "kpi2": kpi(
                    "GROWTH",
                    f"{signed(growth, 1)} pp",
                    "per yr vs. constant",
                    growth > 0,
                ),
                "foot": "Shares worldwide, 1990 to 2026",
            },
            f"Verdict: AUC {signed(auc)} against the swing alone, but {signed(growth, 1)} percentage points of growth per year against a constant share.",
        )
    if rd == "15":
        eq, co = src["test15"]["detection"]["models"], src["crypto15"]["six"]["models"]
        e, c, e0, c0 = (
            eq[key]["auc"],
            co[key]["auc"],
            eq["SWING"]["auc"],
            co["SWING"]["auc"],
        )
        extra = " It passed 0 of 4 main tests." if key == "MODULAR_SPLIT" else ""
        return (
            {
                "chart": "auc_compare",
                "axis_note": "Ranking of crashes (AUC)",
                "baseline": 0.5,
                "items": [
                    {"label": "shares", "val": round(e, 4), "ref": round(e0, 4)},
                    {"label": "6 coins", "val": round(c, 4), "ref": round(c0, 4)},
                ],
                "kpi1": kpi("SHARES", f"{e:.3f}", f"swing alone {e0:.3f}", e > e0),
                "kpi2": kpi("SIX COINS", f"{c:.3f}", f"swing alone {c0:.3f}", c > c0),
                "foot": "Bars from 0.50 chance; mark = swing",
            },
            f"Verdict: AUC {e:.3f} on shares (swing alone {e0:.3f}) and {c:.3f} on six coins ({c0:.3f})."
            + extra,
        )
    if rd == "16":
        m = src["test16"]["metrics"]
        q1 = lambda h, k: float(m["q1"][f"H{h}"]["1p5_sigma"]["models"][k]["auc"])
        q3 = lambda k: float(m["q3"]["H30"]["models"][k]["auc_up_vs_down_given_swing"])
        net, lin = (
            [round(q1(h, key), 4) for h in (7, 14, 30)],
            [round(q1(h, "HAR_LINEAR"), 4) for h in (7, 14, 30)],
        )
        d, d0 = q3(key), q3("HAR_LINEAR")
        tail = {
            "CLASSIC_TDNN": f" It passed {src['test16']['hypothesis_tests']['primary_passed_count']} main tests.",
            "SEQ2SEQ_WINDOW_TDNN": " It failed its control.",
        }.get(key, "")
        return (
            {
                "chart": "horizon_lines",
                "axis_note": "Ranking of large swings (AUC)",
                "net": net,
                "lin": lin,
                "kpi1": kpi(
                    "SWING, 30 DAYS",
                    f"{net[2]:.3f}",
                    f"linear {lin[2]:.3f}",
                    net[2] > lin[2],
                ),
                "kpi2": kpi("DIRECTION", f"{d:.3f}", f"linear {d0:.3f}", d > d0),
                "foot": "Green: network, orange: linear model",
            },
            f"Verdict: AUC {net[2]:.3f} for swings and {d:.3f} for direction (30 days); linear model {lin[2]:.3f} and {d0:.3f}."
            + tail,
        )
    if rd == "17":
        btc = src["test17"]["strategies"]["Always Bitcoin"]["mean_later"]
        row = src["test17"]["strategies"][key]
        p = row["holm_family_B"]["p_itself"]
        return (
            {
                "chart": "delay_curve",
                "axis_note": "End value by delay in days",
                "curve": [round(v / 1e6, 3) for v in row["later"]],
                "ref": round(btc / 1e6, 3),
                "kpi1": kpi(
                    "END VALUE",
                    usd(row["mean_later"]),
                    f"Bitcoin {usd(btc)}",
                    row["mean_later"] > btc,
                ),
                "kpi2": kpi(
                    "LARGEST FALL",
                    pct(row["max_dd"], 0),
                    "Bitcoin −77%",
                    row["max_dd"] > -0.55,
                ),
                "foot": "Orange line: holding Bitcoin",
            },
            f"Verdict: {usd(row['mean_later'])} on average over delays of 0 to 5 days, holding Bitcoin {usd(btc)}. Timing test: p = {p:.2f} after correction.",
        )
    if rd == "19":
        strategies = src["test19"]["strategies"]
        row = strategies[key]
        btc = strategies["Always Bitcoin"]["mean_later"]
        btc_lag0 = strategies["Always Bitcoin"]["final"]
        ridge = strategies["Static Ridge Policy Baseline"]["mean_later"]
        if key == "MORPHACT_BASIS_POLICY":
            repaired = src["corr19"]["verdict"]["primary_family"][key]
            tail = f"*Repaired {usd(repaired['mean_later_usd'])}, Holm p={repaired['p_itself_holm']:.4f}; failed coin panels."
        elif key == "PLASTIC_REWIRING_TDNN":
            tail = f"Trades {row['ann_turnover']:.1f}×/yr."
        else:
            p = row["holm_primary_family"]["p_itself_holm"]
            passed = src["test19"]["verdicts"]["primary_family"][key][
                "external_panels_passing"
            ]
            comparison = "above" if row["mean_later"] > btc else "below"
            tail = f"Holm p={p:.4f}; " + (
                f"{comparison} Bitcoin on the 0–5d mean."
                if passed
                else "failed coin panels."
            )
        return (
            {
                **delay_bars({"network": row["mean_later"], "linear": ridge}, btc, 1.3),
                "kpi1": kpi(
                    "END VALUE",
                    usd(row["mean_later"]),
                    f"no delay: {usd(row['final'])}",
                    row["mean_later"] > btc,
                ),
                "kpi2": kpi(
                    "LARGEST FALL",
                    pct(row["max_dd"], 0),
                    "Bitcoin −77%",
                    row["max_dd"] > -0.55,
                ),
                "foot": (
                    f"0–5d means: network ${row['mean_later']:,.0f}\n"
                    f"Bitcoin ${btc:,.0f}, linear ${ridge:,.0f}"
                ),
            },
            f"Verdict: {usd(row['mean_later'])}; Bitcoin {usd(btc_lag0)} (lag 0), ridge {usd(ridge)}. {tail}",
        )
    if key == "BUBBLE_R9":
        new = src["eval9"]["new"]
        both, solo, less = (
            new[k]
            for k in (
                "Rhythm + bubble network",
                "Bubble network alone",
                "Rhythm + network without the 90 markets",
            )
        )
        ref = rhythm["mean_later"]
        return (
            {
                "chart": "named_bars",
                "axis_note": "End value, mean of 0–5 days delay",
                "ref": round(ref / 1e6, 3),
                "bars": [
                    {
                        "label": "+ rhythm",
                        "val": round(both["mean_later"] / 1e6, 3),
                        "max": 3.6,
                    },
                    {
                        "label": "no mkts",
                        "val": round(less["mean_later"] / 1e6, 3),
                        "max": 3.6,
                    },
                    {
                        "label": "alone",
                        "val": round(solo["mean_later"] / 1e6, 3),
                        "max": 3.6,
                    },
                ],
                "kpi1": kpi(
                    "WITH RHYTHM",
                    usd(both["mean_later"]),
                    f"{both['runs_better_than_rhythm']}/9 runs ahead",
                    True,
                ),
                "kpi2": kpi(
                    "ALONE", usd(solo["mean_later"]), f"rhythm {usd(ref)}", False
                ),
                "foot": "No mkts: without training on 98 markets",
            },
            f"Verdict: alone {usd(solo['mean_later'])}, with the rhythm {usd(both['mean_later'])} (rhythm alone {usd(ref)}). Without the 98 markets {usd(less['mean_later'])}.",
        )
    if key == "STORM_R11":
        det, coin = (
            src["btc11"]["detection"]["1.5 swings in 30 days"],
            src["eval11"]["detection"],
        )
        b, b0, c, c0 = (
            float(q["auc"])
            for q in (
                det["Storm network"],
                det["Swing only"],
                coin["Storm network"],
                coin["Swing only"],
            )
        )
        return (
            {
                "chart": "auc_compare",
                "axis_note": "Ranking of great falls (AUC)",
                "baseline": 0.5,
                "items": [
                    {"label": "Bitcoin", "val": round(b, 4), "ref": round(b0, 4)},
                    {"label": "483 coins", "val": round(c, 4), "ref": round(c0, 4)},
                ],
                "kpi1": kpi("BITCOIN", f"{b:.3f}", f"swing alone {b0:.3f}", b > b0),
                "kpi2": kpi("483 COINS", f"{c:.3f}", f"swing alone {c0:.3f}", c > c0),
                "foot": "Bars from 0.50 chance; mark = swing",
            },
            f"Verdict: AUC {b:.3f} on Bitcoin (not blind), {c:.3f} on 483 new coins (swing alone {c0:.3f}). Both main tests failed.",
        )
    if key == "RISK_R4":
        gain = lambda n, q: float(
            src["r4"]["candidates"][n][q]["mean_loss"]["A+B"]["gain_vs_present_percent"]
        )
        s1, s7, q1, f7 = (gain("N4", q) for q in ("S1", "S7", "Q1", "F7"))
        return (
            {
                "chart": "bars_zero",
                "axis_note": "N4: lower error than the formula?",
                "bars": [
                    {"label": n, "val": round(v, 2), "max_abs": 3.0}
                    for n, v in (
                        ("1 day", s1),
                        ("7 days", s7),
                        ("range", q1),
                        ("fall", f7),
                    )
                ],
                "kpi1": kpi("1 DAY, N4", f"{signed(s1, 1)}%", "error reduction", False),
                "kpi2": kpi("BETTER", "0 / 16", "main tests", False),
                "foot": "Right of the line: better than the formula",
            },
            f"Verdict: N4 gained {signed(s1, 1)}% (1d), {signed(s7, 1)}% (7d), {signed(q1, 1)}% (range); 0 of 16 main tests beat the formula.",
        )
    if key == "MACRO_R13":
        det = src["test13"]["fresh"]["detection"]
        j, p, s = (
            float(det[k]["auc"])
            for k in ("EVOLUTION JOINT", "EVOLUTION PRICE", "SWING")
        )
        return (
            {
                "chart": "auc_compare",
                "axis_note": "12 new countries (AUC)",
                "baseline": 0.5,
                "items": [
                    {"label": "41 inputs", "val": round(j, 4), "ref": round(s, 4)},
                    {"label": "27 inputs", "val": round(p, 4), "ref": round(s, 4)},
                ],
                "kpi1": kpi("41 INPUTS", f"{j:.3f}", f"swing alone {s:.3f}", j > s),
                "kpi2": kpi("27 INPUTS", f"{p:.3f}", "without economy", p > s),
                "foot": "Bars from 0.50 chance; mark = swing",
            },
            f"Verdict: AUC {j:.3f} on 12 new countries, {p:.3f} without the 14 macro inputs, {s:.3f} for swing alone. Both tests failed.",
        )
    hold = src["test18"]["models_holdout"]
    if key == "HORIZON_END_R18":
        btc = hold["BUY_HOLD_BTC"]["portfolio"]["final"]
        net, ridge = hold["STATEFUL_HYSTERESIS_NET"], hold["RIDGE_RELATIVE_MATCHED_WH"]
        a, r = (
            float(net["forecast"]["mean_pairwise_auc"]),
            float(ridge["forecast"]["mean_pairwise_auc"]),
        )
        port = net["portfolio"]
        above = sum(v > btc for v in net["seeds"]["lag0_finals"])
        return (
            {
                "chart": "delay_curve",
                "axis_note": "End value by delay in days",
                "curve": [round(v / 1e6, 3) for v in port["delay_finals"]],
                "ref": round(btc / 1e6, 3),
                "kpi1": kpi(
                    "END VALUE",
                    usd(port["mean_0_5d_final"]),
                    f"Bitcoin {usd(btc)}",
                    port["mean_0_5d_final"] > btc,
                ),
                "kpi2": kpi("RANKING", f"{a:.3f}", f"ridge {r:.3f}", a > r),
                "foot": f"{above}/9 runs above Bitcoin at no delay",
            },
            f"Verdict: {usd(port['mean_0_5d_final'])} against {usd(btc)} for Bitcoin, but AUC {a:.3f} against {r:.3f} for ridge. It passed 0 of 6 main tests.",
        )
    assert key == "HORIZON_EXCURSION", key
    axes = src["ab18"]["axes"]["target_and_rebalancing"]
    get = lambda k: axes[k]["holdout_2020_2026"]
    path, end = (
        get("excursion__conviction_hysteresis"),
        get("endpoint__conviction_hysteresis"),
    )
    ap, ae = (
        float(path["forecast"]["mean_excursion_auc"]),
        float(end["forecast"]["mean_excursion_auc"]),
    )
    fp, fe = float(path["lag0"]["max_dd"]), float(end["lag0"]["max_dd"])
    vp, ve = float(path["mean_0_5d_final"]), float(end["mean_0_5d_final"])
    btc = hold["BUY_HOLD_BTC"]["portfolio"]["mean_0_5d_final"]
    return (
        {
            **delay_bars({"path": vp, "end value": ve}, btc, 1.0),
            "kpi1": kpi("END VALUE", usd(vp), f"other goal {usd(ve)}", vp > btc),
            "kpi2": kpi(
                "LARGEST FALL", pct(fp, 0), f"other goal {pct(fe, 0)}", fp > fe
            ),
            "foot": "Same network, 5 runs, two training goals",
        },
        f"0–5d means: path ${vp:,.0f}, end value ${ve:,.0f}, Bitcoin ${btc:,.0f}. AUC {ap:.3f} vs. {ae:.3f}; largest fall {pct(fp, 0)} vs. {pct(fe, 0)}.",
    )


def panel_b_evidence_class(spec: dict[str, Any]) -> str:
    """Classify panel (b) provenance as 'real', 'measured', or 'schematic'."""
    ev = str(spec["trained_graph"]["evidence"])
    if ev.startswith("Real"):
        return "real"
    if ev.startswith("Measured"):
        return "measured"
    return "schematic"


def verify_paper_captions(specs: list[dict[str, Any]], qmd_text: str) -> None:
    """Fail if any schematic Field Guide plate caption in paper.qmd omits 'schematic'."""
    captions: dict[str, str] = {}
    for m in re.finditer(r"!\[([^\]]+)\]\(figures/(study-\d+-atlas)\.pdf\)", qmd_text):
        captions[m.group(2)] = m.group(1)
    missing: list[str] = []
    for spec in specs:
        stem = spec["file_stem"]
        if stem not in captions:
            raise ValueError(f"Atlas plate {stem} missing from paper.qmd")
        if (
            spec.get("panel_b_evidence_class", panel_b_evidence_class(spec))
            == "schematic"
            and "schematic" not in captions[stem].lower()
        ):
            missing.append(stem)
    if missing:
        raise ValueError(
            f"Schematic Field Guide captions missing 'schematic' disclosure: {', '.join(missing)}"
        )


def build_specs(src: dict[str, Any], start: dict[str, Any]) -> list[dict[str, Any]]:
    """Combine the card texts with architecture, network states and results."""
    lines = [
        q.split("|")
        for q in (HERE / "atlas-cards.txt").read_text(encoding="utf-8").splitlines()
        if q.strip()
    ]
    assert len(lines) == 56, f"expected 56 cards, found {len(lines)}"
    cards = (
        cards_round_5(src)
        | cards_round_7(src)
        | cards_round_12(src, start)
        | cards_round_15(src, start)
        | cards_round_16(src)
        | cards_round_17(src)
        | cards_new(src, start)
    )
    specs = []
    for i, (rd, title, _shape, _in, _mid, _out, body, *rest) in enumerate(lines):
        key = rest[-1]
        lookup = (
            "PLASTIC_REWIRING_TDNN_R19"
            if (rd, key) == ("19", "PLASTIC_REWIRING_TDNN")
            else key
        )
        metrics, verdict = metrics_for(rd, key, src)
        sid = study_id_for_index(i)
        spec = {
            "index": i + 1,
            "study_id": sid,
            "file_stem": f"study-{sid}-atlas",
            "round": rd,
            "title": title,
            "key": key,
            **cards.pop(lookup),
            "metrics": metrics,
            "mechanism_note": body,
            "verdict_note": verdict,
        }
        spec["badge_label"] = (
            "SELF-MODIFYING" if spec["self_modifying"] else "FIXED TOPOLOGY"
        )
        spec["panel_b_evidence_class"] = panel_b_evidence_class(spec)
        specs.append(spec)
    assert not cards, f"cards without a line in atlas-cards.txt: {list(cards)}"
    assert len({s["study_id"] for s in specs}) == len({s["title"] for s in specs}) == 56
    return specs


def without_arrays(value: Any) -> Any:
    """Leave out the large arrays (keys with an underscore); they stay in `research/`."""
    if isinstance(value, dict):
        # Keep the dollar bars and reference line at their plotted precision.
        # Rounding to five decimals in millions loses individual dollars.
        exact = {"bars", "ref"} if value.get("chart") == "named_bars" else set()
        return {
            k: v if k in exact else without_arrays(v)
            for k, v in value.items()
            if not k.startswith("_")
        }
    if isinstance(value, (list, tuple)):
        return [without_arrays(v) for v in value]
    if isinstance(value, float):
        return round(value, 5)
    return value


class PlateCanvas:
    """Wrapper tracking every text artist and its strictly enforced container bounds."""

    def __init__(self, ax: mpl.axes.Axes) -> None:
        self.ax = ax
        self.ax.set(xlim=(0, WIDTH_PT), ylim=(Y_BASE, Y_BASE + HEIGHT_PT))
        self.ax.axis("off")
        self.text_records: list[
            tuple[mpl.text.Text, tuple[float, float, float, float], str]
        ] = []

    def txt(
        self,
        x: float,
        y: float,
        text: str,
        size: float = 7.0,
        color: str = NAVY,
        bold: bool = False,
        ha: str = "left",
        va: str = "center",
        bounds: tuple[float, float, float, float] = (2.0, -3.0, WIDTH_PT - 2.0, 281.0),
        linespacing: float = 1.22,
        tag: str = "",
    ) -> mpl.text.Text:
        art = self.ax.text(
            x,
            y,
            text,
            ha=ha,
            va=va,
            color=color,
            fontsize=max(size, MIN_FONT_PT),
            fontweight="bold" if bold else "normal",
            linespacing=linespacing,
            zorder=6,
        )
        self.text_records.append((art, bounds, tag or text))
        return art

    def rbox(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fc: str,
        ec: str = "none",
        lw: float = 0.8,
        r: float = 3.5,
        ls: str = "-",
        zorder: int = 1,
    ) -> None:
        self.ax.add_patch(
            FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle=f"round,pad=0,rounding_size={r}",
                facecolor=fc,
                edgecolor=ec,
                linewidth=lw,
                linestyle=ls,
                zorder=zorder,
            )
        )

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: str = BLUE,
        lw: float = 1.0,
        ls: str = "-",
        alpha: float = 1.0,
        zorder: float = 2,
        capstyle: str = "round",
    ) -> None:
        self.ax.plot(
            [x1, x2],
            [y1, y2],
            color=color,
            linewidth=lw,
            linestyle=ls,
            alpha=alpha,
            solid_capstyle=capstyle,
            zorder=zorder,
        )

    def node(
        self,
        x: float,
        y: float,
        r: float = 3.4,
        fc: str = BLUE,
        ec: str = WHITE,
        lw: float = 0.7,
        ls: str = "-",
        zorder: int = 4,
    ) -> None:
        self.ax.add_patch(
            Circle(
                (x, y),
                radius=r,
                facecolor=fc,
                edgecolor=ec,
                linewidth=lw,
                linestyle=ls,
                zorder=zorder,
            )
        )

    def arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: str = GREY,
        lw: float = 1.0,
        rad: float = 0.0,
        ls: str = "-",
        ms: float = 7.0,
        zorder: int = 3,
    ) -> None:
        style = f"arc3,rad={rad}" if rad != 0.0 else "arc3,rad=0"
        self.ax.add_patch(
            FancyArrowPatch(
                (x1, y1),
                (x2, y2),
                connectionstyle=style,
                arrowstyle="-|>",
                mutation_scale=ms,
                linewidth=lw,
                linestyle=ls,
                color=color,
                zorder=zorder,
            )
        )


def _ys(n: int, y_low: float, y_high: float) -> list[float]:
    if n <= 1:
        return [0.5 * (y_low + y_high)]
    return [float(v) for v in np.linspace(y_low, y_high, n)]


LABEL_Y = 73.5  # row of the labels below a drawing
Y0, Y1 = 85.0, 164.0  # range of the drawing itself


class Frame:
    """The drawing area of one panel, with the shared pieces of all network drawings."""

    def __init__(self, c: PlateCanvas, px: float, pw: float, trained: bool) -> None:
        self.c, self.px, self.pw, self.trained = c, px, pw, trained
        self.x0, self.x1 = px + 9.0, px + pw - 9.0
        self.link = BLUE if trained else MUTED

    def label(
        self,
        x: float,
        text: str,
        half: float = 18.0,
        color: str = NAVY,
        y: float = LABEL_Y,
        size: float = 5.7,
        bold: bool = True,
    ) -> None:
        lo, hi = max(self.px + 2, x - half), min(self.px + self.pw - 2, x + half)
        self.c.txt(
            x,
            y,
            text,
            size=size,
            color=color,
            bold=bold,
            ha="center",
            bounds=(lo, y - 7, hi, y + 7),
        )

    def box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        text: str,
        fc: str = PALE_BLUE,
        ec: str = BLUE,
        color: str = NAVY,
        size: float = 5.4,
        ls: str = "-",
    ) -> None:
        """Box with centered text; x and y are the center."""
        self.c.rbox(x - w / 2, y - h / 2, w, h, fc, ec, lw=0.8, r=2.4, ls=ls)
        if text:
            self.c.txt(
                x,
                y,
                text,
                size=size,
                color=color,
                bold=True,
                ha="center",
                bounds=(x - w / 2, y - h / 2, x + w / 2, y + h / 2),
            )

    def layers(
        self,
        xs,
        counts,
        labels,
        y0: float = Y0,
        y1: float = Y1,
        zero_head: bool = False,
        half: float = 18.0,
    ) -> list[list[float]]:
        """Fully connected layers. All links have the same width, because no strength is claimed."""
        cols = [
            _ys(n, y0 + 1.5 * max(0, 8 - n), y1 - 1.5 * max(0, 8 - n)) for n in counts
        ]
        for li in range(len(xs) - 1):
            last = zero_head and li == len(xs) - 2
            for ya in cols[li]:
                for yb in cols[li + 1]:
                    self.c.line(
                        xs[li],
                        ya,
                        xs[li + 1],
                        yb,
                        RUST if last else self.link,
                        lw=0.6 if last else 0.5,
                        ls=":" if last else "-",
                        alpha=0.6 if last else (0.5 if self.trained else 0.55),
                    )
        for li, (x, ys) in enumerate(zip(xs, cols)):
            color = BLUE if li == 0 else (TEAL if li == len(xs) - 1 else NAVY)
            for y in ys:
                self.c.node(x, y, r=2.5, fc=color)
            self.label(x, labels[li], half=half)
        return cols


def scaled_line(
    c: PlateCanvas,
    x1,
    y1,
    x2,
    y2,
    w: float,
    unit: float,
    cap: float = 2.4,
    alpha: float = 0.85,
) -> None:
    """Link whose width is proportional to its real weight; blue positive, orange negative."""
    if w == 0:
        c.line(x1, y1, x2, y2, MUTED, lw=0.45, ls=":", alpha=0.7)
    else:
        c.line(
            x1,
            y1,
            x2,
            y2,
            BLUE if w > 0 else RUST,
            lw=max(0.12, min(cap, abs(w) * unit)),
            alpha=alpha,
        )


def draw_mlp(f: Frame, g: dict[str, Any]) -> None:
    skip = g.get("skip")
    xs = np.linspace(f.x0 + 6, f.x1 - 11, len(g["layers"]))
    top = Y1 - 19 if skip else Y1
    cols = f.layers(
        xs,
        g["layers"],
        g["labels"],
        y1=top,
        zero_head=bool(g.get("zero_head")),
        half=20 if len(xs) > 4 else 22,
    )
    if skip:
        mid = f.px + f.pw / 2
        f.box(mid, Y1 - 3, 120, 12, skip, PALE_TEAL, TEAL, TEAL, size=6.6)
        f.c.arrow(xs[0], cols[0][-1] + 3, mid - 60, Y1 - 3, color=TEAL, lw=1.1, ms=5)
        f.c.arrow(mid + 60, Y1 - 3, xs[-1], cols[-1][-1] + 3, color=TEAL, lw=1.1, ms=5)


def draw_hybrid(f: Frame, g: dict[str, Any]) -> None:
    c, small = f.c, bool(g.get("small"))
    x_in, x_h, x_j, x_o = f.x0 + 5, f.x0 + 42, f.x0 + 90, f.x1 - 5
    ins, hid = _ys(4 if small else 7, 116, Y1 - 1), _ys(4 if small else 6, 119, Y1 - 4)
    for ya in ins:
        for yb in hid:
            c.line(x_in, ya, x_h, yb, f.link, lw=0.5, alpha=0.5)
    net_w, partner_w = g.get("net_w"), g.get("partner_w")
    width = lambda w: 1.2 if w is None else 0.4 + 4.5 * w
    c.line(
        x_h + 3,
        140,
        x_j,
        131,
        BLUE if f.trained else MUTED,
        lw=width(net_w),
        ls="-" if f.trained else ":",
    )
    c.line(x_in + 32, 95, x_j, 112, TEAL, lw=width(partner_w))
    for y in ins:
        c.node(x_in, y, r=2.4, fc=BLUE)
    for y in hid:
        c.node(x_h, y, r=2.6, fc=NAVY)
    f.box(x_in + 14, 95, 44, 14, g["partner"], PALE_TEAL, TEAL, TEAL, size=5.8)
    f.box(x_j, 121.5, 30, 20, g["join"], "#FFF3EB", RUST, RUST, size=6.0)
    c.arrow(x_j + 15, 121.5, x_o - 4, 121.5, color=NAVY, lw=1.1, ms=6)
    c.node(x_o, 121.5, r=3.4, fc=TEAL)
    f.label(x_in + 2, g["in_n"], half=12)
    f.label(x_h, g["hid_n"], half=12)
    f.label(x_o - 4, "output", half=16, color=TEAL)


def draw_gate(f: Frame, g: dict[str, Any]) -> None:
    c, names, weights = f.c, g["names"], g["weights"]
    x_in, x_h, x_b, x_o = f.x0 + 2, f.x0 + 20, f.x0 + 54, f.x1 - 4
    ys = _ys(len(names), Y1 - 1, Y0 + 1)
    hid = _ys(6, 100, 149)
    for ya in _ys(6, 96, 153):
        for yb in hid:
            c.line(x_in, ya, x_h, yb, f.link, lw=0.45, alpha=0.5)
        c.node(x_in, ya, r=2.3, fc=BLUE)
    for name, y, w in zip(names, ys, weights or [None] * len(names)):
        c.line(x_h, 124.5, x_b - 20, y, f.link, lw=0.6, alpha=0.6)
        strong = w is not None and f.trained and w > 1.25 / len(names)
        f.box(
            x_b,
            y,
            40,
            8.8,
            name,
            PALE_TEAL if strong else PALE_BLUE,
            TEAL if strong else BORDER_BLUE,
            size=6.6,
        )
        if w is None:
            c.line(x_b + 20, y, x_o - 3, 124.5, BLUE, lw=0.7, alpha=0.7)
        else:  # bar and number: the measured or exact weight
            c.line(x_b + 22, y, x_b + 22 + 80 * w, y, TEAL if strong else MUTED, lw=4.2)
            c.txt(
                x_b + 24.5 + 80 * w,
                y,
                f"{100 * w:.0f}%",
                size=6.6,
                color=NAVY,
                bold=strong,
                bounds=(x_b + 21, y - 5, f.px + f.pw - 1, y + 5),
            )
    for y in hid:
        c.node(x_h, y, r=2.5, fc=NAVY)
    if weights is None:
        c.node(x_o, 124.5, r=3.4, fc=TEAL)
    f.label(x_in + 1, g["in_label"], half=9)
    f.label(x_h, g["hid_label"], half=9)
    f.label(x_b + 26, "softmax weights", half=38, color=TEAL)


def draw_gru(f: Frame, g: dict[str, Any]) -> None:
    c = f.c
    xs = np.linspace(f.x0 + 11, f.x0 + 98, 4)
    x_o, y = f.x1 - 6, 126.0
    for i, (x, name) in enumerate(zip(xs, g["cells"])):
        f.box(x, 92, 23, 11, name, size=5.2)
        c.arrow(x, 98, x, y - 11, color=BLUE, lw=0.9, ms=5)
        f.box(
            x,
            y,
            21,
            20,
            "GRU",
            PALE_TEAL if f.trained else "#E4EEF7",
            TEAL if f.trained else BLUE,
            size=5.6,
        )
        if i < 3:
            c.arrow(x + 11, y, xs[i + 1] - 11, y, color=NAVY, lw=1.1, ms=5.5)
    zero = bool(g.get("zero_head"))
    c.arrow(
        xs[-1] + 11,
        y,
        x_o - 3,
        y,
        color=RUST if zero else TEAL,
        lw=1.1,
        ls=":" if zero else "-",
        ms=5.5,
    )
    c.node(x_o, y, r=3.4, fc=TEAL)
    if g.get("skip"):
        mid = f.px + f.pw / 2 - 4
        f.box(mid, 156, 118, 12, g["skip"], PALE_TEAL, TEAL, TEAL, size=6.6)
        c.arrow(mid + 59, 156, x_o, y + 5, color=TEAL, lw=1.1, ms=5)
    f.label(0.5 * (xs[0] + xs[-1]), g["label"], half=52)
    f.label(x_o - 1, "out", half=10, color=TEAL)


def draw_reservoir(f: Frame, g: dict[str, Any]) -> None:
    c, cx, cy, x_in, x_o = f.c, f.px + 70, 124.0, f.x0 + 4, f.x1 - 5
    c.ax.add_patch(
        Circle(
            (cx, cy),
            radius=37,
            facecolor=PALE_BLUE,
            edgecolor=BLUE,
            linewidth=1.0,
            linestyle="--",
            zorder=1,
        )
    )
    rng = np.random.default_rng(12)
    pts = []
    while len(pts) < 60:
        x, y = rng.uniform(-34, 34, 2)
        if x * x + y * y < 34**2 and all(
            (x - a) ** 2 + (y - b) ** 2 > 28 for a, b in pts
        ):
            pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        for j in rng.choice(60, 2, replace=False):
            c.line(
                cx + x, cy + y, cx + pts[j][0], cy + pts[j][1], BLUE, lw=0.35, alpha=0.3
            )
    for y in _ys(6, 100, 148):
        c.node(x_in, y, r=2.4, fc=BLUE)
        c.line(x_in, y, cx - 35, 0.6 * y + 0.4 * cy, MUTED, lw=0.6, alpha=0.7)
    for x, y in pts:
        c.node(cx + x, cy + y, r=1.6, fc=NAVY, lw=0.3)
    for y in _ys(7, 104, 144):
        c.line(
            cx + math.sqrt(37**2 - (y - cy) ** 2),
            y,
            x_o,
            cy,
            TEAL if f.trained else RUST,
            lw=1.0 if f.trained else 0.7,
            ls="-" if f.trained else ":",
            alpha=0.8,
        )
    c.node(x_o, cy, r=3.4, fc=TEAL)
    f.label(x_in + 2, "27", half=10)
    f.label(cx, "300 units, 60 drawn", half=38)
    f.label(x_o - 1, g["readout"], half=11, color=TEAL)


def draw_masks(f: Frame, g: dict[str, Any]) -> None:
    """Every real link of the sparse network of Round 12."""
    c = f.c
    before, after = g["_masks"]
    xs = np.linspace(f.x0 + 5, f.x1 - 5, 4)
    cols = [_ys(n, Y1, Y0) for n in (27, 96, 48)] + [[124.5]]
    for li, (a, b) in enumerate(zip(before, after)):
        for i, j in np.argwhere(a | b):
            p = (xs[li], cols[li][i], xs[li + 1], cols[li + 1][j])
            if g["state"] == "before":
                if a[i, j]:
                    c.line(*p, BLUE, lw=0.28, alpha=0.6)
            elif a[i, j] and b[i, j]:
                c.line(*p, BLUE, lw=0.28, alpha=0.55)
            elif b[i, j]:
                c.line(*p, EMERALD, lw=0.42, alpha=0.8)
            else:
                c.line(*p, RUST, lw=0.2, ls=":", alpha=0.45, zorder=1)
    for x, ys, r in zip(xs, cols, (1.2, 0.55, 0.8, 3.2)):
        for y in ys:
            c.node(
                x,
                y,
                r=r,
                fc=BLUE if x == xs[0] else (TEAL if x == xs[-1] else NAVY),
                lw=0.0 if r < 3 else 0.7,
            )
    for x, n in zip(xs, ("27", "96", "48", "1")):
        f.label(x, n, half=12)


def draw_slots(f: Frame, g: dict[str, Any]) -> None:
    """A pool of units: in use, new, removed or empty. Counts are exact."""
    c, slots, per = f.c, g["slots"], int(g["per_col"])
    cols = math.ceil(len(slots) / per)
    x_in, x_o = f.x0 + 4, f.x1 - 5
    dx = min(13.0, 62.0 / max(1, cols))
    cx = f.px + f.pw / 2 - 1
    xs = [cx + (k - (cols - 1) / 2) * dx for k in range(cols)]
    ys = _ys(per, Y1 - 4, Y0 + 4)
    left, right = xs[0] - 6.5, xs[-1] + 6.5
    outs = _ys(g["n_out"], 108, 141)
    r = min(3.4, 0.36 * (ys[0] - ys[1]), 0.36 * dx)
    for y in _ys(7, 94, 155):
        c.node(x_in, y, r=2.4, fc=BLUE)
        for k in range(per):
            if any(s in ("live", "new") for s in slots[k::per]):
                c.line(x_in, y, left, ys[k], f.link, lw=0.4, alpha=0.45)
    for k in range(per):
        if any(s in ("live", "new") for s in slots[k::per]):
            for yo in outs:
                c.line(
                    right,
                    ys[k],
                    x_o,
                    yo,
                    TEAL if f.trained else MUTED,
                    lw=0.55,
                    alpha=0.6,
                )
    c.rbox(
        left,
        Y0 - 1,
        right - left,
        Y1 - Y0 + 2,
        WHITE,
        BORDER_PURPLE if f.trained else BORDER_BLUE,
        lw=0.7,
        r=3,
    )
    style = {
        "live": {"fc": NAVY},
        "new": {"fc": EMERALD},
        "cut": {"fc": PALE_RUST, "ec": RUST, "lw": 0.9, "ls": "--"},
        "idle": {"fc": WHITE, "ec": MUTED, "lw": 0.6, "ls": "--"},
    }
    for i, s in enumerate(slots):
        c.node(xs[i // per], ys[i % per], r=r, **style[s])
    for y in outs:
        c.node(x_o, y, r=3.0, fc=TEAL)
    f.label(x_in + 3, "inputs", half=15)
    f.label(cx, g["label"], half=34, color=EMERALD if f.trained else NAVY)
    f.label(x_o - 4, "output", half=15, color=TEAL)


GENOME = {
    "r17_names": {
        "ret_3m": "3 months",
        "ret_2y": "2 years",
        "dist_1y_high": "1y high",
        "vol_1m_vs_1y": "1m/1y sw",
        "days_since_1y_high": "days high",
        "msci_mom63": "shares 3m",
        "msci_vol": "shares sw",
        "risk_stress21": "stress",
        "risk_credit": "credit",
        "prev_risky_weight": "position",
    },
    "r17_out": {"logit_BTC": "BTC", "logit_MSCI": "shares", "logit_TBILL": "bills"},
}


def draw_genome(f: Frame, g: dict[str, Any]) -> None:
    """The real evolved graph with its real weights."""
    c = f.c
    if g["scheme"] == "r12":
        name = lambda k: INPUTS_27[k] if k < 27 else "constant"
        edges = [
            (f"H{i - 28}" if i >= 28 else name(i), "out" if j == 16 else f"H{j}", w)
            for i, j, w in g["edges"]
        ]
        outs = ["out"]
    else:
        fix = GENOME["r17_names"] | GENOME["r17_out"]
        edges = [(fix.get(a, a), fix.get(b, b), w) for a, b, w in g["edges"]]
        outs = list(GENOME["r17_out"].values())
    hidden = sorted(
        {n for a, b, _ in edges for n in (a, b) if n[0] == "H" and n[1:].isdigit()}
    )
    ins = list(dict.fromkeys(a for a, _, _ in edges if a not in hidden))
    x_in, x_h, x_o = f.x0 + 16, f.px + 85, f.x1 - (11 if len(outs) > 1 else 5)
    h = min(10.0, 80.0 / len(ins) - 0.9)
    pos = {n: (x_in, y) for n, y in zip(ins, _ys(len(ins), Y1 - 2, Y0 + 2))}
    pos |= {
        n: (x_h, y)
        for n, y in zip(
            hidden, _ys(len(hidden), 157, 93) if len(hidden) > 1 else [148.0]
        )
    }
    pos |= {n: (x_o, y) for n, y in zip(outs, _ys(len(outs), 146, 102))}
    fed, used = {b for _, b, _ in edges}, {a for a, _, _ in edges}
    for a, b, w in edges:
        color = MUTED if w is None else (BLUE if w > 0 else RUST)
        width = 0.8 if w is None else min(2.6, 0.5 + 0.8 * abs(w))
        (xa, ya), (xb, yb) = pos[a], pos[b]
        if a == b:
            c.arrow(
                xa + 2.8,
                ya + 3.4,
                xa - 2.8,
                ya + 3.4,
                color=color,
                lw=width,
                rad=1.7,
                ms=5,
            )
            continue
        start = xa + 21 if a in ins else xa + 4
        stop = xb - (13.5 if len(outs) > 1 else 4.5) if b in outs else xb - 4.5
        c.arrow(start, ya, stop, yb, color=color, lw=width, ms=4.5)
    for n in ins:
        special = n in ("position", "constant")
        f.box(
            *pos[n],
            42,
            h,
            n,
            PALE_PURPLE if special else PALE_BLUE,
            PURPLE if special else BLUE,
            size=6.6,
        )
    for n in hidden:
        whole = n in fed and n in used
        c.node(
            *pos[n],
            r=4.0,
            fc=EMERALD if whole else WHITE,
            ec=WHITE if whole else EMERALD,
            lw=0.9,
            ls="-" if whole else "--",
        )
    for n in outs:
        if len(outs) > 1:
            f.box(*pos[n], 27, 10.5, n, PALE_TEAL, TEAL, TEAL, size=6.6)
        else:
            c.node(*pos[n], r=3.6, fc=TEAL)
    f.label(x_in + 3, "inputs", half=18)
    if hidden:
        f.label(x_h, "hidden", half=18, color=EMERALD)
    f.label(x_o - 3, "output", half=16, color=TEAL)


def draw_evolve(f: Frame, g: dict[str, Any]) -> None:
    """Example of a graph that follows the exact rules and counts; the archive has no graph."""
    c, rng = f.c, np.random.default_rng(13)
    x_in, x_h, x_o = f.x0 + 5, f.px + 78, f.x1 - 5
    ins, outs = _ys(g["n_in"], Y1, Y0), _ys(g["n_out"], 146, 103)
    slots = _ys(g["slots"], 152, 97)
    n_h, n = int(g["hidden"]), int(g["links"])
    if n_h == 0 and n:
        per = -(-n // len(outs))
        links = [
            (int(i), o)
            for o in range(len(outs))
            for i in rng.choice(g["n_in"], per, replace=False)
        ][:n]
        for i, o in links:
            c.line(x_in, ins[i], x_o, outs[o], BLUE, lw=0.8, alpha=0.75)
    elif n:
        used = 0
        for h in range(n_h):
            for i in rng.choice(g["n_in"], 2, replace=False):
                c.line(x_in, ins[int(i)], x_h, slots[h], EMERALD, lw=0.95, alpha=0.85)
            c.line(
                x_h, slots[h], x_o, outs[h % len(outs)], EMERALD, lw=0.95, alpha=0.85
            )
            used += 3
        for k, i in enumerate(rng.choice(g["n_in"], n - used, replace=False)):
            c.line(x_in, ins[int(i)], x_o, outs[k % len(outs)], BLUE, lw=0.8, alpha=0.6)
    for y in ins:
        c.node(x_in, y, r=1.1, fc=BLUE, lw=0.0)
    for k, y in enumerate([] if g.get("unknown") else slots):
        live = k < n_h
        c.node(
            x_h,
            y,
            r=3.8 if live else 3.2,
            fc=EMERALD if live else WHITE,
            ec=WHITE if live else MUTED,
            lw=0.7,
            ls="-" if live else "--",
        )
    if g.get("unknown"):
        f.box(
            f.px + f.pw / 2,
            124.5,
            94,
            25,
            "Forecasts archived;\ngraph unavailable",
            WHITE,
            MUTED,
            GREY,
            size=6.6,
            ls="--",
        )
    for y in outs:
        c.node(x_o, y, r=3.3, fc=TEAL)
    f.label(x_in + 5, g.get("in_name", f"{g['n_in']} in"), half=14)
    if not g.get("unknown"):
        f.label(x_h, "hidden", half=20, color=EMERALD if n_h else GREY)
    f.label(x_o - 3, f"{g['n_out']} out", half=14, color=TEAL)


def draw_hubs(f: Frame, g: dict[str, Any]) -> None:
    """Round 15: the six strongest inputs with their real links, before and after training."""
    c, edges, n = f.c, g["edges"], int(g["n_hidden"])
    hubs = list(dict.fromkeys(i for i, _, _ in edges))
    live, born = set(g["live"]), set(g.get("born", []))
    traffic, mix = g.get("traffic"), g.get("mix")
    x_in, x_h, x_o = f.x0 + 15, f.px + 90, f.x1 - 5
    y_in = dict(zip(hubs, _ys(6, Y1 - 4, Y0 + 4)))
    groups = n // 6 if traffic else 1
    if traffic:  # modules of six units with a gap in between
        ys = [Y1 - 1 - k * 1.95 - (k // 6) * 2.0 for k in range(n)]
    else:
        ys = _ys(n, Y1 - 1, Y0 + 1)
    step = ys[0] - ys[1]
    for i, j, w in edges:
        scaled_line(c, x_in + 20, y_in[i], x_h - 2, ys[j], w, unit=3.6)
    r = min(2.4, 0.42 * step)
    x_right = x_h + (28 if mix else 2)
    for j, y in enumerate(ys):
        on = j in live
        if on and not traffic:
            c.line(
                x_right, y, x_o, 124.5, TEAL if f.trained else MUTED, lw=0.45, alpha=0.6
            )
        c.node(
            x_h,
            y,
            r=r,
            fc=EMERALD if j in born else (NAVY if on else WHITE),
            ec=WHITE if on else MUTED,
            lw=0.3 if on else 0.45,
        )
        if mix:
            x = x_h + 4
            for part, color in zip(mix[j], (BLUE, TEAL, RUST, PURPLE, AMBER)):
                c.ax.add_patch(
                    Rectangle(
                        (x, y - 0.36 * step),
                        24 * part,
                        0.72 * step,
                        facecolor=color,
                        edgecolor="none",
                        zorder=4,
                    )
                )
                x += 24 * part
    if traffic:
        for m in range(groups):
            y = float(np.mean(ys[6 * m : 6 * m + 6]))
            share = traffic[m]
            if share == 0:
                continue
            c.line(
                x_h + 4,
                y,
                x_o - 3,
                124.5,
                TEAL if f.trained else MUTED,
                lw=0.9 if share is None else 0.5 + 5 * share,
                alpha=0.75,
            )
            if share is not None:
                c.rbox(
                    x_h + 5, y - 4.5, 19, 9, WHITE, BORDER_TEAL, lw=0.5, r=1.6, zorder=5
                )
                c.txt(
                    x_h + 14.5,
                    y,
                    f"{100 * share:.0f}%",
                    size=6.6,
                    color=TEAL,
                    bold=True,
                    ha="center",
                    bounds=(x_h + 4, y - 5.5, x_h + 25, y + 5.5),
                )
    for i in hubs:
        f.box(x_in, y_in[i], 40, 10.2, INPUTS_27[i], size=6.6)
    if g.get("side"):
        f.box(x_o - 11, 150, 32, 18.5, g["side"], PALE_PURPLE, PURPLE, PURPLE, size=6.6)
    c.node(x_o, 124.5, r=3.3, fc=TEAL)
    f.label(x_in + 3, "6 of 27", half=17)
    if mix:
        for x, name, color in zip(
            (60, 78, 97, 116, 134),
            ("line", "tanh", "ReLU", "sine", "bell"),
            (BLUE, TEAL, RUST, PURPLE, AMBER),
        ):
            f.label(f.px + x, name, half=12, color=color, size=6.6)
    else:
        f.label(
            x_h,
            f"{len(live)} units" if len(live) == n else f"{len(live)} of {n} units",
            half=26,
            color=EMERALD if born else NAVY,
        )
        f.label(x_o - 1, "out", half=10, color=TEAL)


def draw_real(f: Frame, g: dict[str, Any]) -> None:
    """All links of the bubble network with their real weights."""
    c = f.c
    xs = np.linspace(f.x0 + 5, f.x1 - 5, 4)
    cols = [_ys(n, Y1, Y0) for n in (14, 24, 12, 7)]
    for li, w in enumerate(g["_weights"]):
        for i, j in np.ndindex(*w.shape):
            scaled_line(
                c,
                xs[li],
                cols[li][i],
                xs[li + 1],
                cols[li + 1][j],
                float(w[i, j]),
                unit=1.1,
                cap=1.8,
                alpha=min(0.9, 0.08 + 1.1 * abs(float(w[i, j]))),
            )
    for li, (x, ys) in enumerate(zip(xs, cols)):
        for y in ys:
            c.node(
                x,
                y,
                r=(2.2, 1.4, 2.4, 2.6)[li],
                fc=BLUE if li == 0 else (TEAL if li == 3 else NAVY),
                lw=0.4,
            )
        f.label(x, g["labels"][li], half=12)


def draw_bars(f: Frame, g: dict[str, Any]) -> None:
    """One bar per past day (from zero), then the rest of the network as a chain."""
    c, values = f.c, g["values"]
    xa, xb, base, high = f.x0 - 1, f.px + f.pw - 9, 90.0, 126.0
    n = len(values) if values is not None else int(g["n"])
    step = (xb - xa) / n
    if values is None:
        c.rbox(xa, base, xb - xa, 15, PALE_BLUE, BLUE, lw=0.7, r=2)
        c.txt(
            (xa + xb) / 2,
            base + 7.5,
            "63 days × 8 channels",
            size=5.6,
            color=BLUE,
            bold=True,
            ha="center",
            bounds=(xa, base, xb, base + 15),
        )
        top = base + 15
    else:
        unit = (high - base) / max(values)
        change = g.get("change")
        for i, v in enumerate(values):
            color = (
                (EMERALD if change[i] >= 0 else RUST)
                if change
                else (TEAL if f.trained else MUTED)
            )
            c.ax.add_patch(
                Rectangle(
                    (xa + i * step + 0.12 * step, base),
                    0.76 * step,
                    v * unit,
                    facecolor=color,
                    edgecolor="none",
                    zorder=3,
                )
            )
        c.line(xa, base, xb, base, NAVY, lw=0.7)
        top = high
    chain = g["chain"]
    x_o = f.x1 - 5
    xs = (
        np.linspace(f.x0 + 14, x_o - 26, len(chain))
        if len(chain) > 1
        else [f.px + f.pw / 2 - 6]
    )
    y = 150.0
    for i in range(7):
        c.line(
            xa + (i + 0.5) * (xb - xa) / 7,
            top + 1,
            xs[0],
            y - 8,
            f.link,
            lw=0.6,
            alpha=0.7,
        )
    for i, (x, name) in enumerate(zip(xs, chain)):
        f.box(
            x,
            y,
            19,
            15,
            name,
            PALE_TEAL if f.trained else PALE_BLUE,
            TEAL if f.trained else BLUE,
            size=5.8,
        )
        c.arrow(
            x + 9.5,
            y,
            (xs[i + 1] - 9.5) if i + 1 < len(chain) else x_o - 6,
            y,
            color=NAVY,
            lw=1.0,
            ms=5,
        )
    c.node(x_o, y, r=5.4, fc=TEAL)
    c.txt(
        x_o,
        y,
        g["out"],
        size=5.2,
        color=WHITE,
        bold=True,
        ha="center",
        bounds=(x_o - 6, y - 5, x_o + 6, y + 5),
    )
    f.label(xa + 10, g["ends"][0], half=14, y=81.5, size=5.3)
    f.label(xb - 10, g["ends"][1], half=14, y=81.5, size=5.3)
    f.label(
        f.px + f.pw / 2, "past days", half=30, y=81.5, size=5.3, color=GREY, bold=False
    )


def draw_branches(f: Frame, g: dict[str, Any]) -> None:
    c, y = f.c, 124.5
    x_a, x_b, x_c, x_o = f.x0 + 10, f.px + 66, f.px + 108, f.x1 - 4
    share = float(g["gate"])
    f.box(x_a, y, 24, 20, "126\ndays", size=5.6)
    for yb, name, w, fc, ec in (
        (148, "fast branch\n1, 2, 4 days", share, PALE_TEAL, TEAL),
        (101, "slow branch\n8, 16, 32 days", 1 - share, PALE_PURPLE, PURPLE),
    ):
        c.arrow(x_a + 12, y, x_b - 27, yb, color=BLUE, lw=0.9, ms=5)
        f.box(x_b, yb, 54, 21, name, fc, ec, size=6.6)
        c.line(x_b + 27, yb, x_c - 9, y, ec, lw=0.4 + 4 * w, alpha=0.85)
        c.txt(
            x_b + 39,
            yb + (7 if yb > y else -7),
            f"{w:.2f}",
            size=6.6,
            color=ec,
            bold=True,
            ha="center",
            bounds=(x_b + 26, yb - 14, x_b + 55, yb + 14),
        )
    f.box(x_c, y, 19, 18, "gate", "#FFF3EB", RUST, RUST, size=5.5)
    c.arrow(x_c + 9.5, y, x_o - 6, y, color=TEAL, lw=1.1, ms=5.5)
    c.node(x_o - 1, y, r=5.2, fc=TEAL)
    c.txt(
        x_o - 1,
        y,
        "24",
        size=5.2,
        color=WHITE,
        bold=True,
        ha="center",
        bounds=(x_o - 7, y - 5, x_o + 5, y + 5),
    )
    f.label(f.px + f.pw / 2, "32 channels per branch", half=60)


def draw_decoder(f: Frame, g: dict[str, Any]) -> None:
    c, y = f.c, 128.0
    f.box(f.x0 + 10, y, 25, 24, "126\ndays", size=5.6)
    xs, last = (f.px + 53, f.px + 80, f.px + 107), f.x0 + 22.5
    color = RUST if f.trained else TEAL
    for x, name in zip(xs, ("days\n1–7", "days\n8–14", "days\n15–30")):
        c.arrow(last, y, x - 10.5, y, color=NAVY, lw=1.0, ms=5)
        f.box(
            x, y, 21, 22, name, PALE_RUST if f.trained else PALE_TEAL, color, size=5.2
        )
        last = x + 10.5
    c.arrow(last, y, f.x1 - 9, y, color=color, lw=1.0, ms=5)
    c.node(f.x1 - 4, y, r=5.2, fc=color)
    c.txt(
        f.x1 - 4,
        y,
        "24",
        size=5.2,
        color=WHITE,
        bold=True,
        ha="center",
        bounds=(f.x1 - 10, y - 5, f.x1 + 2, y + 5),
    )
    f.box(
        f.px + 66,
        97,
        108,
        13,
        "range of the past as anchor",
        WHITE,
        MUTED,
        GREY,
        size=6.6,
        ls="--",
    )
    for x in xs:
        c.line(x, 103, x, y - 11, MUTED, lw=0.8, ls=":")
    f.label(f.px + f.pw / 2, "32 units per step", half=60)


def draw_attention(f: Frame, g: dict[str, Any]) -> None:
    c = f.c
    n = 12
    xs = np.linspace(f.x0 + 2, f.x1 - 22, n)
    y1, y2, y3, x_o = 92.0, 121.0, 146.0, f.x1 - 4
    for ya, yb in ((y1 + 3, y2 - 3), (y2 + 3, y3 - 3)):
        for a in xs:
            for b in xs:
                c.line(a, ya, b, yb, f.link, lw=0.28, alpha=0.45)
    for x in xs:
        c.rbox(x - 2.8, y1 - 4.5, 5.6, 9, PALE_BLUE, BLUE, lw=0.6, r=1.2, zorder=3)
        c.node(x, y2, r=2.6, fc=NAVY)
        c.node(x, y3, r=2.6, fc=NAVY)
    zero = bool(g.get("zero_head"))
    c.arrow(
        xs[-1] + 4,
        y3,
        x_o - 4,
        124,
        color=RUST if zero else TEAL,
        lw=1.1,
        ls=":" if zero else "-",
        ms=5.5,
    )
    c.node(x_o, 121, r=3.4, fc=TEAL)
    f.label(f.px + 58, "patches (12 of 240 drawn)", half=52)
    f.label(x_o - 1, "out", half=9, color=TEAL)
    f.label(
        f.px + 66,
        "every patch attends to all others",
        half=66,
        y=159,
        size=6.6,
        color=GREY,
        bold=False,
    )


def draw_image(f: Frame, g: dict[str, Any]) -> None:
    c, y = f.c, 124.5
    gx, gy, gw, gh = f.x0, 98, 34, 53
    c.rbox(gx, gy, gw, gh, PALE_BLUE, BLUE, lw=0.8, r=1.5)
    for k in range(1, 10):
        c.line(gx, gy + k * gh / 10, gx + gw, gy + k * gh / 10, BORDER_BLUE, lw=0.5)
        c.line(gx + k * gw / 10, gy, gx + k * gw / 10, gy + gh, BORDER_BLUE, lw=0.4)
    c.rbox(gx + 10, gy + 21, 10, 14, "#FFD9C7", RUST, lw=1.0, r=0.8, zorder=3)
    last = gx + gw
    for x, h, n in ((f.px + 57, 42, 4), (f.px + 80, 31, 8), (f.px + 105, 21, 16)):
        c.arrow(last + 1, y, x - 7, y, color=NAVY, lw=0.9, ms=5)
        for k in range(min(4, n)):
            c.rbox(
                x - 6 + 1.5 * k,
                y - h / 2 - 1.5 * k,
                9,
                h,
                PALE_TEAL if f.trained else "#E4EEF7",
                TEAL if f.trained else BLUE,
                lw=0.6,
                r=1.0,
                zorder=3,
            )
        f.label(x + 1, f"{n}", half=9)
        last = x + 8
    x_o = f.x1 - 3
    zero = bool(g.get("zero_head"))
    c.arrow(
        last + 1,
        y,
        x_o - 4,
        y,
        color=RUST if zero else TEAL,
        lw=1.1,
        ls=":" if zero else "-",
        ms=5.5,
    )
    c.node(x_o, y, r=3.2, fc=TEAL)
    f.label(gx + gw / 2, "30 × 144", half=20)
    f.label(x_o - 1, "out", half=8, color=TEAL)
    f.label(f.px + 88, "feature maps", half=30, y=157, size=5.4, color=GREY, bold=False)


def draw_ensemble(f: Frame, g: dict[str, Any]) -> None:
    c, y = f.c, 124.5
    x_in, x_m, x_o = f.x0 + 3, f.px + f.pw / 2, f.x1 - 4
    color = RUST if f.trained else BLUE
    names = (
        "GRU",
        "transformer",
        "HAR conv",
        "residual net",
        "price image",
        "level track",
    )
    for name, ym in zip(names, _ys(6, Y1 - 4, Y0 + 4)):
        c.line(x_in, y, x_m - 31, ym, BLUE, lw=0.9, alpha=0.7)
        c.line(x_m + 31, ym, x_o, y, color, lw=1.1, alpha=0.8)
        f.box(
            x_m,
            ym,
            62,
            10.2,
            name,
            PALE_RUST if f.trained else PALE_BLUE,
            color,
            size=6.6,
        )
    c.node(x_in, y, r=3.2, fc=BLUE)
    c.node(x_o, y, r=3.6, fc=TEAL)
    f.label(x_in + 3, "prices", half=14)
    f.label(x_m, "6 families, equal vote", half=44)
    f.label(x_o - 4, "mean", half=14, color=TEAL)


def draw_industries(f: Frame, g: dict[str, Any]) -> None:
    """Illustrative schematic ring of 50 nodes with 8 seeded neighbors each (not archived)."""
    c, cx, cy, x_o = f.c, f.px + 60, 124.5, f.x1 - 5
    pts = [
        (cx + 45 * math.cos(a), cy + 38 * math.sin(a))
        for a in np.linspace(0, 2 * math.pi, 51)[:-1]
    ]
    rng = np.random.default_rng(50)
    for i, (x, y) in enumerate(pts):
        for j in rng.choice([k for k in range(50) if k != i], 8, replace=False):
            c.line(x, y, *pts[int(j)], f.link, lw=0.25, alpha=0.5)
    for x, y in pts:
        c.node(x, y, r=2.0, fc=TEAL if f.trained else BLUE, lw=0.4)
    c.arrow(cx + 48, cy, x_o - 5, cy, color=TEAL, lw=1.1, ms=6)
    for y in _ys(5, 110, 139):
        c.node(x_o, y, r=2.2, fc=TEAL)
    f.label(cx, "50 nodes, 400 schematic links", half=56)
    f.label(x_o - 3, "50", half=11, color=TEAL)


SHARE_MAP = LinearSegmentedColormap.from_list(
    "share", ["#F4F1EA", "#7FB3C8", "#142F48"]
)


def draw_policy(f: Frame, g: dict[str, Any]) -> None:
    """Small network at the left; at the right its real decision map."""
    c, maps = f.c, g["maps"]
    xs = np.linspace(f.x0 + 2, f.px + 70, len(g["layers"]))
    f.layers(xs, g["layers"], g["labels"], half=12)
    x_o, two = xs[-1], len(maps) == 2
    side = 32.0 if two else 45.0
    mx = f.px + f.pw - 8 - side
    for k, (name, grid) in enumerate(maps):
        my = (Y1 - side - 1 if k == 0 else Y0 - 3.5) if two else 103.0
        c.arrow(x_o + 4, 124.5, mx - 2.5, my + side / 2, color=TEAL, lw=0.9, ms=5)
        if grid is None:
            c.rbox(mx, my, side, side, WHITE, MUTED, lw=0.7, ls="--", r=1)
            c.txt(
                mx + side / 2,
                my + side / 2,
                name,
                size=6.6,
                color=GREY,
                bold=True,
                ha="center",
                bounds=(mx, my, mx + side, my + side),
            )
        else:
            edges_x, edges_y = (
                np.linspace(mx, mx + side, 22),
                np.linspace(my, my + side, 22),
            )
            c.ax.pcolormesh(
                edges_x,
                edges_y,
                np.asarray(grid),
                cmap=SHARE_MAP,
                vmin=0,
                vmax=1,
                shading="flat",
                linewidth=0.05,
                edgecolors="face",
                zorder=3,
                rasterized=False,
            )
            c.ax.add_patch(
                Rectangle(
                    (mx, my),
                    side,
                    side,
                    facecolor="none",
                    edgecolor=NAVY,
                    linewidth=0.7,
                    zorder=4,
                )
            )
        if two:
            c.txt(
                mx + side / 2,
                my + side + 4.0,
                name,
                size=6.6,
                color=GREY,
                bold=True,
                ha="center",
                bounds=(mx - 8, my + side, mx + side + 8, my + side + 9),
            )
        else:
            c.txt(
                mx - 2.5,
                my + side + 4.5,
                "trend ↑",
                size=6.6,
                color=GREY,
                bounds=(mx - 6, my + side, mx + side + 4, my + side + 10),
            )
            c.txt(
                mx + side,
                my - 4.8,
                "stress →",
                size=6.6,
                color=GREY,
                ha="right",
                bounds=(mx - 4, my - 10, mx + side + 4, my),
            )
    f.label(
        mx + side / 2 - (7 if two else 2),
        g.get("map_note", "↑trend, →stress")
        if two or "map_note" in g
        else "dark: Bitcoin",
        half=36,
        size=6.6,
        color=GREY,
        bold=False,
    )


def draw_holdgate(f: Frame, g: dict[str, Any]) -> None:
    c = f.c
    x_a, x_b, x_c, x_o, y = f.x0 + 13, f.px + 57, f.px + 99, f.x1 - 5, 128.0
    f.box(x_a, 146, 32, 20, g["market"], size=6.6)
    f.box(x_a, 110, 32, 20, g["state"], PALE_PURPLE, PURPLE, PURPLE, size=6.6)
    f.box(x_b, y, 22, 36, g["trunk"], "#E6EEF6", NAVY, size=6.6)
    c.arrow(x_a + 16, 146, x_b - 11, 136, color=BLUE, lw=1.0, ms=5)
    c.arrow(x_a + 16, 110, x_b - 11, 120, color=PURPLE, lw=1.0, ms=5)
    f.box(x_c, 146, 34, 20, "new\nposition", PALE_TEAL, TEAL, TEAL, size=6.6)
    f.box(
        x_c, 110, 34, 20, f"keep:\n{g['gate']}", PALE_PURPLE, PURPLE, PURPLE, size=6.6
    )
    c.arrow(x_b + 11, 136, x_c - 17, 146, color=TEAL, lw=1.0, ms=5)
    c.arrow(x_b + 11, 120, x_c - 17, 110, color=PURPLE, lw=1.0, ms=5)
    c.arrow(x_c + 17, 146, x_o - 3, y + 3, color=TEAL, lw=1.1, ms=5)
    c.arrow(x_c + 17, 110, x_o - 3, y - 3, color=PURPLE, lw=1.1, ms=5)
    c.node(x_o, y, r=3.8, fc=TEAL)
    c.ax.plot(
        [x_o, x_o, x_a, x_a],
        [y - 4, 89, 89, 99],
        color=PURPLE,
        lw=0.9,
        ls="--",
        zorder=2,
    )
    c.arrow(x_a, 95, x_a, 100.3, color=PURPLE, lw=0.9, ms=5)
    f.label(f.px + f.pw / 2, "yesterday's position comes back", half=64, color=PURPLE)


def draw_lattice(f: Frame, g: dict[str, Any]) -> None:
    c, rng = f.c, np.random.default_rng(19)
    x_in, x_o = f.x0 + 3, f.x1 - 4
    xs, ys = np.linspace(f.px + 42, f.px + 108, 6), np.linspace(Y0 + 3, Y1 - 3, 6)
    pts = np.array([[(x, y) for x in xs] for y in ys])
    if not f.trained:  # random days: the links of the lattice cross each other
        pts = pts.reshape(-1, 2)[rng.permutation(36)].reshape(6, 6, 2)
    for r in range(6):
        for k in range(6):
            if r < 5:
                c.line(
                    *pts[r, k],
                    *pts[r + 1, k],
                    TEAL if f.trained else MUTED,
                    lw=0.9 if f.trained else 0.5,
                    alpha=0.8,
                )
            if k < 5:
                c.line(
                    *pts[r, k],
                    *pts[r, k + 1],
                    TEAL if f.trained else MUTED,
                    lw=0.9 if f.trained else 0.5,
                    alpha=0.8,
                )
    for r in range(6):
        for k in range(6):
            c.node(*pts[r, k], r=2.9, fc=EMERALD if f.trained else NAVY)
    for y in _ys(6, 102, 147):
        c.node(x_in, y, r=2.3, fc=BLUE)
        c.line(x_in, y, f.px + 32, 124.5, BLUE, lw=0.6, alpha=0.6)
    c.arrow(f.px + 32, 124.5, f.px + 38, 124.5, color=BLUE, lw=0.9, ms=5)
    for y in _ys(3, 108, 141):
        c.line(f.px + 113, 124.5, x_o, y, TEAL, lw=0.9)
        c.node(x_o, y, r=2.8, fc=TEAL)
    f.label(x_in + 3, "28", half=10)
    f.label(f.px + 75, "36 units, 60 links", half=40)
    f.label(x_o - 1, "3", half=8, color=TEAL)


def draw_gas(f: Frame, g: dict[str, Any]) -> None:
    c, rng = f.c, np.random.default_rng(24)
    x_in, x_o, cx, cy = f.x0 + 3, f.x1 - 4, f.px + 75, 124.5
    if g["nodes"] == 4:
        pts = [
            (cx - 13, cy - 13),
            (cx + 13, cy - 13),
            (cx + 13, cy + 13),
            (cx - 13, cy + 13),
        ]
        links = [(0, 1), (1, 2), (2, 3), (3, 0)]
    else:
        pts = []
        while len(pts) < g["nodes"]:
            x, y = rng.uniform(-36, 36), rng.uniform(-37, 37)
            if (x / 36) ** 2 + (y / 37) ** 2 < 1 and all(
                math.hypot(x - a, y - b) > 9.5 for a, b in pts
            ):
                pts.append((x, y))
        pts = [(cx + a, cy + b) for a, b in pts]
        pairs = sorted(
            (math.dist(pts[i], pts[j]), i, j) for i in range(len(pts)) for j in range(i)
        )
        links = [(i, j) for _, i, j in pairs[: g["links"]]]
    assert len(links) == g["links"] and len(pts) == g["nodes"]
    for i, j in links:
        c.line(
            *pts[i],
            *pts[j],
            EMERALD if f.trained else BLUE,
            lw=0.7 if f.trained else 1.1,
            alpha=0.7,
        )
    for k, p in enumerate(pts):
        c.node(*p, r=3.0, fc=NAVY if k < 4 else EMERALD)
    for y in _ys(6, 102, 147):
        c.node(x_in, y, r=2.3, fc=BLUE)
        c.line(x_in, y, f.px + 30, 124.5, BLUE, lw=0.6, alpha=0.6)
    c.arrow(f.px + 30, 124.5, f.px + 36, 124.5, color=BLUE, lw=0.9, ms=5)
    for y in _ys(3, 108, 141):
        c.line(f.px + 115, 124.5, x_o, y, TEAL, lw=0.9)
        c.node(x_o, y, r=2.8, fc=TEAL)
    f.label(x_in + 3, "28", half=10)
    f.label(
        cx,
        f"{g['nodes']} units, {g['links']} links",
        half=40,
        color=EMERALD if f.trained else NAVY,
    )
    f.label(x_o - 1, "3", half=8, color=TEAL)


def draw_fast(f: Frame, g: dict[str, Any]) -> None:
    c = f.c
    x_in, x_h, x_o = f.x0 + 4, f.px + 101, f.x1 - 5
    hid, outs = _ys(16, Y1 - 1, Y0 + 1), _ys(3, 142, 107)
    for y in _ys(8, 92, 157):
        c.line(x_in, y, f.px + 35, 146, BLUE, lw=0.6, alpha=0.7)
        c.line(
            x_in,
            y,
            f.px + 35,
            103,
            PURPLE if f.trained else MUTED,
            lw=0.6,
            alpha=0.7,
            ls="-" if f.trained else ":",
        )
        c.node(x_in, y, r=2.4, fc=BLUE)
    for y in hid:
        c.line(f.px + 79, 146, x_h, y, BLUE if f.trained else MUTED, lw=0.45, alpha=0.6)
        c.line(
            f.px + 79,
            103,
            x_h,
            y,
            PURPLE if f.trained else MUTED,
            lw=0.45,
            alpha=0.6,
            ls="-" if f.trained else ":",
        )
        for yo in outs:
            c.line(x_h, y, x_o, yo, TEAL if f.trained else MUTED, lw=0.35, alpha=0.55)
        c.node(x_h, y, r=1.9, fc=NAVY, lw=0.4)
    f.box(f.px + 57, 146, 51, 22, "slow weights\nonce a year", size=6.6)
    f.box(
        f.px + 57,
        103,
        51,
        26,
        f"fast matrix\nsize {g['trace']}",
        PALE_PURPLE if f.trained else WHITE,
        PURPLE if f.trained else MUTED,
        PURPLE if f.trained else GREY,
        size=6.6,
        ls="-" if f.trained else "--",
    )
    for y in outs:
        c.node(x_o, y, r=2.8, fc=TEAL)
    f.label(x_in + 3, str(g["n_in"]), half=10)
    f.label(f.px + 57, "16 × 28 each", half=26)
    f.label(x_h, "16", half=10)
    f.label(x_o - 1, "3", half=8, color=TEAL)


def draw_shapes(f: Frame, g: dict[str, Any]) -> None:
    """The five activation shapes and their mean share."""
    c = f.c
    t = np.linspace(-2.4, 2.4, 41)
    curve = {
        "linear": t / (1 + np.exp(-t)),
        "tanh": np.tanh(t),
        "ReLU": np.maximum(0, t),
        "sine": np.sin(t) * np.exp(-0.25 * t * t),
        "softsign": t / (1 + np.abs(t)),
    }
    colors = (BLUE, TEAL, RUST, PURPLE, AMBER)
    x_a, x_b = f.x0 + 48, f.x0 + 74
    for name, color, share, y in zip(
        g["names"], colors, g["shares"], _ys(5, Y1 - 7, Y0 + 5)
    ):
        z = curve[name]
        c.rbox(
            x_a - 12,
            y - 6.8,
            24,
            13.6,
            WHITE,
            BORDER_PURPLE if f.trained else BORDER_BLUE,
            lw=0.6,
            r=1.5,
        )
        c.ax.plot(
            x_a + t * 4.4,
            y - 4.6 + 9.2 * (z - z.min()) / (z.max() - z.min()),
            color=color,
            lw=1.2,
            zorder=5,
        )
        c.txt(
            f.x0 + 33,
            y,
            "gated line" if name == "linear" else name,
            size=6.6,
            color=color,
            bold=True,
            ha="right",
            bounds=(f.px + 1, y - 6, f.x0 + 35, y + 6),
        )
        c.line(x_b - 8, y, x_b - 8 + 135 * share, y, color, lw=6.5)
        c.txt(
            x_b + 135 * share - 3,
            y,
            f"{100 * share:.0f}%",
            size=6.6,
            color=NAVY,
            bold=True,
            bounds=(x_b - 2, y - 6, f.px + f.pw - 1, y + 6),
        )
    f.label(f.px + f.pw / 2, "share of each shape in the 20 units", half=68)


def draw_modules(f: Frame, g: dict[str, Any]) -> None:
    c, y = f.c, 124.5
    x_in, x_r, x_m, x_o = f.x0 + 3, f.px + 37, f.px + 86, f.x1 - 5
    half_width = 16
    for ya in _ys(6, 104, 145):
        c.line(x_in, ya, x_r - half_width, y, f.link, lw=0.7, alpha=0.7)
        c.node(x_in, ya, r=2.4, fc=BLUE)
    for k, (state, ym) in enumerate(zip(g["states"], _ys(6, Y1 - 5, Y0 + 5))):
        on = state != "idle"
        ec = {"live": BLUE, "new": EMERALD, "some": EMERALD, "idle": MUTED}[state]
        if on:
            c.line(
                x_r + half_width,
                y,
                x_m - 24,
                ym,
                PURPLE,
                lw=1.0,
                ls="--" if state == "some" else "-",
            )
            for yo in (y + 14, y, y - 14):
                c.line(
                    x_m + 24,
                    ym,
                    x_o,
                    yo,
                    TEAL,
                    lw=0.6,
                    alpha=0.7,
                    ls="--" if state == "some" else "-",
                )
        c.rbox(
            x_m - 24,
            ym - 5.4,
            48,
            10.8,
            WHITE
            if state in ("idle", "some")
            else (PALE_TEAL if state == "new" else PALE_BLUE),
            ec,
            lw=0.8,
            ls="-" if state in ("live", "new") else "--",
            r=2.2,
        )
        for u in range(8):
            c.node(
                x_m - 18.5 + 5.3 * u,
                ym,
                r=1.9,
                fc=ec if on else WHITE,
                ec=WHITE if on else MUTED,
                lw=0.4,
            )
    f.box(
        x_r,
        y,
        2 * half_width,
        25,
        "router\n2 of 6",
        PALE_PURPLE,
        PURPLE,
        PURPLE,
        size=6.6,
    )
    for yo in (y + 14, y, y - 14):
        c.node(x_o, yo, r=2.8, fc=TEAL)
    f.label(x_in + 3, "28", half=10)
    f.label(x_m, "modules of 8 units", half=36, color=EMERALD if f.trained else NAVY)
    f.label(x_o - 1, "3", half=8, color=TEAL)


def draw_sparse(f: Frame, g: dict[str, Any]) -> None:
    """Three sparse layers; the shares of open and regrown links match the counts."""
    c, rng = f.c, np.random.default_rng(22)
    xs = np.linspace(f.x0 + 5, f.x1 - 5, 5)
    cols = [_ys(n, Y1, Y0) for n in (8, 16, 16, 16)] + [_ys(3, 141, 108)]
    for li in range(3):
        for ya in cols[li]:
            for yb in cols[li + 1]:
                if rng.random() < g["share"]:
                    fresh = f.trained and rng.random() < g["moved"] / g["share"]
                    c.line(
                        xs[li],
                        ya,
                        xs[li + 1],
                        yb,
                        EMERALD if fresh else BLUE,
                        lw=0.5 if fresh else 0.3,
                        alpha=0.8 if fresh else 0.5,
                    )
    for ya in cols[3]:
        for yb in cols[4]:
            c.line(
                xs[3], ya, xs[4], yb, TEAL if f.trained else MUTED, lw=0.4, alpha=0.6
            )
    for li, (x, ys, name) in enumerate(zip(xs, cols, ("8", "16", "16", "16", "3"))):
        for y in ys:
            c.node(
                x,
                y,
                r=2.6 if li in (0, 4) else 1.7,
                fc=BLUE if li == 0 else (TEAL if li == 4 else NAVY),
                lw=0.4,
            )
        f.label(x, name, half=10)


def draw_risk(f: Frame, g: dict[str, Any]) -> None:
    c = f.c
    x_a, x_b, x_o = f.x0 + 34, f.px + 109, f.x1 - 4
    rows = (
        (156, "N1: 12 → 16 → 16"),
        (137, "N2: 64 days, 5 conv."),
        (118, "N3: N2 on six coins"),
    )
    for y, name in rows:
        c.line(
            x_a + 38,
            y,
            x_b - 13,
            137,
            BLUE if f.trained else RUST,
            lw=1.0,
            ls="-" if f.trained else ":",
        )
        f.box(x_a, y, 76, 13, name, size=6.6)
    f.box(
        x_b,
        137,
        27,
        20,
        "small\nchange" if f.trained else "change\n= 0",
        "#FFF3EB",
        RUST,
        RUST,
        size=6.6,
    )
    f.box(x_a, 94, 76, 13, "published formula", PALE_TEAL, TEAL, TEAL, size=6.6)
    c.arrow(
        x_b + 13.5,
        135,
        x_o - 2,
        124,
        color=RUST,
        lw=1.0,
        ls="-" if f.trained else ":",
        ms=5,
    )
    c.arrow(x_a + 38, 94, x_o - 4, 118, color=TEAL, lw=1.3, ms=6)
    c.node(x_o, 120, r=3.6, fc=TEAL)
    f.label(f.px + 60, "N4: half of a chosen correction", half=57)
    f.label(x_o - 2, "7", half=8, color=TEAL)


DRAW = {
    "mlp": draw_mlp,
    "hybrid": draw_hybrid,
    "gate": draw_gate,
    "gru": draw_gru,
    "reservoir": draw_reservoir,
    "masks": draw_masks,
    "slots": draw_slots,
    "genome": draw_genome,
    "evolve": draw_evolve,
    "hubs": draw_hubs,
    "real": draw_real,
    "bars": draw_bars,
    "branches": draw_branches,
    "decoder": draw_decoder,
    "attention": draw_attention,
    "image": draw_image,
    "ensemble": draw_ensemble,
    "industries": draw_industries,
    "policy": draw_policy,
    "holdgate": draw_holdgate,
    "lattice": draw_lattice,
    "gas": draw_gas,
    "fast": draw_fast,
    "shapes": draw_shapes,
    "modules": draw_modules,
    "sparse": draw_sparse,
    "risk": draw_risk,
}


def draw_arch_diagram(
    c: PlateCanvas, px: float, pw: float, g: dict[str, Any], is_mod: bool
) -> None:
    """One network drawing with its headline, its note and the line that names its source."""
    mid = px + pw / 2
    c.txt(
        mid,
        177.5,
        g["top_note"],
        size=6.1,
        color=NAVY,
        bold=True,
        ha="center",
        bounds=(px + 2, 170.5, px + pw - 2, 184.5),
    )
    DRAW[g["kind"]](Frame(c, px, pw, bool(g.get("trained"))), g)
    c.line(px + 3, 66, px + pw - 3, 66, BORDER_BLUE, lw=0.6)
    c.txt(
        mid,
        59.5,
        g["bottom_note"],
        size=5.9,
        color=GREY,
        ha="center",
        bounds=(px + 2, 53, px + pw - 2, 66),
    )
    real = g["evidence"].startswith(("Real", "Measured"))
    c.txt(
        mid,
        50,
        g["evidence"],
        size=5.2,
        color=EMERALD if real else GREY,
        bold=real,
        ha="center",
        bounds=(px + 2, 45, px + pw - 2, 54.5),
    )


def draw_test_panel(c: PlateCanvas, px: float, pw: float, m: dict[str, Any]) -> None:
    """Draw the historical holdout chart and headline KPIs in panel (c)."""
    c.txt(
        px + pw / 2,
        177.5,
        m["axis_note"],
        size=6.1,
        color=NAVY,
        bold=True,
        ha="center",
        bounds=(px + 3, 170.5, px + pw - 3, 184.5),
    )

    chart = m["chart"]
    cx0, cx1 = px + 10.0, px + pw - 10.0
    cy0, cy1 = 117.0, 168.0

    if chart == "bars_zero":
        bars = m["bars"]
        x_zero = 0.5 * (cx0 + 27 + cx1)
        c.line(x_zero, cy0 + 2, x_zero, cy1 - 2, NAVY, lw=0.9, ls="--")
        ys_b = _ys(len(bars), cy0 + 10, cy1 - 10)[::-1]
        for yb, b in zip(ys_b, bars):
            c.txt(
                cx0 - 2,
                yb,
                b["label"],
                size=6.6,
                color=GREY,
                bold=True,
                bounds=(px + 2, yb - 6, cx0 + 26, yb + 6),
            )
            half_w = 0.5 * (cx1 - (cx0 + 27)) - 4
            dx = max(-1.0, min(1.0, b["val"] / b["max_abs"])) * half_w
            col = EMERALD if b["val"] > 0 else RUST
            c.line(x_zero, yb, x_zero + dx, yb, col, lw=6.0)

    elif chart == "bars_dual_scale":
        bars = m["bars"]
        x_zero = 0.5 * (cx0 + 32 + cx1)
        c.line(x_zero, cy0 + 2, x_zero, cy1 - 2, NAVY, lw=0.9, ls="--")
        ys_b = [153.0, 130.0]
        for yb, b in zip(ys_b, bars):
            c.txt(
                cx0 - 2,
                yb,
                b["label"],
                size=6.6,
                color=GREY,
                bold=True,
                bounds=(px + 2, yb - 6, cx0 + 31, yb + 6),
            )
            half_w = 0.5 * (cx1 - (cx0 + 32)) - 4
            dx = max(-1.0, min(1.0, b["val"] / b["scale"])) * half_w
            col = EMERALD if b["val"] > 0 else RUST
            c.line(x_zero, yb, x_zero + dx, yb, col, lw=6.0)

    elif chart == "dots_rhythm":
        runs = m["runs"]
        ref = m["ref"]
        lo, hi = min(*runs, ref) - 0.1, max(*runs, ref) + 0.1
        map_x = lambda v: cx0 + 4 + (v - lo) / max(0.2, hi - lo) * (cx1 - cx0 - 8)
        xr = map_x(ref)
        c.line(xr, cy0 + 4, xr, cy1 - 4, TEAL, lw=1.1, ls="--")
        c.line(cx0 + 4, 141, cx1 - 4, 141, BORDER_BLUE, lw=1.0)
        for ri, rv in enumerate(runs):
            yy = 141 + ((ri % 3) - 1) * 7.5
            c.node(map_x(rv), yy, r=3.0, fc=EMERALD if rv > ref else RUST)

    elif chart == "auc_compare":
        items = m["items"]
        ys_i = [155.0, 136.0]
        baseline = float(m.get("baseline", 0.50))
        lo, hi = 0.35, 0.75
        plot_x0 = cx0 + 36
        plot_x1 = cx1 - 2
        map_x = lambda v: (
            plot_x0 + max(0.0, min(1.0, (v - lo) / (hi - lo))) * (plot_x1 - plot_x0)
        )
        x_base = map_x(baseline)
        c.line(x_base, cy0 + 10, x_base, cy1 - 2, NAVY, lw=0.9, ls="--")
        for yi, it in zip(ys_i, items):
            c.txt(
                cx0 - 3,
                yi,
                it["label"],
                size=6.6,
                color=GREY,
                bold=True,
                bounds=(px + 2, yi - 6.5, plot_x0 - 1, yi + 6.5),
            )
            xv = map_x(it["val"])
            xr = map_x(it["ref"])
            col = (
                RUST
                if it["val"] < baseline
                else (EMERALD if it["val"] > it["ref"] else BLUE)
            )
            c.line(x_base, yi, xv, yi, col, lw=5.5)
            c.line(xr, yi - 6.0, xr, yi + 6.0, RUST, lw=1.5)
        for tv, tlbl in ((0.4, "0.4"), (0.5, "0.5"), (0.7, "0.7")):
            xt = map_x(tv)
            c.line(xt, cy0 + 9, xt, cy0 + 11.5, GREY, lw=0.6)
            c.txt(
                xt,
                cy0 + 3.5,
                tlbl,
                size=6.6,
                color=GREY,
                ha="center",
                bounds=(xt - 12, cy0 - 2, xt + 12, cy0 + 9.5),
            )

    elif chart == "horizon_lines":
        net_v = m["net"]
        lin_v = m["lin"]
        plot_x0 = cx0 + 20
        plot_x1 = cx1 - 4
        xs_h = [plot_x0 + 8, 0.5 * (plot_x0 + plot_x1), plot_x1 - 8]
        y_lo, y_hi = 0.44, 0.66
        map_y = lambda v: (
            cy0 + 13 + max(0.0, min(1.0, (v - y_lo) / (y_hi - y_lo))) * (cy1 - cy0 - 17)
        )
        for tv in (0.45, 0.55, 0.65):
            yt = map_y(tv)
            c.line(plot_x0, yt, plot_x1, yt, BORDER_BLUE, lw=0.45, ls="-", zorder=1)
            c.line(plot_x0 - 2.5, yt, plot_x0, yt, GREY, lw=0.6)
            c.txt(
                plot_x0 - 3.5,
                yt,
                f"{tv:.2f}",
                size=6.6,
                color=GREY,
                ha="right",
                bounds=(px + 2, yt - 5.5, plot_x0 - 1.5, yt + 5.5),
            )
        y50 = map_y(0.50)
        c.line(plot_x0, y50, plot_x1, y50, MUTED, lw=0.8, ls=":")
        c.ax.plot(
            xs_h,
            [map_y(v) for v in lin_v],
            "--o",
            color=RUST,
            lw=1.2,
            markersize=3.5,
            zorder=4,
        )
        c.ax.plot(
            xs_h,
            [map_y(v) for v in net_v],
            "-o",
            color=TEAL,
            lw=1.5,
            markersize=4.0,
            zorder=5,
        )
        for xh, hl in zip(xs_h, ("7d", "14d", "30d")):
            c.txt(
                xh,
                cy0 + 3.5,
                hl,
                size=6.6,
                color=GREY,
                ha="center",
                bounds=(xh - 13, cy0 - 2, xh + 13, cy0 + 10),
            )

    elif chart == "delay_curve":
        curve = m["curve"]
        ref = m["ref"]
        lo_raw = min(*curve, ref) * 0.85
        hi_raw = max(*curve, ref) * 1.12 + 0.05
        # Pick 3 clean vertical tick values spanning [lo_raw, hi_raw]
        span = max(0.2, hi_raw - lo_raw)
        step = 0.5 if span >= 0.85 else (0.25 if span >= 0.42 else 0.2)
        t_lo = math.floor(lo_raw / step) * step
        t_hi = math.ceil(hi_raw / step) * step
        t_mid = 0.5 * (t_lo + t_hi)
        plot_x0 = cx0 + 26
        plot_x1 = cx1 - 4
        xs_d = np.linspace(plot_x0 + 6, plot_x1 - 6, len(curve))
        map_y = lambda v: (
            cy0 + 13 + (v - t_lo) / max(0.05, t_hi - t_lo) * (cy1 - cy0 - 17)
        )
        for tv in (t_lo, t_mid, t_hi):
            yt = map_y(tv)
            c.line(plot_x0, yt, plot_x1, yt, BORDER_BLUE, lw=0.45, ls="-", zorder=1)
            c.line(plot_x0 - 2.5, yt, plot_x0, yt, GREY, lw=0.6)
            lbl = f"${tv:.2f}m"
            c.txt(
                plot_x0 - 3.5,
                yt,
                lbl,
                size=6.6,
                color=GREY,
                ha="right",
                bounds=(px + 1.5, yt - 5.5, plot_x0 - 1.5, yt + 5.5),
            )
        yr = map_y(ref)
        c.line(plot_x0, yr, plot_x1, yr, RUST, lw=1.0, ls="--")
        c.ax.plot(
            xs_d,
            [map_y(v) for v in curve],
            "-o",
            color=TEAL,
            lw=1.5,
            markersize=3.5,
            zorder=5,
        )
        c.txt(
            plot_x0 + 6,
            cy0 + 3.5,
            "0d",
            size=6.6,
            color=GREY,
            ha="center",
            bounds=(plot_x0 - 4, cy0 - 2, plot_x0 + 18, cy0 + 10),
        )
        c.txt(
            plot_x1 - 6,
            cy0 + 3.5,
            "5d",
            size=6.6,
            color=GREY,
            ha="center",
            bounds=(plot_x1 - 18, cy0 - 2, plot_x1 + 4, cy0 + 10),
        )

    elif chart == "named_bars":
        bars = m["bars"]
        ref = m["ref"]
        ys_b = _ys(len(bars), cy0 + 9, cy1 - 9)[::-1]
        max_v = bars[0]["max"]
        plot_x0 = cx0 + 38
        map_x = lambda v: plot_x0 + max(0.0, min(1.0, v / max_v)) * (cx1 - plot_x0 - 2)
        xr = map_x(ref)
        c.line(xr, cy0 + 3, xr, cy1 - 3, RUST, lw=1.0, ls="--")
        for idx_b, (yb, b) in enumerate(zip(ys_b, bars)):
            c.txt(
                cx0 - 3,
                yb,
                b["label"],
                size=6.6,
                color=GREY,
                bold=(idx_b == 0),
                bounds=(px + 2, yb - 5.5, plot_x0 - 1, yb + 5.5),
            )
            col = (EMERALD if b["val"] >= ref else BLUE) if idx_b == 0 else MUTED
            c.line(
                plot_x0,
                yb,
                map_x(b["val"]),
                yb,
                col,
                lw=5.2,
                capstyle=m.get("capstyle", "round"),
            )

    # KPI callout strip inside Panel (c): y in [66, 113]
    c.line(px + 3, 113, px + pw - 3, 113, BORDER_BLUE, lw=0.6)
    half_pw = pw / 2.0
    c.line(px + half_pw, 68, px + half_pw, 110, BORDER_BLUE, lw=0.5)
    for ki, kpi in enumerate((m["kpi1"], m["kpi2"])):
        kx0 = px + 3 + ki * half_pw
        kx1 = px + (ki + 1) * half_pw - 3
        kxm = 0.5 * (kx0 + kx1)
        c.txt(
            kxm,
            105.5,
            kpi["label"],
            size=5.6,
            color=GREY,
            bold=True,
            ha="center",
            bounds=(kx0, 99.5, kx1, 111.5),
        )
        v_col = EMERALD if kpi["good"] else NAVY
        c.txt(
            kxm,
            90.5,
            kpi["val"],
            size=10.0,
            color=v_col,
            bold=True,
            ha="center",
            bounds=(kx0, 81.5, kx1, 99.0),
        )
        c.txt(
            kxm,
            73.5,
            kpi["sub"],
            size=5.6,
            color=GREY,
            ha="center",
            bounds=(kx0, 66.5, kx1, 80.5),
        )

    c.line(px + 3, 66, px + pw - 3, 66, BORDER_BLUE, lw=0.6)
    c.txt(
        px + pw / 2,
        55.5,
        m["foot"],
        size=5.7,
        color=GREY,
        ha="center",
        bounds=(px + 2, 46, px + pw - 2, 65),
    )


def draw_plate(ax: mpl.axes.Axes, spec: dict[str, Any]) -> PlateCanvas:
    """Draw one complete plate."""
    c = PlateCanvas(ax)
    is_mod = bool(spec["self_modifying"])
    accent = PURPLE if is_mod else TEAL

    # 1. Header Row (y in [245, 281])
    c.txt(
        6,
        273,
        f"FIELD GUIDE  /  NN-{spec['index']:02d}   •   ROUND {spec['round']}",
        size=7.4,
        color=TEAL,
        bold=True,
        bounds=(4, 265, 215, 281),
    )

    st_tag = spec["status_tag"]
    st_col = RUST if "FAIL" in st_tag else GREY
    c.txt(
        367,
        273,
        st_tag,
        size=6.6,
        color=st_col,
        bold=True,
        ha="right",
        bounds=(216, 265, 370, 281),
    )

    c.rbox(
        373,
        266.5,
        89,
        13,
        PALE_PURPLE if is_mod else "#E8F0F7",
        PURPLE if is_mod else BLUE,
        lw=0.85,
        r=3.5,
    )
    c.txt(
        417.5,
        273,
        spec["badge_label"],
        size=6.4,
        color=PURPLE if is_mod else BLUE,
        bold=True,
        ha="center",
        bounds=(373, 266, 462, 280),
    )

    title_str = spec["title"]
    t_size = 11.4 if len(title_str) > 52 else (12.1 if len(title_str) > 44 else 12.8)
    c.txt(
        6,
        255.5,
        title_str,
        size=t_size,
        color=NAVY,
        bold=True,
        bounds=(4, 246, 464, 265),
    )
    c.line(6, 245, 462, 245, accent, lw=0.95)

    # 2. At-a-Glance 5-Column Architecture Passport Strip (y in [205, 241])
    cols = [
        (6, 88, "INPUT", spec["input_spec"], PALE_BLUE, BORDER_BLUE, NAVY),
        (97, 86, "LAYERS", spec["layers_spec"], PALE_BLUE, BORDER_BLUE, NAVY),
        (
            186,
            95,
            "NEURONS (START→END)" if is_mod else "NEURONS",
            spec["neurons_spec"],
            PALE_PURPLE if is_mod else PALE_BLUE,
            BORDER_PURPLE if is_mod else BORDER_BLUE,
            PURPLE if is_mod else NAVY,
        ),
        (
            284,
            93,
            "LINKS (START→END)" if is_mod else "CONNECTIONS",
            spec["connections_spec"],
            PALE_PURPLE if is_mod else PALE_BLUE,
            BORDER_PURPLE if is_mod else BORDER_BLUE,
            PURPLE if is_mod else NAVY,
        ),
        (380, 82, "OUTPUT", spec["output_spec"], PALE_TEAL, BORDER_TEAL, TEAL),
    ]
    for cx, cw, head_lbl, sp, fc, ec, val_col in cols:
        c.rbox(cx, 205, cw, 36, fc, ec, lw=0.75, r=3.2)
        c.txt(
            cx + 4,
            234.5,
            head_lbl,
            size=5.6,
            color=PURPLE
            if (is_mod and head_lbl.startswith(("NEURONS", "LINKS")))
            else GREY,
            bold=True,
            bounds=(cx + 2, 229, cx + cw - 1, 240.5),
        )
        c.txt(
            cx + 4,
            222.5,
            sp["short"],
            size=7.2,
            color=val_col,
            bold=True,
            bounds=(cx + 2, 216, cx + cw - 1, 228.5),
        )
        c.txt(
            cx + 4,
            211.0,
            sp["detail"],
            size=5.8,
            color=GREY,
            bounds=(cx + 2, 205.2, cx + cw - 1, 215.8),
        )

    # 3. Three Concrete Side-by-Side Subfigures (y in [50, 200])
    # Panel (a)
    c.rbox(6, 44.5, 149, 155.5, PANEL_BG, BORDER_BLUE, lw=0.8, r=4)
    c.rbox(6, 185, 149, 15, "#E8EFF6", BORDER_BLUE, lw=0.7, r=3)
    c.txt(
        11,
        192.5,
        "(a) Start of learning",
        size=6.6,
        color=NAVY,
        bold=True,
        bounds=(7, 185.5, 153, 199.5),
    )
    draw_arch_diagram(c, 6, 149, spec["init_graph"], is_mod=False)

    # Transition chevron (a) -> (b)
    c.arrow(155.3, 125, 160.7, 125, color=accent, lw=1.1, ms=5.5)

    # Panel (b)
    c.rbox(
        161,
        44.5,
        151,
        155.5,
        PANEL_BG_MOD if is_mod else PANEL_BG,
        BORDER_PURPLE if is_mod else BORDER_BLUE,
        lw=0.85,
        r=4,
    )
    c.rbox(
        161,
        185,
        151,
        15,
        "#EFE6F8" if is_mod else "#E3F2EE",
        BORDER_PURPLE if is_mod else BORDER_TEAL,
        lw=0.7,
        r=3,
    )
    c.txt(
        166,
        192.5,
        "(b) Trained network",
        size=6.6,
        color=PURPLE if is_mod else TEAL,
        bold=True,
        bounds=(162, 185.5, 246, 199.5),
    )
    if spec["trained_graph"].get("tag"):
        c.txt(
            308,
            192.5,
            spec["trained_graph"]["tag"],
            size=6.6,
            color=PURPLE if is_mod else TEAL,
            bold=True,
            ha="right",
            bounds=(247, 185.5, 311, 199.5),
        )
    draw_arch_diagram(c, 161, 151, spec["trained_graph"], is_mod=is_mod)

    # Transition chevron (b) -> (c)
    c.arrow(312.3, 125, 317.7, 125, color=GREY, lw=1.0, ms=5.5)

    # Panel (c)
    c.rbox(318, 44.5, 144, 155.5, PANEL_BG, BORDER_BLUE, lw=0.8, r=4)
    c.rbox(318, 185, 144, 15, "#E8EFF6", BORDER_BLUE, lw=0.7, r=3)
    period = TEST_PERIODS[spec["round"]]
    c.txt(
        323,
        192.5,
        f"(c) Test on the known years {period}",
        size=6.6,
        color=NAVY,
        bounds=(319, 185.5, 461, 199.5),
    )
    draw_test_panel(c, 318, 144, spec["metrics"])

    # 4. Concise Mechanism & Verdict Footer (y in [0, 40])
    c.rbox(6, 0, 456, 40, "#F1F5F8", "#D4DFE8", lw=0.75, r=3.5)
    c.ax.add_patch(
        Rectangle((6, 1.5), 3.0, 37.0, facecolor=accent, edgecolor="none", zorder=3)
    )

    mech_wrapped = textwrap.fill(spec["mechanism_note"], width=118)
    assert mech_wrapped.count("\n") <= 1, (
        f"Card {spec['index']} mechanism wrapped >2 lines:\n{mech_wrapped}"
    )
    c.txt(
        14,
        27.0,
        mech_wrapped,
        size=6.5,
        color=NAVY,
        bounds=(12, 14.5, 460, 39.5),
        linespacing=1.18,
    )
    c.txt(
        14,
        7.0,
        spec["verdict_note"],
        size=6.2,
        color=NAVY,
        bold=True,
        bounds=(12, 0.5, 460, 14),
    )
    return c


MEASURE_DPI = 1440  # at 72 dpi, hinting makes texts narrower than they are in the PDF


def fit_texts(fig: mpl.figure.Figure, canvas: PlateCanvas) -> None:
    """Shrink a text that is slightly too wide for its box, never below MIN_FONT_PT."""
    fig.set_dpi(MEASURE_DPI)
    to_px = canvas.ax.transData.transform
    for art, (x0, _y0, x1, _y1), label in canvas.text_records:
        box, anchor = art.get_window_extent(), to_px(art.get_position())[0]
        left, right = to_px((x0, 0))[0], to_px((x1, 0))[0]
        factor = min(
            1.0,
            (anchor - left) / (anchor - box.x0) if box.x0 < left else 1.0,
            (right - anchor) / (box.x1 - anchor) if box.x1 > right else 1.0,
        )
        if factor < 1.0:
            new_size = max(MIN_FONT_PT, art.get_fontsize() * factor * 0.995)
            art.set_fontsize(new_size)
    fig.set_dpi(72)


def verify_canvas_geometry(
    fig: mpl.figure.Figure, canvas: PlateCanvas, spec: dict[str, Any]
) -> None:
    """Assert minimum printed font size, container bounds, and strict zero pairwise overlap."""
    fit_texts(fig, canvas)
    fig.set_dpi(MEASURE_DPI)
    scale = 72.0 / MEASURE_DPI
    bbs: list[tuple[mpl.transforms.Bbox, str]] = []
    for art, (rx0, ry0, rx1, ry1), label in canvas.text_records:
        assert art.get_fontsize() >= MIN_FONT_PT - 1e-6, (
            f"Card {spec['index']} ({spec['file_stem']}) font {art.get_fontsize():.2f}pt < {MIN_FONT_PT:.2f}pt for {label!r}"
        )
        ry0, ry1 = ry0 - Y_BASE, ry1 - Y_BASE
        bb = art.get_window_extent().transformed(mpl.transforms.Affine2D().scale(scale))
        assert (
            bb.x0 >= 1.5
            and bb.x1 <= WIDTH_PT - 1.5
            and bb.y0 >= 1.5
            and bb.y1 <= HEIGHT_PT - 1.5
        ), (
            f"Card {spec['index']} ({spec['file_stem']}) canvas overflow for {label!r}: "
            f"bbox=({bb.x0:.1f}, {bb.y0:.1f}, {bb.x1:.1f}, {bb.y1:.1f})"
        )
        assert (
            bb.x0 >= rx0 - 0.3
            and bb.x1 <= rx1 + 0.3
            and bb.y0 >= ry0 - 1.0
            and bb.y1 <= ry1 + 1.0
        ), (
            f"Card {spec['index']} ({spec['file_stem']}) box overflow for {label!r}: "
            f"bbox=({bb.x0:.1f}, {bb.y0:.1f}, {bb.x1:.1f}, {bb.y1:.1f}) vs "
            f"bounds=({rx0:.1f}, {ry0:.1f}, {rx1:.1f}, {ry1:.1f})"
        )
        bbs.append((bb, label))

    n = len(bbs)
    for i in range(n):
        bi, li = bbs[i]
        for j in range(i + 1, n):
            bj, lj = bbs[j]
            overlap_x = min(bi.x1, bj.x1) - max(bi.x0, bj.x0)
            overlap_y = min(bi.y1, bj.y1) - max(bi.y0, bj.y0)
            assert not (overlap_x > 0.6 and overlap_y > 0.6), (
                f"Card {spec['index']} ({spec['file_stem']}) TEXT OVERLAP ({overlap_x:.1f}x{overlap_y:.1f}pt) "
                f"between {li!r} and {lj!r}"
            )
    fig.set_dpi(72)


def main() -> None:
    if sys.argv[1:] == ["--export-starts"]:
        export_starts()
        return
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE
    out_dir.mkdir(parents=True, exist_ok=True)

    src = load_empirical_sources()
    specs = build_specs(src, starting_states(src))

    specs_path = HERE / "atlas-specs.json"
    specs_json = (
        json.dumps(
            {
                "schema_version": "2.1",
                "plate_count": len(specs),
                "dimensions_pt": {"width": WIDTH_PT, "height": HEIGHT_PT},
                "evidence": {
                    "Real": "drawn from archived weights, or regenerated from the recorded seed and checked against the archive",
                    "Measured": "counts, shares or maps read from the archived results",
                    "Schematic": "architecture from the published code; trained weights or final graph were not archived and are not drawn",
                    "Illustrative": "illustrative schematic correlation wiring; thresholded industry graph and trained weights were not archived",
                    "Expected": "follows from the random start",
                },
                "plates": without_arrays(specs),
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )
    if out_dir == HERE or not specs_path.exists():
        specs_path.write_text(specs_json, encoding="utf-8")
    else:
        assert specs_path.read_text(encoding="utf-8") == specs_json, (
            "atlas-specs.json out of sync with sealed sources!"
        )

    qmd_path = HERE.parent / "paper.qmd"
    if qmd_path.exists():
        verify_paper_captions(specs, qmd_path.read_text(encoding="utf-8"))

    # 1. Two-up reading copy (atlas-r16.pdf): 28 pages covering all 56 cards
    with PdfPages(out_dir / "atlas-r16.pdf", metadata=PDF_META) as pdf:
        page_w_pt, page_h_pt = 540.0, 660.0
        for i in range(0, len(specs), 2):
            fig = plt.figure(figsize=(page_w_pt / 72.0, page_h_pt / 72.0), dpi=72)
            for j in range(2):
                if i + j < len(specs):
                    y_bot = 346.0 if j == 0 else 28.0
                    ax = fig.add_axes(
                        [
                            36.0 / page_w_pt,
                            y_bot / page_h_pt,
                            WIDTH_PT / page_w_pt,
                            HEIGHT_PT / page_h_pt,
                        ]
                    )
                    fit_texts(fig, draw_plate(ax, specs[i + j]))
            pdf.savefig(fig)
            plt.close(fig)
    assert b"/CreationDate" not in (out_dir / "atlas-r16.pdf").read_bytes()

    # 2. Individual vector plates (study-62..103-atlas and study-109..122-atlas)
    for spec in specs:
        fig = plt.figure(figsize=(WIDTH_PT / 72.0, HEIGHT_PT / 72.0), dpi=72)
        ax = fig.add_axes([0, 0, 1, 1])
        canvas = draw_plate(ax, spec)
        verify_canvas_geometry(fig, canvas, spec)

        stem = out_dir / spec["file_stem"]
        mpl.rcParams["svg.hashsalt"] = spec["file_stem"]
        fig.savefig(stem.with_suffix(".pdf"), metadata=PDF_META)
        fig.savefig(stem.with_suffix(".svg"), metadata={"Date": None})
        plt.close(fig)

        svg_bytes = stem.with_suffix(".svg").read_bytes().replace(b" \n", b"\n")
        stem.with_suffix(".svg").write_bytes(svg_bytes)
        svg_root = ET.fromstring(svg_bytes)
        assert svg_root.get("width") == "468pt", (
            spec["file_stem"],
            svg_root.get("width"),
        )
        assert svg_root.get("height") == "288pt", (
            spec["file_stem"],
            svg_root.get("height"),
        )
        assert not svg_root.findall(".//{*}image"), (
            f"Raster image found in {spec['file_stem']}.svg"
        )
        pdf_bytes = stem.with_suffix(".pdf").read_bytes()
        assert pdf_bytes.startswith(b"%PDF-") and b"/CreationDate" not in pdf_bytes

    print(
        f"{len(specs)} plates written: no text overlaps, 468 x 288 pt, vector PDF and SVG."
    )


if __name__ == "__main__":
    main()
