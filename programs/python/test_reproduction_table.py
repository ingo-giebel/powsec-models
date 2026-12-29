"""Verify Appendix W reproducibility table coverage, digests, and commands."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import shlex
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import warnings
from collections import Counter
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PAPER_QMD = ROOT / "paper" / "paper.qmd"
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
BASE_TAG = "refs/tags/v2.1.0"
REFERENCE_TARGET = "aarch64-apple-darwin"
PYTHON_VERSION = f"{sys.version_info.major}.{sys.version_info.minor}"
VERIFY = (f"python{PYTHON_VERSION}", "-B", "research/run.py", "verify")
CATALOG = (
    "cd",
    "supplementary",
    "&&",
    VERIFY[0],
    "-B",
    "build_supplementary.py",
    "--verify",
)
SHASUM = ("shasum", "-a", "256", "-c", "HASHES.txt")
BACKTEST = (
    "powsec-cli",
    "backtest",
    "--backtest-policy",
    "configuration/backtest-policy.json",
)
REPORT_KEYS = (
    "table3_scorecard_sha256",
    "engine_ablation_sha256",
    "early_warning_sha256",
)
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


def reference_runs(repo_root: Path) -> dict[str, list[str]]:
    """Read the four ordered full digests of each Rust ReferenceRun, not a bag of prefixes."""
    source = (repo_root / SEAL_GATE_RS.relative_to(ROOT)).read_text(encoding="utf-8")
    return {
        version: [*re.findall(r'"([0-9a-f]{64})"', reports), manifest]
        for version, reports, manifest in re.findall(
            r'ReferenceRun\s*\{\s*version: "([^"]+)",\s*reports: \[([^\]]+)\],\s*manifest: "([0-9a-f]{64})",\s*\}',
            source,
        )
    }


def cli_versions(repo_root: Path) -> tuple[str, str]:
    cargo = "programs/rust/Cargo.toml"
    tagged = subprocess.check_output(
        ["git", "show", f"{BASE_TAG}:{cargo}"], cwd=repo_root, text=True
    )
    baseline = tomllib.loads(tagged)["workspace"]["package"]["version"]
    active = tomllib.loads((repo_root / cargo).read_text())["workspace"]["package"][
        "version"
    ]
    assert BASE_TAG == f"refs/tags/v{baseline}"
    return baseline, active


def stored_cli_versions(repo_root: Path) -> dict[str, str]:
    """Historical artifacts retain their producer even when the workspace changes."""
    round14 = "research/round-14-simrepair"
    round20 = "research/round-20-coupled-rust"
    manifests = list((repo_root / round14).glob("runs/*/backtest-manifest.json"))
    assert len(manifests) == 5, f"Expected five Round 14 manifests, got {manifests}"
    receipts = json.loads((repo_root / round20 / "topology20.json").read_bytes())[
        "receipts"
    ]
    assert receipts, "Missing Round 20 receipts"
    checks = re.findall(
        r"^Program for the stored independent checks: `powsec-cli` `([^`\n]+)`\.$",
        (repo_root / "research/checks/README.md").read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    assert len(checks) == 1, "Expected one independent check version"
    versions = {
        round14: {
            json.loads(path.read_bytes())["run_provenance"]["crate_version"]
            for path in manifests
        },
        round20: {receipt["crate_version"] for receipt in receipts.values()},
        "research/checks": set(checks),
    }
    for folder, found in versions.items():
        assert len(found) == 1 and all(found), (
            f"{folder}: inconsistent versions {found}"
        )
    return {folder: next(iter(found)) for folder, found in versions.items()}


@cache
def replay(
    repo_root: Path, tagged: bool, argv: tuple[str, ...]
) -> tuple[str, str, list[str]]:
    """Execute each distinct CLI invocation once, never via a shell or a published output path."""
    with tempfile.TemporaryDirectory() as temp:
        # A system temporary directory can itself be a symlink. The historical
        # CLI rejects any symlink component in its dataset path.
        scratch = Path(temp).resolve(strict=True)
        source = repo_root
        if tagged:
            # Build the actual historical parser and policy without changing the checkout.
            archive = subprocess.check_output(
                [
                    "git",
                    "archive",
                    BASE_TAG,
                    "programs/rust",
                    "configuration",
                    "data",
                    "legacy",
                ],
                cwd=repo_root,
            )
            source = scratch / "baseline"
            with tarfile.open(fileobj=io.BytesIO(archive)) as bundle:
                bundle.extractall(source, filter="data")
        output = scratch / "replay"
        args = list(argv[1:])
        if "--output-dir" in args:
            args[args.index("--output-dir") + 1] = str(output)
        proc = subprocess.run(
            [
                "cargo",
                "run",
                "--locked",
                "--quiet",
                "--release",
                "-p",
                "powsec-cli",
                "--",
                *args,
                "--repo-root",
                str(source),
            ],
            cwd=source / "programs/rust",
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode:
            return proc.stderr.strip(), "", []
        receipt = output / "backtest-manifest.json"
        if not receipt.is_file():
            return "missing backtest-manifest.json", "", []
        manifest = json.loads(receipt.read_bytes())
        assert json.loads(proc.stdout) == manifest
        provenance = manifest["run_provenance"]
        return (
            provenance["crate_version"],
            provenance["target_triple"],
            [
                *(manifest["report_seals"][key] for key in REPORT_KEYS),
                sha256_full(receipt),
            ],
        )


def validate_backtest(
    row: ReproRow,
    repo_root: Path,
    argv: tuple[str, ...],
    versions: tuple[str, str],
    runs: dict[str, list[str]],
) -> list[str]:
    errors = []
    version = next((v for v in versions if row.program == f"`powsec-cli` `{v}`"), None)
    if version is None:
        errors.append(f"invalid powsec-cli version: {row.program}")
    else:
        digests = re.findall(r"`([0-9a-f]{12})`", row.expected)
        pins = runs.get(version, [])
        if len(pins) != 4 or digests != [digest[:12] for digest in pins]:
            errors.append(f"{version}: wrong report seals or manifest: {digests}")

    # Accept only the documented read-only inputs. Send missing options and unknown
    # subcommands to the actual parser too, without allowing arbitrary flags or paths.
    valid = (
        argv[:-2] == BACKTEST
        and argv[-2] == "--output-dir"
        and re.fullmatch(r"scratch/[a-z0-9-]+", argv[-1]) is not None
    )
    bare_command = len(argv) == 2 and argv[0] == "powsec-cli" and argv[1].isalpha()
    if not valid and argv != BACKTEST and not bare_command:
        return [*errors, f"invalid backtest command: {row.command}"]
    result, target, fresh = replay(repo_root, version == versions[0] and valid, argv)
    if not target:
        errors.append(f"{row.command}: {result}")
    elif not valid or result != version:
        errors.append(f"expected powsec-cli {version}, got {result} for {row.command}")
    elif target != REFERENCE_TARGET:
        warnings.warn(
            f"SKIPPED fresh backtest report seals and manifest for {version}: "
            f"requires {REFERENCE_TARGET}, got {target}",
            stacklevel=2,
        )
    elif fresh != runs.get(version):
        errors.append(f"{version}: fresh report seals or manifest differ: {fresh}")
    return errors


def validate_commands(rows: list[ReproRow], repo_root: Path) -> list[str]:
    versions = cli_versions(repo_root)
    runs = reference_runs(repo_root)
    errors = []
    backtests = Counter(row.program for row in rows if row.folder == "programs/rust")
    if backtests != Counter(f"`powsec-cli` `{v}`" for v in versions):
        errors.append(
            f"expected one Backtest row per version {versions}, got {backtests}"
        )
    lock = (repo_root / "supplementary/requirements.lock").read_text()
    openpyxl = next(
        line.split()[0].replace("==", " ")
        for line in lock.splitlines()
        if line.startswith("openpyxl==")
    )
    python = f"Python {PYTHON_VERSION}"
    stored = stored_cli_versions(repo_root)
    for row in rows:
        try:
            argv = tuple(shlex.split(row.command))
        except ValueError as exc:
            errors.append(f"{row.artifact}: {exc}")
            continue
        if row.folder == "programs/rust":
            errors.extend(validate_backtest(row, repo_root, argv, versions, runs))
            continue
        command = VERIFY
        programs = {python, f"{python}, C", f"{python}, PyTorch"}
        if row.folder == "supplementary":
            command = CATALOG
            programs = {f"{python}, {openpyxl}"}
        elif row.folder in SHASUM_CHECK_DIRS:
            command = SHASUM
        if row.folder in stored:
            cli = f"`powsec-cli` `{stored[row.folder]}`"
            programs = {
                f"{python}, {cli}"
                if row.folder == "research/checks"
                else f"{cli}, {python}"
            }
        if row.program not in programs:
            errors.append(f"{row.artifact}: invalid program/version {row.program}")
        if argv != command:
            errors.append(f"{row.artifact}: invalid verification command {row.command}")
    return errors


def validate_repro_rows(rows: list[ReproRow], repo_root: Path) -> list[str]:
    """Validate folder coverage, existence on disk, SHA-256 prefixes, and counts."""
    errors = validate_commands(rows, repo_root)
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
            if not re.search(rf"\b{total_prov} files\b", row.expected):
                errors.append(
                    f"Row {row.artifact!r}: expected '{total_prov} files' in {row.expected!r}"
                )
            if not re.search(r"\b32 plans\b", row.expected):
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
        elif row.folder.startswith("research/"):
            subdir = row.folder.split("/", 1)[1]
            expected_count = prov_by_top[subdir]
            if not re.search(rf"\b{expected_count} files\b", row.expected):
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
    assert len(rows) >= 37

    errors = validate_repro_rows(rows, ROOT)
    assert errors == [], "\n".join(errors)


def test_stored_results_reject_release_version():
    _, rows = parse_repro_table(PAPER_QMD.read_text(encoding="utf-8"))
    for folder, version in stored_cli_versions(ROOT).items():
        row = next(row for row in rows if row.folder == folder)
        altered = replace(row, program=row.program.replace(f"`{version}`", "`2.2.0`"))
        errors = validate_commands([altered if r == row else r for r in rows], ROOT)
        assert any(f"{row.artifact}: invalid program/version" in e for e in errors)


def test_repro_verification_commands_succeed():
    _, rows = parse_repro_table(PAPER_QMD.read_text(encoding="utf-8"))
    assert not validate_commands(rows, ROOT)
    # The many archive rows share one verifier. Execute each distinct (command, cwd) once.
    commands = {tuple(shlex.split(row.command)) for row in rows}
    assert {VERIFY, SHASUM, CATALOG} <= commands
    res = subprocess.run(
        [sys.executable, *VERIFY[1:]],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "852 files agree with provenance.csv, 32 plan hashes agree" in res.stdout
    for rel_dir in SHASUM_CHECK_DIRS:
        subprocess.run(
            SHASUM, cwd=ROOT / rel_dir, capture_output=True, text=True, check=True
        )

    # Verify the workbook and run the actual catalog command with its locked dependencies.
    manifest = json.loads(SUPP_MANIFEST.read_text(encoding="utf-8"))
    assert manifest["empirical_stages_count"] == 23
    assert manifest["sheet_row_counts"]["02_All_Models_Master"] == 2487
    for filename, meta in manifest["artifacts"].items():
        artifact = SUPP_DIR / filename
        assert artifact.exists(), f"Missing supplementary artifact {filename}"
        assert artifact.stat().st_size == meta["bytes"]
        assert sha256_full(artifact) == meta["sha256"]

    result = subprocess.run(
        [
            "uv",
            "run",
            "--no-project",
            "--python",
            sys.executable,
            "--with-requirements",
            "requirements.lock",
            "python",
            *CATALOG[4:],
        ],
        cwd=SUPP_DIR,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Verified 5/5 supplementary artifacts byte-for-byte" in result.stdout


@pytest.mark.parametrize(
    ("mutation", "expected_error"),
    [
        ("4770f56", "requires `--output-dir"),
        ("nothing", "unknown subcommand"),
        ("9.9.9", "invalid powsec-cli version"),
        ("mixed", "wrong report seals"),
        ("manifest", "wrong report seals or manifest"),
        ("verify", "invalid verification command"),
    ],
)
def test_reject_invalid_replay(mutation, expected_error):
    _, rows = parse_repro_table(PAPER_QMD.read_text(encoding="utf-8"))
    row = rows[-1]
    mixed = "`a8cd8c00ce5d`, `a2d01af3656e`, `0e0e9e54b7d6` (`v2.1.0` manifest `d93d43a90491`)"
    if mutation == "4770f56":
        rows[-2:] = [
            replace(
                row,
                program="`powsec-cli` `2.1.0` / `2.2.0-alpha.1`",
                command=" ".join(BACKTEST),
                expected=mixed,
            )
        ]
    elif mutation == "nothing":
        rows[-1] = replace(row, command="powsec-cli nothing")
    elif mutation == "9.9.9":
        rows[-1] = replace(row, program="`powsec-cli` `9.9.9`")
    elif mutation == "mixed":
        rows[-1] = replace(row, expected=mixed)
    elif mutation == "manifest":
        rows[-1] = replace(
            row,
            expected=re.sub(
                r"manifest `[0-9a-f]{12}`", "manifest `deadbeef0000`", row.expected
            ),
        )
    else:
        rows[0] = replace(rows[0], command="python3.14 -B research/run.py nothing")
    errors = validate_repro_rows(rows, ROOT)
    assert any(expected_error in error for error in errors), errors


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
