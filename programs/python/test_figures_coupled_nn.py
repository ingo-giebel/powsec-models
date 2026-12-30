"""Vector, determinism, layout-collision, and numerical alignment checks for study and field-guide plates."""

from __future__ import annotations

import ast
import contextlib
import itertools
import json
import re
import runpy
import subprocess
from datetime import date
from types import SimpleNamespace
from xml.etree import ElementTree as ET

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.patches import Circle, FancyBboxPatch
from matplotlib.text import Text

import figures as study
import figures_coupled_nn as f


def test_vectors_and_determinism(tmp_path):
    out_a = tmp_path / "run_a"
    out_b = tmp_path / "run_b"
    files_a = f.render(output=out_a)
    files_b = f.render(output=out_b)
    assert len(f.PLOTS) == 5
    assert len(files_a) == 2 * len(f.PLOTS) == 10
    assert len(files_b) == 10

    for name, _ in f.PLOTS:
        svg_a = out_a / f"{name}.svg"
        svg_b = out_b / f"{name}.svg"
        pdf_a = out_a / f"{name}.pdf"
        pdf_b = out_b / f"{name}.pdf"

        root = ET.parse(svg_a).getroot()
        assert root.attrib["width"] == "468pt"
        assert not root.findall(".//{*}image")

        pdf_bytes = pdf_a.read_bytes()
        assert pdf_bytes.startswith(b"%PDF-")
        assert b"/CreationDate" not in pdf_bytes
        assert svg_a.read_bytes() == svg_b.read_bytes()
        assert pdf_bytes == pdf_b.read_bytes()


def test_architecture_plates_zero_text_overlap_or_clipping():
    f._apply_rc()
    data = f.CoupledData()
    for plate_name, plot_fn in (
        ("study-107-coupled-nn1-architecture", f.plot_107_nn1_architecture),
        ("study-108-coupled-nn2-architecture", f.plot_108_nn2_architecture),
    ):
        fig = plot_fn(data)
        try:
            fig.canvas.draw()
            renderer = fig.canvas.get_renderer()
            fb = fig.bbox
            pt_per_px = 72.0 / fig.dpi
            width_pt = fb.width * pt_per_px
            assert width_pt == pytest.approx(468.0)
            right_limit_pt = width_pt - 10.0  # <= 458 pt
            seen_ids: set[int] = set()
            boxes: list[tuple[str, object]] = []
            for t in fig.findobj(Text):
                if id(t) in seen_ids or not t.get_visible():
                    continue
                seen_ids.add(id(t))
                raw = t.get_text().strip()
                if not raw:
                    continue
                bb = t.get_window_extent(renderer=renderer)
                if bb.width <= 0 or bb.height <= 0:
                    continue
                assert bb.x0 >= fb.x0 + 0.5, (
                    f"{plate_name} left-clipped: {raw!r} ({bb})"
                )
                assert bb.y0 >= fb.y0 + 0.5, (
                    f"{plate_name} bottom-clipped: {raw!r} ({bb})"
                )
                x1_pt = (bb.x1 - fb.x0) * pt_per_px
                assert x1_pt <= right_limit_pt, (
                    f"{plate_name} right-edge > {right_limit_pt:.1f}pt ({x1_pt:.2f}pt): {raw!r}"
                )
                assert bb.y1 <= fb.y1 - 0.5, f"{plate_name} top-clipped: {raw!r} ({bb})"
                boxes.append((raw, bb))

            tol = 0.75  # sub-pixel AA slack in display pixels
            for i in range(len(boxes)):
                ti, bi = boxes[i]
                for j in range(i + 1, len(boxes)):
                    tj, bj = boxes[j]
                    ox = min(bi.x1, bj.x1) - max(bi.x0, bj.x0)
                    oy = min(bi.y1, bj.y1) - max(bi.y0, bj.y0)
                    assert not (ox > tol and oy > tol), (
                        f"{plate_name} text overlap ({ox:.2f}x{oy:.2f}px): "
                        f"{ti!r} vs {tj!r}"
                    )

            # Verify every text anchored inside a schematic card fits inside its card border
            ax0 = fig.axes[0]
            cards = [
                p
                for p in ax0.patches
                if isinstance(p, FancyBboxPatch) and p.get_width() < 33.5
            ]
            for c in cards:
                cb = c.get_window_extent(renderer=renderer)
                for raw, bb in boxes:
                    ty = 0.5 * (bb.y0 + bb.y1)
                    if cb.x0 + 1.0 <= bb.x0 <= cb.x1 - 4.0 and cb.y0 <= ty <= cb.y1:
                        assert bb.x1 <= cb.x1 - 1.0, (
                            f"{plate_name} card horizontal overflow: {raw!r} ({bb} vs {cb})"
                        )
                        assert bb.y0 >= cb.y0 + 0.5 and bb.y1 <= cb.y1 - 0.5, (
                            f"{plate_name} card vertical overflow: {raw!r} ({bb} vs {cb})"
                        )

            # Also verify unhinted 72-DPI (1 px == 1 PDF pt) bounds stay <= 458 pt (width - 10pt)
            fig_pt = plot_fn(data)
            try:
                fig_pt.set_dpi(72.0)
                fig_pt.canvas.draw()
                pt_renderer = fig_pt.canvas.get_renderer()
                for t in fig_pt.findobj(Text):
                    if not t.get_visible() or not t.get_text().strip():
                        continue
                    pbb = t.get_window_extent(renderer=pt_renderer)
                    if pbb.width <= 0 or pbb.height <= 0:
                        continue
                    assert pbb.x1 <= right_limit_pt, (
                        f"{plate_name} 72-DPI right-edge > {right_limit_pt:.1f}pt "
                        f"({pbb.x1:.2f}pt): {t.get_text().strip()!r}"
                    )
            finally:
                plt.close(fig_pt)
        finally:
            plt.close(fig)


