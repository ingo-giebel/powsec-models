"""Presentation contracts for the reference study, not a second simulator."""

import csv
import json
import shutil
from datetime import date
from xml.etree import ElementTree as ET

import pytest

import figures as f


def test_reject_modified_inputs(tmp_path):
    shutil.copytree(f.PAPER / "inputs", tmp_path, dirs_exist_ok=True)
    (tmp_path / "hindcast-daily-summary.csv").write_bytes(b"")
    with pytest.raises(ValueError, match="Checksum mismatch"):
        f.Study(tmp_path)


def test_calendar():
    s = f.Study(f.PAPER / "inputs")
    assert len(s.days) == 292 and (s.days[-1] - s.days[0]).days == 291
    assert len(s.completed) == 21
    assert s.days[s.spot.argmin()].isoformat() == "2026-12-05"
    assert s.start == 67466.70
    assert s.completed[8]["epoch_index"] == 472
    assert s.completed[8]["realized_duration_seconds"] == 1345916


def test_vectors(tmp_path):
    f.render(f.PAPER / "inputs", tmp_path)
    assert len(list(tmp_path.iterdir())) == 2 * len(f.PLOTS)
    for svg in tmp_path.glob("*.svg"):
        root = ET.parse(svg).getroot()
        assert root.attrib["width"] == "468pt"
        assert not root.findall(".//{*}image")
        pdf = svg.with_suffix(".pdf").read_bytes()
        assert pdf.startswith(b"%PDF-") and b"/CreationDate" not in pdf


def test_error_ratios():
    rows = f.benchmark_rows(f.Study(f.PAPER / "inputs"))
    assert len(rows) == 15
    for (_, ratio), expected in zip(
        rows,
        [
            39914 / 9073,
            699.8 / 114.6,
            11.81 / 11.39,
            183507 / 64987,
            11188.2 / 0.66518,
            0.25784 / 0.03945,
            0.028 / 0.0255,
            7723 / 3388,
            8777 / 4308,
            5.08 / 5.67,
            0.125 / 0.105,
            0.064826 / 0.10755,
            0.07573 / 0.0768,
            0.064826 / 0.06121,
            0.07573 / 0.03225,
        ],
        strict=True,
    ):
        assert ratio == pytest.approx(expected, rel=0.005)


def test_network_overviews_keep_texts_apart():
    s = f.Study(f.PAPER / "inputs")
    for draw in (f.designs, f.swingnets):
        fig = draw(s)
        fig.set_dpi(720)  # hinting at low resolution makes texts look narrower
        width, height = fig.canvas.get_width_height()
        texts = [t for ax in fig.axes for t in ax.texts if t.get_text().strip()]
        boxes = [(t.get_text(), t.get_window_extent()) for t in texts]
        gap = 2 * fig.dpi / 72  # two points between neighbors on a line
        for i, (name, b) in enumerate(boxes):
            assert 0 <= b.x0 and b.x1 <= width and 0 <= b.y0 and b.y1 <= height, name
            for other, c in boxes[i + 1 :]:
                apart_x = max(b.x0, c.x0) - min(b.x1, c.x1)
                apart_y = max(b.y0, c.y0) - min(b.y1, c.y1)
                assert apart_x >= gap or apart_y >= -1, (name, other)
        f.plt.close(fig)


def test_attribution_and_simrepair_bounds_and_round14_dates():
    s = f.Study(f.PAPER / "inputs")
    for draw in (f.attribution, f.simrepair):
        fig = draw(s)
        fig.set_dpi(720)
        fig.canvas.draw()
        width, height = fig.canvas.get_width_height()
        texts = [t for ax in fig.axes for t in ax.texts if t.get_text().strip()]
        boxes = [(t.get_text(), t.get_window_extent()) for t in texts]
        gap = 2 * fig.dpi / 72
        for i, (name, b) in enumerate(boxes):
            assert 0 <= b.x0 and b.x1 <= width and 0 <= b.y0 and b.y1 <= height, name
            for other, c in boxes[i + 1 :]:
                apart_x = max(b.x0, c.x0) - min(b.x1, c.x1)
                apart_y = max(b.y0, c.y0) - min(b.y1, c.y1)
                assert apart_x >= gap or apart_y >= -1, (name, other)
        f.plt.close(fig)

    remediated = json.loads((f.ROUND_14 / "remediated_ablation14.json").read_bytes())[
        "cells"
    ]
    first_zero = {}
    off_rates = {}
    for cell in (
        "baseline-1024",
        "etf-only-1024",
        "miner-only-1024",
        "both-1024",
        "both-10000",
    ):
        daily = list(
            csv.DictReader(
                (f.ROUND_14 / "runs" / cell / "hindcast-daily-summary.csv")
                .read_text()
                .splitlines()
            )
        )
        first_zero[cell] = date.fromisoformat(
            next(r["date_utc"] for r in daily if float(r["hc_hr_q50"]) == 0.0)
        )
        off_rates[cell] = round(
            100.0
            * float(
                remediated[cell]["estimands"]["hashrate_survival_exceedance"][
                    "all_disabled_mean"
                ]
            ),
            1,
        )

    ref = first_zero["baseline-1024"]
    assert ref == date(2026, 5, 30)
    assert (first_zero["etf-only-1024"] - ref).days == -20
    assert (first_zero["both-1024"] - ref).days == -17
    assert (first_zero["both-10000"] - ref).days == -16
    assert (first_zero["miner-only-1024"] - ref).days == 6
    assert off_rates == {
        "baseline-1024": 95.3,
        "etf-only-1024": 25.0,
        "miner-only-1024": 95.3,
        "both-1024": 21.9,
        "both-10000": 21.9,
    }

    qmd = (f.ROOT / "paper/paper.qmd").read_text()
    readme = (f.ROOT / "README.md").read_text()
    r14_readme = (f.ROUND_14 / "README.md").read_text()
    for text in (qmd, readme, r14_readme):
        assert "16–20" not in text and "16-20" not in text
        assert "16–17" in text
    for rate in ("95.3%", "25.0%", "21.9%"):
        assert rate in qmd
