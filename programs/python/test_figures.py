"""Presentation contracts for the reference study, not a second simulator."""

import shutil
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