def test_numerical_alignment_with_results20():
    d = f.CoupledData()
    res = d.results
    ablation = d.ablation
    ctrl = d.controls
    topo = d.topology

    assert res["sessions"] == 1754
    assert res["period"] == ["2020-01-02", "2026-12-23"]
    assert res["passed"] is False
    assert d.policy["bucket_lengths_sessions"] == [
        1,
        1,
        1,
        1,
        1,
        1,
        5,
        10,
        15,
        21,
        42,
        63,
        84,
        126,
        132,
        252,
    ]
    assert sum(d.policy["bucket_lengths_sessions"]) == 756

    # Primary coupled runs
    expected_full = {
        "01": (135602.77, -0.4017, 165),
        "02": (108686.39, -0.5022, 568),
        "03": (236440.16, -0.3090, 143),
    }
    for seed, (end, dd, sw) in expected_full.items():
        row = res["full"][seed]
        assert row["end"] == pytest.approx(end, abs=0.02)
        assert row["max_drawdown"] == pytest.approx(dd, abs=0.0005)
        assert row["switches"] == sw
        assert row["settled_rate"] == [1.0, 1.0]
        assert row["mean_ticks"] == [4.0, 4.0]
        assert row["oscillating"] == [0, 0]
        assert row["unsettled_hold_fallbacks"] == 0

    # Key comparators and falsification controls
    assert res["passive"]["BTC"]["end"] == pytest.approx(660730.79, abs=0.02)
    assert res["ma200"]["end"] == pytest.approx(626864.41, abs=0.02)
    assert res["ridge_756"]["cost_aware"]["end"] == pytest.approx(94415.06, abs=0.02)
    for seed, perm_end, mask_end in [
        ("01", 113605.07, 145120.70),
        ("02", 200345.44, 123054.24),
        ("03", 228511.21, 279566.14),
    ]:
        assert ablation[seed]["permuted_targets"]["end"] == pytest.approx(
            perm_end, abs=0.02
        )
        assert ablation[seed]["mask_only_2015"]["end"] == pytest.approx(
            mask_end, abs=0.02
        )

    # L2 cache footprint & Almeida-Pineda convergence
    fp01 = res["l2_footprint_summary"]["01"]
    assert fp01["primary_regularized"]["combined_bytes"] == 258488
    assert fp01["scale_10k_1m"]["combined_bytes"] == 7087139
    assert topo["receipts"]["full-01"]["cycles"][-1]["nn1"]["hidden"] == 554
    assert topo["receipts"]["full-01"]["cycles"][-1]["nn2"]["hidden"] == 140
    assert topo["receipts"]["scale_10k_1m-01"]["cycles"][-1]["nn1"]["hidden"] == 10340
    assert topo["receipts"]["scale_10k_1m-01"]["cycles"][-1]["nn2"]["hidden"] == 1065

    # Joint Holm adjustment & multi-cutoff prefix proof
    assert ctrl["by_seed"]["03"]["block_bootstrap_L21_vs_fixed_random_cyclic"][
        "holm_p"
    ] == pytest.approx(0.7896, abs=0.0005)
    for seed in f.SEEDS:
        for cut in ("cut_2021", "cut_2022"):
            assert ctrl["by_seed"][seed]["cutoffs"][cut]["max_prefix_delta_usd"] == 0.0
            assert (
                ctrl["by_seed"][seed]["cutoffs"][cut]["truncation_bit_identical"]
                is True
            )
            assert (
                ctrl["by_seed"][seed]["cutoffs"][cut]["corruption_prefix_bit_identical"]
                is True
            )


def test_snapshots_alignment_with_topology20_and_results20():
    d = f.CoupledData()
    snap = d.snapshots
    r01 = d.topology["receipts"]["full-01"]
    s01 = d.topology["receipts"]["scale_10k_1m-01"]
    res01 = d.results["full"]["01"]

    assert snap["config_sha256"] == r01["config_sha256"]
    assert snap["dataset_manifest_sha256"] == r01["dataset_manifest_sha256"]
    assert snap["seed_hex"] == r01["seed_hex"]
    assert snap["memory_footprint"] == r01["memory_footprint"]

    # NN1 input partition: 105 + 75 + 60 + 528 + 1056 == 1824 (768 signal + 1056 metadata)
    in1 = snap["nn1_input_schema"]
    assert in1["total_channels"] == 1824
    assert in1["signal_channels"] == 768
    assert in1["mask_age_source_id_channels"] == 1056
    assert [sn["channels"] for sn in in1["super_nodes"]] == [105, 75, 60, 528, 1056]

    # NN2 input partition: 12 + 3 + 2 == 17 named channels
    in2 = snap["nn2_input_schema"]
    assert in2["total_channels"] == 17
    assert len(in2["channels"]) == 17
    assert [sn["channels"] for sn in in2["super_nodes"]] == [12, 3, 2]

    # Exact Cycle 0 -> Cycle 4 node & synapse conservation for NN1 and NN2
    n1_0 = snap["initial"]["nn1"]
    n1_4 = snap["trained_pre_test"]["nn1"]
    assert (n1_0["hidden"], n1_0["synapses"]["total_forward"]) == (512, 28672)
    assert (
        n1_0["synapses"]["input_to_hidden"]["count"],
        n1_0["synapses"]["recurrent_hidden_to_hidden"]["count"],
        n1_0["synapses"]["readout_hidden_to_output"]["count"],
    ) == (18749, 5827, 4096)
    assert (n1_4["hidden"], n1_4["newborn_survivors"], n1_4["cumulative_births"]) == (
        554,
        42,
        42,
    )
    assert (
        n1_4["synapses"]["total_forward"],
        n1_4["synapses"]["sparse_csr"],
        n1_4["synapses"]["input_to_hidden"]["count"],
        n1_4["synapses"]["recurrent_hidden_to_hidden"]["count"],
        n1_4["synapses"]["readout_hidden_to_output"]["count"],
        n1_4["cumulative_pruned_synapses"],
    ) == (27905, 23473, 16891, 6582, 4432, 2447)

    n2_0 = snap["initial"]["nn2"]
    n2_4 = snap["trained_pre_test"]["nn2"]
    assert (n2_0["hidden"], n2_0["synapses"]["total_forward"]) == (128, 4096)
    assert (
        n2_0["synapses"]["input_to_hidden"]["count"],
        n2_0["synapses"]["recurrent_hidden_to_hidden"]["count"],
        n2_0["synapses"]["readout_hidden_to_output"]["count"],
    ) == (409, 3175, 512)
    assert (n2_4["hidden"], n2_4["newborn_survivors"], n2_4["cumulative_births"]) == (
        140,
        12,
        12,
    )
    assert (
        n2_4["synapses"]["total_forward"],
        n2_4["synapses"]["sparse_csr"],
        n2_4["synapses"]["input_to_hidden"]["count"],
        n2_4["synapses"]["recurrent_hidden_to_hidden"]["count"],
        n2_4["synapses"]["readout_hidden_to_output"]["count"],
        n2_4["cumulative_pruned_synapses"],
    ) == (4160, 3600, 268, 3332, 560, 368)

    # Exact SHA-256 and test-walk decision-margin alignment
    assert (
        snap["trained_pre_test"]["combined_state_sha256"]
        == r01["test"]["model_state_sha256_pre_test"]
    )
    assert (
        snap["post_test_online"]["combined_state_sha256"]
        == r01["test"]["model_state_sha256_post_test"]
    )
    froz = snap["trained_pre_test"]["frozen_test_diagnostics"]
    loss = snap["trained_pre_test"]["loss_only_test_diagnostics"]
    online_diag = snap["post_test_online"]["online_test_diagnostics"]
    assert froz["switches"] == 0 and froz["updates"] == 0
    assert loss["switches"] == 0 and loss["updates"] == 1753
    assert froz["nn2_decision_margin"]["max"] == pytest.approx(0.000556, abs=2e-6)
    assert froz["nn2_decision_margin"]["sessions_above_gate"] == 0
    assert online_diag["switches"] == res01["switches"] == 165
    assert online_diag["updates"] == r01["test"]["updates"] == 1124
    assert online_diag["terminal_wealth"] == pytest.approx(res01["end"], abs=1e-2)
    assert online_diag["nn2_decision_margin"]["sessions_above_gate"] > 1000

    # 10k/1M scale coupled edges alignment
    sc_edges = s01["cycles"][-1]["nn1"]["edges"] + s01["cycles"][-1]["nn2"]["edges"]
    assert sc_edges == 1055371


