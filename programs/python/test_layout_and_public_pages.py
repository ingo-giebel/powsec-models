"""Check the typeset manuscript and both public descriptions of its edition."""

import csv
import json
import os
import re
import shutil
import subprocess
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "paper"
QMD = (PAPER / "paper.qmd").read_text(encoding="utf-8")
TEX = (PAPER / "paper.tex").read_text(encoding="utf-8")
PDF = PAPER / "paper.pdf"
PUBLIC_PAGES = ("README.md", "VISION.html")
RAW_COMMANDS = (r"\to", r"\times", r"\text{", r"\le", r"\ge", r"\pm", r"\frac{")
CODE_SPAN = re.compile(r"(?<!`)(`+)([^`\n]+)\1(?!`)")


def _pdf_page_count_pure_python(pdf_path: Path) -> int:
    pdf_bytes = pdf_path.read_bytes()
    counts = [
        int(m)
        for m in re.findall(
            rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", pdf_bytes, re.DOTALL
        )
    ]
    for m in re.finditer(
        rb"<<(.*?)>>\s*stream\r?\n(.*?)\r?\nendstream", pdf_bytes, re.DOTALL
    ):
        hdr, body = m.group(1), m.group(2)
        if b"/ObjStm" in hdr:
            try:
                dec = zlib.decompress(body)
                counts.extend(
                    int(x)
                    for x in re.findall(
                        rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", dec, re.DOTALL
                    )
                )
            except zlib.error:
                pass
    assert counts, "Could not parse /Pages /Count from paper.pdf"
    return max(counts)


@pytest.fixture(scope="module")
def pdf_text():
    if shutil.which("pdftotext") is None:
        if os.environ.get("GITHUB_ACTIONS") == "true":
            return None
        pytest.fail("pdftotext (poppler) is required locally for PDF layout checks")
    return subprocess.check_output(["pdftotext", "-layout", PDF, "-"], encoding="utf-8")


def assert_pdf_text(text):
    assert text.strip(), "No PDF text extracted"
    for command in RAW_COMMANDS:
        assert command not in text, f"Literal LaTeX in PDF: {command}"


def test_math_and_spelling(pdf_text):
    if pdf_text is not None:
        assert_pdf_text(pdf_text)
    for tt_body in re.findall(r"\\texttt\{([^{}]*)\}", TEX):
        for command in RAW_COMMANDS:
            assert command not in tt_body, (
                f"Literal LaTeX in paper.tex \\texttt: {tt_body}"
            )
    for _, span in CODE_SPAN.findall(QMD):
        assert not re.search(r"\\[A-Za-z]+", span), span
    assert not re.search(r"\bafterwards\b", QMD, re.IGNORECASE)


@pytest.mark.parametrize("command", RAW_COMMANDS)
def test_literal_commands_are_rejected(command):
    with pytest.raises(AssertionError, match="Literal LaTeX"):
        assert_pdf_text(f"4 {command} 24")


def assert_float_references(source):
    # The title-page figure uses LaTeX; the rest use Quarto identifiers.
    prose = CODE_SPAN.sub("", source)
    label = r"((?:tbl|fig)-[\w-]+)"
    defined = set(re.findall(r"(?:\{#|\\label\{)" + label, prose))
    cited = set(re.findall(r"(?:@|\\ref\{)" + label, prose))
    for first, last in re.findall(r"@fig-atlas-(\d+)–@fig-atlas-(\d+)", prose):
        cited.update(f"fig-atlas-{i}" for i in range(int(first), int(last) + 1))
    assert defined, "No float definitions found"
    assert not (defined - cited), f"Uncited floats: {sorted(defined - cited)}"


def test_all_floats_cited():
    assert_float_references(QMD)


@pytest.mark.parametrize("label", ["tbl-ews", "fig-designs"])
def test_uncited_float_is_rejected(label):
    # Neither a longer identifier nor an inline code example is a citation.
    source = f"{{#{label}}} See @{label}-short or `@{label}`."
    with pytest.raises(AssertionError, match=f"Uncited floats: .*{label}"):
        assert_float_references(source)


def test_plate_breaks_and_table_columns(pdf_text):
    if pdf_text is None:
        pytest.skip(
            "poppler pdftotext unavailable on hosted runner; QMD/TEX checks ran"
        )
    pages = pdf_text.rstrip("\f").split("\f")
    assert "Keywords" in pages[0], "Keywords spilled off Page 1"
    assert "Contents" in pages[1], "Table of Contents must begin on Page 2"
    for idx, page in enumerate(pages, start=1):
        non_empty = [line for line in page.splitlines() if line.strip()]
        assert len(non_empty) > 6, f"Nearly empty page {idx} ({len(non_empty)} lines)"

    for heading in (r"^[A-Z] +Neural network field guide *$", r"FIELD GUIDE / NN-01\b"):
        start = next(
            i for i, page in enumerate(pages) if re.search(heading, page, re.MULTILINE)
        )
        body = [line for line in pages[start - 1].splitlines() if line.strip()][1:-1]
        assert len(body) > 6, f"Nearly empty page {start} before {heading}"

    expected = re.findall(r"\| `(\d+ / \d+ / \d+)` \|$", QMD, re.MULTILINE)
    diagnostic = next(page for page in pages if "W / T / L" in page)
    assert (
        expected
        and re.findall(r"(\d+ / \d+ / \d+) *$", diagnostic, re.MULTILINE) == expected
    )
    # The epoch identifier breaks at an underscore, clear of the n = 1 column.
    assert re.search(
        r"^ *first_epoch_ {2,}1 +.*\n *duration_seconds +\(s\)", pdf_text, re.MULTILINE
    )


