"""Verify Appendix W reproducibility table coverage, digests, and commands."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PAPER_QMD = ROOT / "paper" / "paper.qmd"
RESEARCH_DIR = ROOT / "research"
PROVENANCE_CSV = RESEARCH_DIR / "provenance.csv"
SUPP_DIR = ROOT / "supplementary"
SUPP_MANIFEST = SUPP_DIR / "supplementary-manifest.json"
SEAL_GATE_RS = (
    ROOT / "programs" / "rust" / "powsec-cli" / "tests" / "release_seal_gate.rs"
)

EXPECTED_HEADERS = [
    "Round / Artifact",
    "Folder",
    "Program / Version",
    "Verification / Replay Command",
    "Expected Digest / Count",
]
SHASUM_CHECK_DIRS = [
    "research/round-15-selfmod",
    "research/round-18-horizons",
    "research/round-19-selforg",
    "research/round-20-coupled-rust",
    "research/checks/round-18-second-program",
    "research/checks/round-19-second-program",
    "research/checks/round-20-second-program",
]


@dataclass(frozen=True)
class ReproRow:
    """One parsed Markdown table row from {#tbl-repro-rounds}."""

    artifact: str
    folder: str
    program: str
    command: str
    expected: str


def sha256_prefix(path: Path, length: int = 12) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:length]