def _paper_round20_window() -> str:
    text = (f.ROOT / "paper/paper.qmd").read_text(encoding="utf-8")
    _, heading, body = text.partition("{#sec-app-coupled-nn}")
    assert heading
    return re.split(r"^#{1,2} ", body, maxsplit=1, flags=re.MULTILINE)[0]


def _check_snapshot_prose(text, snapshots):
    def paragraph(anchor):
        (line,) = [line for line in text.splitlines() if anchor in line]
        return line.replace("`", "").replace(r"$\to$", "→")

    caption = paragraph("{#fig-coupled-nn1-arch ")
    sensory = paragraph("(@fig-coupled-nn1-arch)")
    policy = paragraph("(@fig-coupled-nn2-arch)")
    snapshots_by_seed = {seed: f.snapshot_for_seed(snapshots, seed) for seed in f.SEEDS}
    stats = {
        seed: f.compute_metadata_input_stats(snap)
        for seed, snap in snapshots_by_seed.items()
    }
    primary = stats["01"]
    f.validate_metadata_prose(text, primary)
    for line in (caption, sensory):
        f.validate_metadata_prose(line, primary)
        assert f"{primary['metadata_channel_share_pct']:.1f}%" in line
        assert f"{primary['drive_share_pct']:.1f}% of test-time" in line
    assert (
        f"{primary['initial_synapses']:,} at Cycle 0 to {primary['trained_synapses']:,} at Cycle 4"
        in sensory
    )
    for seed in f.SEEDS[1:]:
        meta = stats[seed]
        assert (
            f"{meta['initial_synapses']:,} → {meta['trained_synapses']:,} in seed {seed}"
            in sensory
        )
        assert (
            f"{meta['initial_weight_share_pct']:.1f}% → {meta['trained_weight_share_pct']:.1f}% in seed {seed}"
            in sensory
        )
        assert f"{meta['drive_share_pct']:.1f}% in seed {seed}" in sensory

    # Bind each transition to its seed and channel, not to a bag of counts.
    blocks = re.split(
        r"\bin seed (\d\d), ", policy.partition("(coupled-nn-snapshots.json):")[2]
    )
    assert blocks[1::2] == list(f.SEEDS)
    for seed, block in zip(f.SEEDS, blocks[2::2], strict=True):
        channels = f.compute_nn2_channel_pruning(snapshots_by_seed[seed])["channels"]
        expected = {
            c["name"]: (c["initial_synapses"], c["trained_synapses"])
            for c in channels
            if c["trained_synapses"] <= 2 or c["group"] == 1
        }
        found = re.findall(r"(\w+) (?:at |\()?(\d+) → (\d+)", block)
        assert len(found) == len(expected)
        assert {name: (int(a), int(b)) for name, a, b in found} == expected

    # Snapshot diagnostics do not constitute a nested selection receipt.
    samples = snapshots_by_seed["01"]["almeida_pineda"]["nn1"]["samples"]
    assert f"**read-only diagnostic** on `{samples}` settled test sessions" in text
    assert (
        "were fixed prior to the holdout run without an archived nested search receipt"
        in text
    )
    assert "not blind out-of-sample evidence" in text


def test_snapshot_prose_is_bound_to_each_claim():
    text = _paper_round20_window()
    snapshots = f.CoupledData().snapshots
    _check_snapshot_prose(text, snapshots)
    for bad in (
        text + "\nTraining shifted input weight onto these metadata channels.",
        text.replace(
            "58.1% to 52.3%, yet they supplied 89.5%",
            "68.1% to 42.3%, yet they supplied 99.5%",
        ),
        text.replace(
            r"`pos_weight_btc` (`15` $\to$ `0`)", r"`pos_weight_btc` (`15` $\to$ `9`)"
        ),
        text.replace(
            "were fixed prior to the holdout run without an archived nested search receipt",
            "were chosen by nested validation before 2020",
        ),
    ):
        assert bad != text
        with pytest.raises((AssertionError, ValueError)):
            _check_snapshot_prose(bad, snapshots)


def _rendered_text(plot_fn, data: f.CoupledData) -> str:
    f._apply_rc()
    fig = plot_fn(data)
    try:
        fig.canvas.draw()
        seen: set[int] = set()
        parts: list[str] = []
        for t in fig.findobj(Text):
            if id(t) in seen or not t.get_visible():
                continue
            seen.add(id(t))
            raw = t.get_text().strip()
            if raw:
                parts.append(raw)
        return "\n".join(parts)
    finally:
        plt.close(fig)