def assert_overfull_log(log_text, max_pt=20.0):
    assert log_text and re.search(
        r"^(?:Output written on|No pages of output|Transcript written on)",
        log_text,
        re.MULTILINE,
    ), "Missing or incomplete TeX log"
    overflows = re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide", log_text)
    assert max(map(float, overflows), default=0.0) <= max_pt


@pytest.mark.skipif(
    os.environ.get("GITHUB_ACTIONS") == "true", reason="Local XeLaTeX check"
)
def test_paper_overfull_boxes():
    assert shutil.which("xelatex") is not None, "XeLaTeX is required locally"
    with TemporaryDirectory() as output:
        subprocess.run(
            [
                "xelatex",
                "-interaction=nonstopmode",
                "-no-pdf",
                f"-output-directory={output}",
                "paper.tex",
            ],
            cwd=PAPER,
            check=True,
        )
        log = Path(output) / "paper.log"
        assert log.is_file()
        assert_overfull_log(log.read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    "log",
    [
        None,
        "",
        "This is XeTeX",
        r"Overfull \hbox (25.0pt too wide) in paragraph at lines 100--105"
        + "\nOutput written on paper.xdv",
    ],
)
def test_missing_or_overfull_log_is_rejected(log):
    with pytest.raises(AssertionError):
        assert_overfull_log(log)


@pytest.fixture(scope="module")
def edition_counts(pdf_text):
    pages = _pdf_page_count_pure_python(PDF)
    if shutil.which("pdfinfo") is not None:
        info = subprocess.check_output(["pdfinfo", PDF], encoding="utf-8")
        assert pages == int(re.search(r"^Pages:\s+(\d+)", info, re.MULTILINE)[1])
    if pdf_text is not None:
        assert pages == len(pdf_text.rstrip().split("\f"))
    with (ROOT / "research/provenance.csv").open(newline="", encoding="utf-8") as file:
        provenance = [row["file"] for row in csv.DictReader(file)]

    figures = PAPER / "figures"
    atlas = json.loads((figures / "atlas-specs.json").read_text())
    assert atlas["plate_count"] == len(atlas["plates"])
    study = {p.stem for p in figures.glob("study-*.pdf")}
    cli = {p.stem for p in figures.glob("fig[1-4]-*.pdf")}
    assert study | cli == {p.stem for p in figures.glob("*.svg")}
    embedded = set(re.findall(r"figures/(study-[\w-]+)\.pdf", QMD))
    assert study - embedded == {"study-28-strategies"}
    assert embedded <= study
    if pdf_text is not None:
        assert len(embedded) == len(
            re.findall(r"^ *Figure \d+:", pdf_text, re.MULTILINE)
        )
    coupled = {p.stem for p in figures.glob("study-*-coupled-*.pdf")}
    assert coupled | {plate["file_stem"] for plate in atlas["plates"]} <= embedded

    catalog = json.loads(
        (ROOT / "supplementary/supplementary-manifest.json").read_text()
    )
    tests = catalog["primary_tests_summary"]
    without_posthoc = tests["counts_by_rule"]["excluding_posthoc_s01"]
    return {
        "-page working paper": pages,
        " embedded plates": len(embedded),
        "-plate neural network field guide": len(atlas["plates"]),
        " Round 20 coupled-network plates": len(coupled),
        " governed vector figure pairs": len(study | cli),
        " study plates": len(study),
        " archived CLI figures": len(cli),
        " provenance files": len(provenance),
        " Python scripts": sum(name.endswith(".py") for name in provenance),
        " model evaluations": catalog["sheet_row_counts"]["02_All_Models_Master"],
        " stages": catalog["empirical_stages_count"],
        " main tests": tests["primary_tests_count"],
        " passed the catalog rule": tests["passed_count"],
        " planned scorecard comparisons": tests["primary_tests_count"]
        - without_posthoc["primary_tests_count"],
    }


def assert_public_counts(text, counts):
    # Anchor each number to its unit, not to unrelated dates or version numbers.
    text = text.replace("`", "")
    for unit, count in counts.items():
        matches = re.findall(r"(?<![\d.,])([\d,]+)" + re.escape(unit), text)
        assert matches == [f"{count:,}"], f"Expected {count:,}{unit}, got {matches}"


@pytest.mark.parametrize("page", PUBLIC_PAGES)
def test_public_counts(page, edition_counts):
    assert_public_counts((ROOT / page).read_text(encoding="utf-8"), edition_counts)


@pytest.mark.parametrize("page", PUBLIC_PAGES)
@pytest.mark.parametrize("delta", [-1, 1])
def test_off_by_one_is_rejected(page, delta, edition_counts):
    text = (ROOT / page).read_text(encoding="utf-8").replace("`", "")
    assert_public_counts(text, edition_counts)
    for unit, count in edition_counts.items():
        changed = text.replace(f"{count:,}{unit}", f"{count + delta:,}{unit}", 1)
        with pytest.raises(AssertionError, match=re.escape(unit)):
            assert_public_counts(changed, edition_counts)