def sha256_full(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _strip_backticks(cell: str) -> str:
    text = cell.strip()
    if text.startswith("`") and text.endswith("`") and text.count("`") == 2:
        return text[1:-1]
    return text


def parse_repro_table(qmd_text: str) -> tuple[list[str], list[ReproRow]]:
    """Extract the header and rows of {#tbl-repro-rounds} from paper/paper.qmd."""
    lines = qmd_text.splitlines()
    caption_idx = next(
        (i for i, line in enumerate(lines) if "{#tbl-repro-rounds" in line),
        None,
    )
    if caption_idx is None:
        raise ValueError("Missing {#tbl-repro-rounds} caption in paper/paper.qmd")

    # Walk backward from caption to collect the contiguous Markdown pipe table.
    end_idx = caption_idx - 1
    while end_idx >= 0 and not lines[end_idx].strip():
        end_idx -= 1
    table_lines: list[str] = []
    cur = end_idx
    while cur >= 0 and lines[cur].lstrip().startswith("|"):
        table_lines.append(lines[cur].strip())
        cur -= 1
    table_lines.reverse()
    if len(table_lines) < 3:
        raise ValueError("Malformed or empty {#tbl-repro-rounds} Markdown table")

    def split_cells(raw: str) -> list[str]:
        return [part.strip() for part in raw.strip("|").split("|")]

    headers = split_cells(table_lines[0])
    rows: list[ReproRow] = []
    for raw in table_lines[2:]:
        cells = split_cells(raw)
        if len(cells) != 5:
            raise ValueError(f"Expected 5 columns in row, got {len(cells)}: {raw!r}")
        rows.append(
            ReproRow(
                artifact=cells[0],
                folder=_strip_backticks(cells[1]),
                program=cells[2],
                command=_strip_backticks(cells[3]),
                expected=cells[4],
            )
        )
    return headers, rows


def load_provenance_counts(repo_root: Path) -> tuple[int, Counter[str]]:
    prov_path = repo_root / "research" / "provenance.csv"
    with prov_path.open(encoding="utf-8", newline="") as handle:
        entries = list(csv.DictReader(handle))
    by_top: Counter[str] = Counter(row["file"].split("/")[0] for row in entries)
    return len(entries), by_top


def validate_repro_rows(rows: list[ReproRow], repo_root: Path) -> list[str]:
    """Validate folder coverage, existence on disk, SHA-256 prefixes, and counts."""
    errors: list[str] = []
    research_root = repo_root / "research"
    expected_research_dirs = {
        f"research/{entry.name}" for entry in research_root.iterdir() if entry.is_dir()
    }
    required_folders = expected_research_dirs | {
        "research/provenance.csv",
        "supplementary",
        "programs/rust",
    }

    seen_folders = {row.folder for row in rows}
    missing_required = sorted(required_folders - seen_folders)
    if missing_required:
        errors.append(
            f"Missing required folder row(s) in tbl-repro-rounds: {', '.join(missing_required)}"
        )

    total_prov, prov_by_top = load_provenance_counts(repo_root)
    prov_sha12 = sha256_prefix(repo_root / "research" / "provenance.csv")
    supp_manifest_path = repo_root / "supplementary" / "supplementary-manifest.json"
    supp_manifest = json.loads(supp_manifest_path.read_text(encoding="utf-8"))
    supp_manifest_sha12 = sha256_prefix(supp_manifest_path)
    supp_xlsx_sha12 = supp_manifest["artifacts"]["model-outcomes-overview.xlsx"][
        "sha256"
    ][:12]
    supp_master_rows = int(supp_manifest["sheet_row_counts"]["02_All_Models_Master"])

    for row in rows:
        target = repo_root / row.folder
        if not target.exists():
            errors.append(f"Row {row.artifact!r}: folder {row.folder!r} does not exist")
            continue

        hex12_tokens = re.findall(r"`([0-9a-f]{12})`", row.expected)
        if not hex12_tokens:
            errors.append(
                f"Row {row.artifact!r} ({row.folder}): missing 12-hex SHA-256 prefix in {row.expected!r}"
            )
            continue

        if row.folder == "research/provenance.csv":
            if hex12_tokens[0] != prov_sha12:
                errors.append(
                    f"Row {row.artifact!r}: provenance.csv digest {hex12_tokens[0]} != {prov_sha12}"
                )
            if f"{total_prov} files" not in row.expected:
                errors.append(
                    f"Row {row.artifact!r}: expected '{total_prov} files' in {row.expected!r}"
                )
            if "32 plans" not in row.expected:
                errors.append(
                    f"Row {row.artifact!r}: expected '32 plans' in {row.expected!r}"
                )
        elif row.folder == "supplementary":
            if supp_manifest_sha12 not in hex12_tokens:
                errors.append(
                    f"Row {row.artifact!r}: supplementary-manifest.json digest "
                    f"{supp_manifest_sha12} missing from {hex12_tokens}"
                )
            if supp_xlsx_sha12 not in hex12_tokens:
                errors.append(
                    f"Row {row.artifact!r}: workbook digest {supp_xlsx_sha12} missing from {hex12_tokens}"
                )
            if f"{supp_master_rows:,} rows" not in row.expected:
                errors.append(
                    f"Row {row.artifact!r}: expected '{supp_master_rows:,} rows' in {row.expected!r}"
                )
        elif row.folder == "programs/rust":
            seal_gate_text = (
                repo_root
                / "programs"
                / "rust"
                / "powsec-cli"
                / "tests"
                / "release_seal_gate.rs"
            ).read_text(encoding="utf-8")
            for digest in hex12_tokens:
                if digest not in seal_gate_text:
                    errors.append(
                        f"Row {row.artifact!r}: backtest digest {digest} not found in release_seal_gate.rs"
                    )
            if len(hex12_tokens) < 4:
                errors.append(
                    f"Row {row.artifact!r}: expected 3 report seals plus v2.1.0 manifest prefix, got {hex12_tokens}"
                )
        elif row.folder.startswith("research/"):
            subdir = row.folder.split("/", 1)[1]
            expected_count = prov_by_top[subdir]
            if f"{expected_count} files" not in row.expected:
                errors.append(
                    f"Row {row.artifact!r} ({row.folder}): expected '{expected_count} files' in {row.expected!r}"
                )
            hashes_file = target / "HASHES.txt"
            plan_file = target / "PLAN.txt"
            if hashes_file.exists():
                actual_sha12 = sha256_prefix(hashes_file)
                source_label = "HASHES.txt"
            elif plan_file.exists():
                actual_sha12 = sha256_prefix(plan_file)
                source_label = "PLAN.txt"
            else:
                actual_sha12 = prov_sha12
                source_label = "provenance.csv"
            if hex12_tokens[0] != actual_sha12:
                errors.append(
                    f"Row {row.artifact!r} ({row.folder}): {source_label} digest "
                    f"{hex12_tokens[0]} != {actual_sha12}"
                )

    return errors


def test_repro_table_is_referenced_and_valid():
    qmd_text = PAPER_QMD.read_text(encoding="utf-8")
    _, found, repro_section = qmd_text.partition("## Reproducibility {#sec-app-repro}")
    assert found, "Missing Appendix W reproducibility section"
    assert "@tbl-repro-rounds" in repro_section, (
        "Appendix W prose must explicitly cite @tbl-repro-rounds"
    )

    headers, rows = parse_repro_table(qmd_text)
    assert headers == EXPECTED_HEADERS
    assert len(rows) >= 36

    errors = validate_repro_rows(rows, ROOT)
    assert errors == [], "\n".join(errors)


def test_repro_verification_commands_succeed():
    # 1. Verify all 852 archived research files and 32 sealed plan hashes via research/run.py verify.
    res = subprocess.run(
        [sys.executable, "-B", str(RESEARCH_DIR / "run.py"), "verify"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, (
        f"research/run.py verify failed:\n{res.stdout}\n{res.stderr}"
    )
    assert "852 files agree with provenance.csv, 32 plan hashes agree" in res.stdout

    # 2. Verify shasum -a 256 -c HASHES.txt in every round and second-program folder that carries
    #    a direct shasum manifest.
    _, rows = parse_repro_table(PAPER_QMD.read_text(encoding="utf-8"))
    table_shasum_dirs = {
        row.folder for row in rows if row.command == "shasum -a 256 -c HASHES.txt"
    }
    assert {
        "research/round-15-selfmod",
        "research/round-18-horizons",
        "research/round-19-selforg",
        "research/round-20-coupled-rust",
    }.issubset(table_shasum_dirs)

    for rel_dir in sorted(table_shasum_dirs | set(SHASUM_CHECK_DIRS)):
        folder = ROOT / rel_dir
        assert (folder / "HASHES.txt").exists(), f"Missing HASHES.txt in {rel_dir}"
        chk = subprocess.run(
            ["shasum", "-a", "256", "-c", "HASHES.txt"],
            cwd=folder,
            capture_output=True,
            text=True,
            check=False,
        )
        assert chk.returncode == 0, (
            f"shasum -a 256 -c HASHES.txt failed in {rel_dir}:\n{chk.stdout}\n{chk.stderr}"
        )

    # 3. Verify every supplementary artifact directly against supplementary-manifest.json,
    #    and run supplementary/build_supplementary.py --verify when openpyxl is installed.
    manifest = json.loads(SUPP_MANIFEST.read_text(encoding="utf-8"))
    assert manifest["empirical_stages_count"] == 23
    assert manifest["sheet_row_counts"]["02_All_Models_Master"] == 2487
    for filename, meta in manifest["artifacts"].items():
        artifact = SUPP_DIR / filename
        assert artifact.exists(), f"Missing supplementary artifact {filename}"
        assert artifact.stat().st_size == meta["bytes"]
        assert sha256_full(artifact) == meta["sha256"]

    py314 = shutil.which("python3.14")
    if py314 is not None:
        has_openpyxl = subprocess.run(
            [py314, "-B", "-c", "import openpyxl"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if has_openpyxl.returncode == 0:
            supp_res = subprocess.run(
                [py314, "-B", "build_supplementary.py", "--verify"],
                cwd=SUPP_DIR,
                capture_output=True,
                text=True,
                check=False,
            )
            assert supp_res.returncode == 0, (
                f"build_supplementary.py --verify failed:\n{supp_res.stdout}\n{supp_res.stderr}"
            )
            assert (
                "Verified 5/5 supplementary artifacts byte-for-byte" in supp_res.stdout
            )


def test_negative_missing_folder_and_corrupted_digest_are_rejected():
    _, base_rows = parse_repro_table(PAPER_QMD.read_text(encoding="utf-8"))
    assert validate_repro_rows(base_rows, ROOT) == []

    # Negative case 1: a row naming a nonexistent folder is rejected.
    with_missing = [
        *base_rows,
        ReproRow(
            artifact="Round 99",
            folder="research/round-99-nonexistent",
            program="Python 3.14",
            command="python3.14 -B research/run.py verify",
            expected="`000000000000` (`HASHES.txt`, 1 files)",
        ),
    ]
    missing_errors = validate_repro_rows(with_missing, ROOT)
    assert any(
        "does not exist" in err and "round-99-nonexistent" in err
        for err in missing_errors
    )

    # Negative case 2: a corrupted SHA-256 prefix in a round row is rejected.
    corrupted_rows = [
        ReproRow(
            artifact=row.artifact,
            folder=row.folder,
            program=row.program,
            command=row.command,
            expected=row.expected.replace("e8ae85ad7c5a", "deadbeef0000"),
        )
        if row.folder == "research/round-20-coupled-rust"
        else row
        for row in base_rows
    ]
    digest_errors = validate_repro_rows(corrupted_rows, ROOT)
    assert any(
        "round-20-coupled-rust" in err and "deadbeef0000" in err
        for err in digest_errors
    )

    # Negative case 3: a wrong file count in provenance.csv is rejected.
    wrong_count_rows = [
        ReproRow(
            artifact=row.artifact,
            folder=row.folder,
            program=row.program,
            command=row.command,
            expected=row.expected.replace("852 files", "851 files"),
        )
        if row.folder == "research/provenance.csv"
        else row
        for row in base_rows
    ]
    count_errors = validate_repro_rows(wrong_count_rows, ROOT)
    assert any("852 files" in err for err in count_errors)

    # Negative case 4: dropping a required round folder (e.g. Round 20) is rejected.
    dropped_round20 = [
        row for row in base_rows if row.folder != "research/round-20-coupled-rust"
    ]
    dropped_errors = validate_repro_rows(dropped_round20, ROOT)
    assert any(
        "Missing required folder" in err and "round-20-coupled-rust" in err
        for err in dropped_errors
    )


@pytest.mark.parametrize(
    "bad_table",
    [
        "no caption here",
        ": caption without pipe table {#tbl-repro-rounds}\n",
    ],
)
def test_negative_malformed_table_rejected(bad_table: str):
    with pytest.raises(ValueError):
        parse_repro_table(bad_table)