def test_all_three_seed_snapshots_alignment_and_disconnected_channels():
    d = f.CoupledData()
    assert "seeds" in d.snapshots
    assert tuple(sorted(d.snapshots["seeds"].keys())) == f.SEEDS

    expected_zero_by_seed = {
        "01": {
            "nn1_residual": 23,
            "pos_weight_btc": 26,
            "pos_weight_msci": 19,
            "portfolio_drawdown": 31,
        },
        "02": {
            "nn1_residual": 24,
            "nn1_unsettled_flag": 30,
            "pos_weight_btc": 15,
            "portfolio_drawdown": 19,
        },
        "03": {
            "nn1_residual": 27,
            "nn1_unsettled_flag": 30,
            "pos_weight_btc": 26,
            "pos_weight_msci": 25,
            "smoothed_turnover": 28,
        },
    }
    expected_low_by_seed = {
        "01": {"nn1_unsettled_flag": (22, 1), "smoothed_turnover": (22, 1)},
        "02": {"pos_weight_msci": (20, 1), "smoothed_turnover": (37, 2)},
        "03": {"portfolio_drawdown": (28, 1)},
    }

    paper_slice = _paper_round20_window()
    r20_readme = (f.ROUND_20 / "README.md").read_text(encoding="utf-8")

    for seed in f.SEEDS:
        snap = f.snapshot_for_seed(d.snapshots, seed)
        rec = d.topology["receipts"][f"full-{seed}"]
        res = d.results["full"][seed]
        assert snap["config_sha256"] == rec["config_sha256"]
        assert snap["dataset_manifest_sha256"] == rec["dataset_manifest_sha256"]
        assert snap["seed_hex"] == rec["seed_hex"]
        assert snap["memory_footprint"] == rec["memory_footprint"]
        assert (
            snap["trained_pre_test"]["combined_state_sha256"]
            == rec["test"]["model_state_sha256_pre_test"]
        )
        assert (
            snap["post_test_online"]["combined_state_sha256"]
            == rec["test"]["model_state_sha256_post_test"]
        )
        assert (
            snap["post_test_online"]["online_test_diagnostics"]["switches"]
            == res["switches"]
        )

        pruning = f.compute_nn2_channel_pruning(snap)
        zero_map = {
            c["name"]: c["initial_synapses"] for c in pruning["zero_synapse_channels"]
        }
        assert zero_map == expected_zero_by_seed[seed]
        for ch in pruning["zero_synapse_channels"]:
            assert ch["post_test_synapses"] == 0
            assert ch["name"] in paper_slice
            assert ch["name"] in r20_readme

        low_map = {
            c["name"]: (c["initial_synapses"], c["trained_synapses"])
            for c in pruning["low_synapse_channels"]
        }
        assert low_map == expected_low_by_seed[seed]

    # Pruning prose must reflect reporting-only reachability and 2.5% of all sparse synapses.
    assert "2.5%` of eligible synapses" not in paper_slice
    assert "2.5%` of all sparse synapses" in paper_slice
    assert "reports—rather than enforces—input/output reachability" in paper_slice

    plate108_text = _rendered_text(f.plot_108_nn2_architecture, d)
    for token in ("w_BTC:0", "w_MSCI:0", "drawdown:0", "resid:0"):
        assert token in plate108_text


def test_metadata_weight_shares_and_prose_guard_f07():
    d = f.CoupledData()
    expected_by_seed = {
        "01": (10841, 8881, 58.1, 52.3, 89.5),
        "02": (10967, 9028, 57.9, 52.2, 89.7),
        "03": (10777, 8845, 57.6, 52.1, 89.9),
    }
    stats_by_seed: dict[str, dict] = {}
    for seed, (s0, s4, w0, w4, drv) in expected_by_seed.items():
        meta = f.compute_metadata_input_stats(f.snapshot_for_seed(d.snapshots, seed))
        stats_by_seed[seed] = meta
        assert meta["total_channels"] == 1824
        assert meta["metadata_channels"] == 1056
        assert meta["metadata_channel_share_pct"] == pytest.approx(57.8947, abs=0.01)
        assert (meta["initial_synapses"], meta["trained_synapses"]) == (s0, s4)
        assert meta["initial_weight_share_pct"] == pytest.approx(w0, abs=0.06)
        assert meta["trained_weight_share_pct"] == pytest.approx(w4, abs=0.06)
        assert meta["trained_weight_share_pct"] < meta["initial_weight_share_pct"]
        assert meta["is_lowest_weight_per_channel"] is True
        assert meta["drive_share_pct"] == pytest.approx(drv, abs=0.06)

    meta01 = stats_by_seed["01"]
    plate107_text = _rendered_text(f.plot_107_nn1_architecture, d)
    paper_slice = _paper_round20_window()
    r20_readme = (f.ROUND_20 / "README.md").read_text(encoding="utf-8")

    # Derived snapshot shares must appear in both Plate 107 and manuscript prose.
    for token in ("57.9%", "58.1%", "52.3%", "89.5%", "10,841", "8,881"):
        assert token in paper_slice, f"missing {token!r} in paper.qmd Round 20 section"
        assert token in r20_readme, f"missing {token!r} in Round 20 README.md"
    for token in ("57.9%", "58.1%", "52.3%", "89.5%", "10,841", "8,881"):
        assert token in plate107_text, f"missing {token!r} in Plate 107 rendered text"

    # Positive cases: truthful prose & plate text pass the metadata guard.
    f.validate_metadata_prose(plate107_text, meta01)
    f.validate_metadata_prose(paper_slice, meta01)
    f.validate_metadata_prose(r20_readme, meta01)

    # Negative cases: any claim of concentration or rising metadata weight share must fail.
    bad_sentences = [
        "three-factor random feedback updates concentrate 52.3% of input weight magnitude onto mask/age/source-ID channels",
        "contrasting mask/source-ID weight concentration and demeaned asset-return readouts",
        "c. Cycle-by-cycle structural ledger (Cycles 0-4) and Failure-3 metadata drive concentration",
        "training raises metadata weight share onto I5",
        "training increases mask and source-ID weight share",
        "the trained model shows a rising metadata share",
        "the metadata weight share rose from 52.3% to 58.1%",
        "The metadata share of input weight grew during training",
        "Metadata weight share: 52.3% → 58.1%",
        "Training shifted input weight onto these metadata channels.",
        *(
            f"Metadata weight share {verb}"
            for verb in ("climbed", "jumped", "expanded", "was up from 52.3%")
        ),
    ]
    for bad in bad_sentences:
        with pytest.raises(ValueError, match="Metadata weight share fell"):
            f.validate_metadata_prose(f"{plate107_text}\n{bad}", meta01)
    with pytest.raises(ValueError, match="transition missing"):
        f.validate_metadata_prose("Metadata weight share fell.", meta01)


