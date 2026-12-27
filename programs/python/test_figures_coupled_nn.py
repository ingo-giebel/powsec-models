"""Vector, determinism, and numerical alignment checks for Round 20 plates 104-106."""

from __future__ import annotations

from xml.etree import ElementTree as ET

import pytest

import figures_coupled_nn as f


def test_vectors_and_determinism(tmp_path):
    out_a = tmp_path / "run_a"
    out_b = tmp_path / "run_b"
    files_a = f.render(output=out_a)
    files_b = f.render(output=out_b)
    assert len(files_a) == 2 * len(f.PLOTS) == 6
    assert len(files_b) == 6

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
