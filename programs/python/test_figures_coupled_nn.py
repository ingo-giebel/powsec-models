"""Vector, determinism, layout-collision, and numerical alignment checks for plates 104-108."""

from __future__ import annotations

from xml.etree import ElementTree as ET

import matplotlib.pyplot as plt
import pytest
from matplotlib.patches import FancyBboxPatch
from matplotlib.text import Text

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