def _extract_scale_overrides_from_run20() -> dict[str, object]:
    src = (f.ROUND_20 / "run20.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "CASES":
                    cases = ast.literal_eval(node.value)
                    return dict(cases["scale_10k_1m"][1])
    raise AssertionError("CASES['scale_10k_1m'] not found in run20.py")


def test_nested_selection_disclosure_and_thirteen_scale_overrides_f09():
    archived_receipts = {
        "ridge_756": f.ROUND_20 / "results20.json",
        "stateful_hysteresis_net": f.ROUND_20 / "results20.json",
    }
    paper_slice = _paper_round20_window()
    r20_readme = (f.ROUND_20 / "README.md").read_text(encoding="utf-8")
    r20_amend = (f.ROUND_20 / "AMENDMENTS.txt").read_text(encoding="utf-8")
    check_readme = (
        f.ROOT / "research/checks/round-20-second-program/README.md"
    ).read_text(encoding="utf-8")

    # Positive case: none of the updated documents assert archived nested selection for Rust NNs.
    for doc_text in (paper_slice, r20_readme, r20_amend, check_readme):
        f.validate_nested_selection_claims(doc_text, archived_receipts)

    # Negative case: asserting nested pre-2020 selection without a Rust receipt must fail.
    for bad_claim in (
        "All capacity budgets and learning rates were selected strictly inside nested pre-2020 validation.",
        "Every architecture, capacity budget, tick cap, and learning rate was selected strictly inside nested pre-2020 validation.",
        "regularized capacity selected strictly inside nested pre-2020 validation",
        "Rust neural hyperparameters were selected strictly inside nested pre-2020 validation.",
        "Rust neural hyperparameters were chosen by nested validation before 2020.",
    ):
        with pytest.raises(ValueError, match="without a named receipt file"):
            f.validate_nested_selection_claims(bad_claim, archived_receipts)

    # All 13 scale_10k_1m parameter overrides in run20.py must be disclosed by name.
    overrides = _extract_scale_overrides_from_run20()
    assert len(overrides) == 13
    for param_name in overrides:
        assert param_name in paper_slice, f"missing {param_name!r} in paper.qmd"
        assert param_name in r20_readme, f"missing {param_name!r} in Round 20 README"
        assert param_name in r20_amend, f"missing {param_name!r} in AMENDMENTS.txt"
        assert param_name in check_readme, (
            f"missing {param_name!r} in second-program README"
        )


class _Tensor(np.ndarray):
    """Only the two torch reduction methods used in the sealed evaluation walk."""

    def sum(self, dim, keepdim):
        return np.asarray(self).sum(axis=dim, keepdims=keepdim).view(_Tensor)

    def clamp(self, min):
        return np.maximum(self, min)


def _baseline_walk(source):
    """The sealed Wave-2 PyTorch comparator feeds fractional drift, but trades argmax."""
    tree = ast.parse(source)
    (fit,) = (
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.FunctionDef) and n.name == "fit_and_eval"
    )
    (walk,) = (node for node in fit.body if isinstance(node, ast.With))
    (ledger,) = (
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "eval_discrete_ledger"
    )
    targets = np.array(
        [[0.6, 0.25, 0.15], [0.1, 0.7, 0.2], [0.25, 0.55, 0.2], [0.05, 0.15, 0.8]]
    )
    returns = np.array(
        [
            [0.02, -0.01, 0.001],
            [-0.03, 0.04, 0.002],
            [0.01, 0.03, 0],
            [0.12, 0.1, 0.005],
        ]
    )
    states = []

    def step(x, prev):
        states.append(np.asarray(prev).copy()[0])
        return targets[x[:, 0]].view(_Tensor), None

    scope = {
        "np": np,
        "calls": [],
        "Xe": np.arange(len(targets))[:, None],
        "R_eval": returns,
        "net": SimpleNamespace(step=step),
        "torch": SimpleNamespace(
            no_grad=contextlib.nullcontext,
            tensor=np.array,
            float32=np.float32,
            from_numpy=np.asarray,
            argmax=np.argmax,
        ),
    }
    exec(  # noqa: S102 - selected AST nodes from the sealed research program only
        compile(ast.Module(body=[ledger, walk], type_ignores=[]), "run20.py", "exec"),
        scope,
    )
    calls = np.asarray(scope["calls"])
    np.testing.assert_array_equal(calls, targets.argmax(axis=1))
    np.testing.assert_array_equal(states[0], [0, 0, 1])
    gross = targets * (1 + returns)
    np.testing.assert_allclose(
        [*states[1:], scope["w_prev"][0]], gross / gross.sum(axis=1, keepdims=True)
    )
    day = 1 + returns
    wealth = scope["eval_discrete_ledger"](
        calls, np.ones_like(day), day, np.zeros(3), 1.0
    )
    assert wealth == pytest.approx(day[np.arange(len(day)), calls].prod())
    return calls


def test_baseline_walk_rejects_wrong_position():
    source = (f.ROUND_20 / "run20.py").read_text(encoding="utf-8")
    broken = source.replace("w_prev = gross /", "w_prev = 0 * gross /")
    assert broken != source
    with pytest.raises(AssertionError):
        _baseline_walk(broken)


def test_nn2_position_channels_match_discrete_ledger(tmp_path):
    calls = _baseline_walk((f.ROUND_20 / "run20.py").read_text(encoding="utf-8"))
    # The snapshots publish the channel schema and session totals, not daily
    # input vectors. Execute the actual ledger and input encoder for the latter.
    data = f.CoupledData()
    for seed in f.SEEDS:
        snap = f.snapshot_for_seed(data.snapshots, seed)
        schema = snap["nn2_input_schema"]
        assert "one-hot" in schema["super_nodes"][1]["description"]
        channels = {
            c["name"]: c["channel"] for c in schema["channels"] if c["group"] == 1
        }
        assert channels == {
            "pos_weight_btc": 12,
            "pos_weight_msci": 13,
            "pos_weight_bil": 14,
        }
        diag = snap["post_test_online"]["online_test_diagnostics"]
        assert (
            diag["sessions_by_asset"] == data.results["full"][seed]["sessions_by_asset"]
        )
        assert sum(diag["sessions_by_asset"]) == diag["sessions"]

    source = (f.ROOT / "programs/rust/powsec-core/src/coupled_nn.rs").read_text(
        encoding="utf-8"
    )
    # Compile unchanged production items against minimal market/session inputs.
    items = []
    for start in (
        "fn retention(",
        "fn one_hot(",
        "fn best(",
        "struct Ledger {",
        "impl Ledger {",
        "fn build_nn2_input(",
    ):
        i = source.index(start)
        items.append(source[i : source.index("\n}", i) + 2])
    probe = (
        "\n".join(items)
        + r"""
const NN2_INPUTS: usize = 17;
struct Policy { costs: [f64;3], initial_wealth: f64, state_smoothing: f32, max_propagation_ticks: usize, feature_limit: f64 }
struct Session { overnight: [f64;3], intraday: [f64;3] }
struct SettleOutcome { output: [f32;8], ticks: usize, residual: f32, settled: bool }
fn main() -> Result<(), String> {
    let p = Policy { costs: [0.0;3], initial_wealth: 1.0, state_smoothing: 0.05, max_propagation_ticks: 32, feature_limit: 1.0 };
    let d = Session { overnight: [1.0;3], intraday: [1.0;3] };
    let s = SettleOutcome { output: [0.0;8], ticks: 4, residual: 0.0, settled: true };
    let mut ledger = Ledger::start(&p);
    for arg in std::env::args().skip(1) {
        let chosen = arg.parse::<usize>().map_err(|e| e.to_string())?;
        ledger.mark(&p, &d, chosen)?;
        println!("{:?}", &build_nn2_input(&p, &s, &ledger)[12..15]);
    }
    Ok(())
}
"""
    )
    binary = tmp_path / "ledger"
    subprocess.run(
        ["rustc", "--edition=2024", "-o", binary, "-"],
        cwd=tmp_path,
        text=True,
        input=probe,
        check=True,
    )
    rows = subprocess.check_output([binary, *map(str, calls)], text=True).splitlines()
    np.testing.assert_array_equal([json.loads(r) for r in rows], np.eye(3)[calls])


def test_round20_readme_alignment_f36():
    d = f.CoupledData()
    r20_readme = (f.ROUND_20 / "README.md").read_text(encoding="utf-8")
    paper_slice = _paper_round20_window()

    # Exact scale-run NN2 counts from topology20.json (1,065h / 66,457e, not stale 1,062h / 66,389e).
    sc_nn2 = d.topology["receipts"]["scale_10k_1m-01"]["cycles"][-1]["nn2"]
    assert (sc_nn2["hidden"], sc_nn2["edges"]) == (1065, 66457)
    assert f"{sc_nn2['hidden']:,}h / {sc_nn2['edges']:,}e" in r20_readme
    assert "1,062h" not in r20_readme
    assert "66,389e" not in r20_readme

    # Exact single-step rounded drawdowns and terminal wealths in Table 1 vs JSON receipts.
    row_to_case = {
        "**Coupled Primary (`saturating_divisive`, 2015 OOF)**": "full",
        "Frozen test (`kappa = 0`, zero mutation)": "frozen",
        "Online loss-only (`kappa = 0.1`, unconditional)": "online_loss_only",
        "Constant-sum normalization (ablation)": "constant_sum",
        "Row-$L_1$ contraction (`rho = 0.85`, reference)": "row_l1_contraction",
        "Multi-day Bellman DP teacher (`gamma=0.95, H=21`)": "bellman_dp",
        "Fixed random cyclic network (equal size, no growth)": "fixed_random_cyclic",
        "Permuted training targets (Stream 3 control)": "permuted_targets",
        "NN1-only argmax (`naive`)": "naive",
        "No OOF ablation (`oof_folds = 0`)": "no_oof",
        "`2012..2019` masked window sensitivity": "start_2012_masked",
        "Mask + age + source-ID only (`2012..2019`)": "mask_only_2012",
        "Mask + age + source-ID only (`2015..2019`)": "mask_only_2015",
        "Standard BTC open/close": "standard",
        "SHY in bond slot": "shy",
        "Scale benchmark (`10k` hidden / `1M` synapses; 13 overrides)": "scale_10k_1m",
    }
    table_rows: dict[str, list[str]] = {}
    for line in r20_readme.splitlines():
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 4:
                table_rows[cells[0]] = cells

    cell_re = re.compile(r"`\$([\d,]+)` / `(-?\d+\.\d%)` / `(\d+)`")
    for label, case in row_to_case.items():
        assert label in table_rows, f"Table 1 missing row {label!r}"
        cells = table_rows[label]
        for idx, seed in enumerate(f.SEEDS, start=1):
            m = cell_re.fullmatch(cells[idx])
            assert m is not None, f"Unexpected Table 1 cell format: {cells[idx]!r}"
            rec = d.ablation[seed][case]
            assert m.group(1) == f"{round(rec['end']):,}"
            assert m.group(2) == f"{rec['max_drawdown'] * 100.0:.1f}%"
            assert int(m.group(3)) == rec["switches"]

    shn_cells = table_rows["`STATEFUL_HYSTERESIS_NET` (PyTorch, same panel)"]
    for idx, seed in enumerate(f.SEEDS, start=1):
        m = cell_re.fullmatch(shn_cells[idx])
        assert m is not None
        rec = d.results["stateful_hysteresis_net"]["by_seed"][seed]
        assert m.group(1) == f"{round(rec['end']):,}"
        assert m.group(2) == f"{rec['max_drawdown'] * 100.0:.1f}%"
        assert int(m.group(3)) == rec["switches"]

    for label, key in (
        ("Ridge-756 cost-aware (`alpha = 100`, deterministic)", "cost_aware"),
        ("Ridge-756 unconstrained argmax (deterministic)", "argmax_unconstrained"),
    ):
        m = cell_re.fullmatch(table_rows[label][1])
        assert m is not None
        rec = d.results["ridge_756"][key]
        assert m.group(1) == f"{round(rec['end']):,}"
        assert m.group(2) == f"{rec['max_drawdown'] * 100.0:.1f}%"
        assert int(m.group(3)) == rec["switches"]

    # Disclosure of PyTorch baseline fractional-position state input.
    assert "fractional softmax target weights" in r20_readme
    assert "fractional softmax target weights" in paper_slice


def _svg_labels(stem):
    svg = (study.PAPER / f"{stem}.svg").read_text(encoding="utf-8")
    return re.findall(r"<!-- (.*?) -->", svg)


def test_active_register_and_literature_flow():
    register = (study.ROOT / "literature/README.md").read_text(encoding="utf-8")
    included = int(re.search(r"`(\d+)` screened Milestone `M1`", register)[1])
    assert included == 1112
    assert study.literature_flow() == (2628, 24, 49, 1443, included)
    fig = study.literature(None)
    try:
        live = [t.get_text() for t in fig.axes[0].texts]
    finally:
        plt.close(fig)
    for labels in (live, _svg_labels("study-02-literature")):
        for title, count in (
            ("Records found", 2635),
            ("Unique works", 2628),
            ("Studies included", included),
        ):
            assert labels[labels.index(title) - 1] == f"{count:,}"
        assert any(
            "73 out of scope (24 initial + 49 keyword collisions) and 1,443" in t
            for t in labels
        )


@pytest.fixture(scope="module")
def atlas():
    with mpl.rc_context():
        builder = runpy.run_path(str(study.PAPER / "build_atlas.py"))
        sources = builder["load_empirical_sources"]()
        specs = builder["build_specs"](sources, builder["starting_states"](sources))
    return builder, {s["study_id"]: s for s in specs}


def _result(name):
    return json.loads((study.ROOT / "research" / name).read_bytes())


def _signed(x, digits):
    return f"{x:+.{digits}f}".replace("-", "−")


def _usd(x):
    return f"${x / 1e6:.2f}m"


@pytest.mark.parametrize("sid", [*range(62, 70), *range(79, 89), *range(115, 123)])
def test_plate_results_by_architecture(atlas, sid):
    """Check both the plotted KPI and the verdict, independently of the card input values."""
    _, specs = atlas
    spec = specs[sid]
    labels = _svg_labels(spec["file_stem"])
    key, metrics = spec["key"], spec["metrics"]
    if sid < 70:
        model = "C2" if key == "arch-ens" else key
        models = _result("round-5-networks/results-first-run.json")["all_models"]
        gains = [models[h][model]["gain_vs_present"]["A+B"] for h in ("gk1", "gk7")]
        one, seven = [f"{_signed(v, 2)}%" for v in gains]
        rhythm = _result("round-8-strategy/comb8.json")["models"]["RHYTHM"]["final"]
        end = _result("round-8-strategy/swing8.json")[model]["rhythm"]
        assert one in labels and seven in labels
        assert [b["val"] for b in metrics["bars"]] == gains
        assert (
            f"Verdict: {one} (1d) and {seven} (7d) vs. published formula. With rhythm {_usd(end)}; rhythm alone {_usd(rhythm)}."
            in labels
        )
    elif sid < 89:
        results = _result("round-12-strategy/test12-test.json")
        detection = results["detection"]
        auc = detection[key]["auc"] - detection["SWING"]["auc"]
        row = results["protection"][key]
        start, stop = map(date.fromisoformat, results["days"])
        growth = (row["growth"] - row["growth_constant"]) * 36525 / (stop - start).days
        assert [b["val"] for b in metrics["bars"]] == pytest.approx([auc, growth])
        assert _signed(auc, 3) in labels and f"{_signed(growth, 1)} pp" in labels
        assert (
            f"Verdict: AUC {_signed(auc, 3)} against the swing alone, but {_signed(growth, 1)} percentage points of growth per year against a constant share."
            in labels
        )
    else:
        planned = _result("round-19-selforg/test19.json")["strategies"]
        row = planned[key]
        bitcoin = planned["Always Bitcoin"]
        ridge = planned["Static Ridge Policy Baseline"]["mean_later"]
        verdict = next(label for label in labels if label.startswith("Verdict:"))
        assert verdict.startswith(
            f"Verdict: {_usd(row['mean_later'])}; Bitcoin {_usd(bitcoin['final'])} (lag 0), ridge {_usd(ridge)}."
        )
        assert _usd(row["mean_later"]) in labels
        assert f"no delay: {_usd(row['final'])}" in labels
        assert f"{row['max_dd']:.0%}".replace("-", "−") in labels
        assert f"Bitcoin {bitcoin['max_dd']:.0%}".replace("-", "−") in labels
        assert ("Repaired" in verdict) == (key == "MORPHACT_BASIS_POLICY")
        if "Repaired" in verdict:
            repair = _result("round-19-selforg/correction19.json")["verdict"][
                "primary_family"
            ][key]
            assert (
                f"*Repaired {_usd(repair['mean_later_usd'])}, Holm p={repair['p_itself_holm']:.4f};"
                in verdict
            )
        elif key == "PLASTIC_REWIRING_TDNN":
            assert (
                "Holm" not in verdict
                and f"Trades {row['ann_turnover']:.1f}×/yr." in verdict
            )
        else:
            assert (
                f"Holm p={row['holm_primary_family']['p_itself_holm']:.4f};" in verdict
            )
    assert spec["verdict_note"] in labels


def test_atlas_nodes_clear_of_text(atlas):
    builder, specs = atlas
    with mpl.rc_context({"text.parse_math": False, "font.family": "DejaVu Sans"}):
        for spec in specs.values():
            fig = plt.figure(
                figsize=(builder["WIDTH_PT"] / 72, builder["HEIGHT_PT"] / 72), dpi=72
            )
            try:
                ax = fig.add_axes([0, 0, 1, 1])
                canvas = builder["draw_plate"](ax, spec)
                builder["verify_canvas_geometry"](fig, canvas, spec)
                fig.set_dpi(builder["MEASURE_DPI"])
                nodes = [
                    p.get_path().transformed(p.get_transform())
                    for p in ax.patches
                    if isinstance(p, Circle) and p.get_zorder() > 1
                ]
                for artist, _, label in canvas.text_records:
                    box = artist.get_window_extent()
                    for node in nodes:
                        if node.intersects_bbox(box):
                            # Output counts are white text centered inside a solid output node.
                            assert artist.get_color() == builder[
                                "WHITE"
                            ] and np.allclose(
                                node.get_extents().get_points().mean(axis=0),
                                box.get_points().mean(axis=0),
                                atol=0.5,
                            ), (spec["file_stem"], label)
            finally:
                plt.close(fig)


@pytest.mark.parametrize("plot", [study.skill, study.storm, study.macro, study.regimes])
def test_study_label_clearance(plot):
    with mpl.rc_context():
        mpl.rcdefaults()
        mpl.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans"})
        fig = plot(None)
        try:
            fig.set_dpi(240)
            fig.canvas.draw()
            for ax in fig.axes:
                boxes = []
                for artist in ax.texts:
                    if not artist.get_text():
                        continue
                    background = artist.get_bbox_patch()
                    box = (
                        background.get_window_extent()
                        if background
                        else Text.get_window_extent(artist)
                    )
                    boxes.append((box, artist.get_text()))
                    if artist.get_text().startswith("Evaluation ends"):
                        assert not ax.bbox.overlaps(box)
                    for line in ax.lines:
                        # axhline and axvline blend data and axes coordinates.
                        if line.get_transform() == ax.transData:
                            continue
                        path = line.get_path().transformed(line.get_transform())
                        assert not path.intersects_bbox(box, filled=False), (
                            artist.get_text()
                        )
                for (a, label), (b, other) in itertools.combinations(boxes, 2):
                    assert not a.overlaps(b), (label, other)
        finally:
            plt.close(fig)


def test_headline_contains_complete_band_and_series():
    fig = study.headline(None)
    try:
        ax = fig.axes[0]
        lo, hi = ax.get_ylim()
        curves = _result("round-10-strategy/curves10.json")["chimpanzees"]
        for series in (
            curves["5"],
            curves["95"],
            *(line.get_ydata() for line in ax.lines),
        ):
            assert len(series) == 352
            assert lo < min(series) <= max(series) < hi
        for path in ax.collections[0].get_paths():
            assert np.all((lo < path.vertices[:, 1]) & (path.vertices[:, 1] < hi))
    finally:
        plt.close(fig)


def _glyph_sizes(node, scale=1.0, size=None):
    """Compose every ancestor scale, including mathtext's nested script glyphs."""
    tag = node.tag.split("}")[-1]
    if tag in ("defs", "clipPath"):
        return
    for args in re.findall(r"scale\(([^)]+)\)", node.get("transform", "")):
        scale *= min(abs(float(x)) for x in re.split(r"[,\s]+", args.strip()))
    style = re.search(r"font-size:\s*([.\d]+)", node.get("style", ""))
    if style:
        size = float(style[1])
    elif "font-size" in node.attrib:
        size = float(node.get("font-size").removesuffix("pt").removesuffix("px"))
    if tag in ("text", "tspan") and (node.text or "").strip():
        assert size is not None
        yield size * scale
    if tag == "use":
        href = node.get("{http://www.w3.org/1999/xlink}href", node.get("href", ""))
        if href.startswith("#DejaVu"):
            yield 100 * scale
    for child in node:
        yield from _glyph_sizes(child, scale, size)


def test_printed_type_including_math_scripts():
    tiny = ET.fromstring(
        '<g transform="scale(0.083 -0.083)"><use href="#DejaVuSans-6a" transform="scale(0.7)"/></g>'
    )
    assert min(_glyph_sizes(tiny)) == pytest.approx(5.81)
    checked = []
    for line in (
        (study.ROOT / "paper/paper.qmd").read_text(encoding="utf-8").splitlines()
    ):
        match = re.search(r"figures/(study-[\w-]+)\.pdf", line)
        if not match:
            continue
        root = ET.parse(study.PAPER / f"{match[1]}.svg").getroot()
        width, height = map(float, root.get("viewBox").split()[2:])
        if h := re.search(r"height=([\d.]+)in", line):
            factor = 72 * float(h[1]) / height
        else:
            w = re.search(r"width=([\d.]+)%", line)
            factor = 6.5 * 72 * (float(w[1]) / 100 if w else 1) / width
        minimum = min(_glyph_sizes(root)) * factor
        assert minimum >= 6 - 1e-6, (match[1], minimum)
        checked.append(match[1])
    expected = {path.stem for path in study.PAPER.glob("study-*.svg")} - {
        "study-28-strategies"
    }
    assert sorted(checked) == sorted(expected)


def test_round_20_plates_qualify_untested_causes():
    f._apply_rc()
    data = f.CoupledData()

    fig105 = f.plot_105_settling(data)
    try:
        texts105 = "\n".join(t.get_text() for t in fig105.findobj(Text))
        assert "Jump at S→0+ (g→A/ε);\nslow settling (untested)" in texts105
        assert "⇒ 0% 4-tick settle" not in texts105
    finally:
        plt.close(fig105)

    fig106 = f.plot_106_diagnostics(data)
    try:
        texts106 = "\n".join(t.get_text() for t in fig106.findobj(Text))
        assert "SUSPECTED CAUSE (UNTESTED)" in texts106
        assert "MECHANISTIC ROOT CAUSE" not in texts106
    finally:
        plt.close(fig106)

    svg105 = (study.PAPER / "study-105-coupled-settling.svg").read_text(
        encoding="utf-8"
    )
    assert "<!-- slow settling (untested) -->" in svg105
    assert "0% 4-tick settle" not in svg105

    svg106 = (study.PAPER / "study-106-coupled-diagnostics.svg").read_text(
        encoding="utf-8"
    )
    assert "<!-- SUSPECTED CAUSE (UNTESTED) -->" in svg106
    assert "MECHANISTIC ROOT CAUSE" not in svg106
