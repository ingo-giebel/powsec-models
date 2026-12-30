"""Check the typeset manuscript and both public descriptions of its edition."""

import csv
import json
import os
import re
import shutil
import subprocess
import tomllib
import unicodedata
import xml.etree.ElementTree as ET
import zlib
from datetime import date, timedelta
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "paper"
QMD = (PAPER / "paper.qmd").read_text(encoding="utf-8")
TEX = (PAPER / "paper.tex").read_text(encoding="utf-8")
PDF = PAPER / "paper.pdf"
INITIAL = "023583ce464d182b62b11c8773a2ea210cae4320"
ASSESSED = "4770f569bea2147973f49ca3c6c527e6e33a2b78"
REAUDIT_ASSESSED = "54026498d51ef05a7e14ee6c9aa47e5ab1a66334"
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


def skip_hosted(request, capsys, reason):
    message = f"SKIPPED {request.node.name}: {reason}"
    with capsys.disabled():
        print(message)
    pytest.skip(message)


def require_poppler(tool, request, capsys):
    if shutil.which(tool) is None:
        if os.environ.get("GITHUB_ACTIONS") == "true":
            skip_hosted(request, capsys, f"{tool} unavailable on hosted runner")
        pytest.fail(f"{tool} (poppler) is required locally for PDF layout checks")


@cache
def extract_pdf_text():
    return subprocess.check_output(["pdftotext", "-layout", PDF, "-"], encoding="utf-8")


@pytest.fixture
def pdf_text(request, capsys):
    require_poppler("pdftotext", request, capsys)
    return extract_pdf_text()


def assert_pdf_text(text):
    assert text.strip(), "No PDF text extracted"
    for command in RAW_COMMANDS:
        assert command not in text, f"Literal LaTeX in PDF: {command}"


def test_pdf_math_and_spelling(pdf_text):
    assert_pdf_text(pdf_text)


def test_math_and_spelling():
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
    # Keep definitions from captions, but count references only in body text.
    prose = re.sub(r"!\[.*?\]\([^)]*\)(?:\{[^}]*\})?", "", prose, flags=re.DOTALL)
    prose = re.sub(r"^: .*", "", prose, flags=re.MULTILINE)
    prose = re.sub(
        r"\\caption(?:of\{(?:figure|table)\})?(?:\[[^]]*\])?\{(?:[^{}]|\{[^{}]*\})*\}",
        "",
        prose,
    )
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


def test_assessed_caption_only_storm_reference_is_rejected():
    old = subprocess.check_output(
        ["git", "show", f"{ASSESSED}:paper/paper.qmd"], cwd=ROOT, encoding="utf-8"
    )
    with pytest.raises(AssertionError, match=r"Uncited floats: \['tbl-storm'\]"):
        assert_float_references(old)


def test_captions_cannot_cite_one_another():
    source = r"""![See @tbl-a](a.pdf){#fig-a}
: See @fig-b {#tbl-a}
\caption{See \ref{fig-a}}\label{fig-b}"""
    with pytest.raises(AssertionError, match="'fig-a', 'fig-b', 'tbl-a'"):
        assert_float_references(source)


def assert_glossary_index(xml, terms):
    # The CSV sort key, where supplied, is the heading in Appendix B.
    headings = {heading + ".": entry for entry, heading in terms.items()}
    glossary, index = {}, {}
    section = current = None
    pending = ""
    for page in ET.fromstring(xml).findall("page"):
        number = int(page.get("number"))
        # Poppler emits the columns in reading order. An entry can wrap to the
        # next line and its bold page can even be in the next column.
        for node in page.findall("text"):
            text = unicodedata.normalize("NFKC", "".join(node.itertext())).strip()
            if node.find("b") is not None:  # Skip linked TOC headings.
                if text == "Terms from A to Z":
                    section = "glossary"
                elif section == "glossary" and text == "C":
                    section = None
                elif text == "Index":
                    section = "index"
                elif section == "glossary" and text in headings:
                    entry = headings[text]
                    assert entry not in glossary, entry
                    glossary[entry] = number
            if section != "index":
                continue
            if text.isdecimal() and node.find(".//b") is not None:
                assert current, f"Unassigned bold page {text}"
                index[current].append(int(text))
            elif text and text[0] not in ",0123456789":
                label = (pending + " " + text).strip()
                if label.endswith(",") and label[:-1] in terms:
                    current = label[:-1]
                    assert current not in index, current
                    index[current] = []
                    pending = ""
                else:
                    pending = label if any(t.startswith(label) for t in terms) else ""
    assert terms and glossary.keys() == terms.keys(), terms.keys() - glossary.keys()
    assert index.keys() == terms.keys(), terms.keys() - index.keys()
    for entry, number in glossary.items():
        assert index[entry] == [number], f"{entry}: {index[entry]} instead of {number}"


def test_bold_index_pages_match_glossary(request, capsys):
    require_poppler("pdftohtml", request, capsys)
    with (PAPER / "index-terms.csv").open(newline="", encoding="utf-8") as file:
        terms = {
            row["entry"]: row["sortkey"] or row["entry"]
            for row in csv.DictReader(file, delimiter=";")
        }
    xml = subprocess.check_output(["pdftohtml", "-xml", "-i", "-stdout", PDF])
    assert_glossary_index(xml, terms)


def test_off_by_one_bold_index_page_is_rejected():
    xml = """<pdf2xml><page number="65"><text><b>Terms from A to Z</b></text>
    <text><b>Monte Carlo simulation.</b></text></page><page number="180">
    <text><b>Index</b></text><text>Monte Carlo simulation,</text>
    <text><a>65</a></text><text><a><b>64</b></a></text></page></pdf2xml>"""
    term = "Monte Carlo simulation"
    with pytest.raises(
        AssertionError, match=r"Monte Carlo simulation: \[64\] instead of 65"
    ):
        assert_glossary_index(xml, {term: term})


def test_plate_breaks_and_table_columns(pdf_text):
    pages = pdf_text.rstrip("\f").split("\f")
    metadata = json.loads((PAPER / ".zenodo.json").read_text(encoding="utf-8"))
    first = unicodedata.normalize("NFKC", pages[0]).replace("-\n", "-")
    title, separator, keywords = " ".join(first.split()).partition("Keywords")
    assert metadata["title"] in title and "Abstract" in title and "Figure 1:" in title
    assert separator and len(metadata["keywords"]) == 16
    assert [word.strip() for word in keywords.split("•")] == metadata["keywords"]
    assert "??" not in pdf_text, "Unresolved PDF reference"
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


def test_paper_overfull_boxes(request, capsys):
    if os.environ.get("GITHUB_ACTIONS") == "true":
        skip_hosted(request, capsys, "local XeLaTeX check")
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


def test_pdfinfo_page_count(edition_counts, request, capsys):
    require_poppler("pdfinfo", request, capsys)
    info = subprocess.check_output(["pdfinfo", PDF], encoding="utf-8")
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.MULTILINE)[1])
    assert edition_counts["-page working paper"] == pages


def test_pdf_text_page_and_figure_counts(edition_counts, pdf_text):
    assert edition_counts["-page working paper"] == len(pdf_text.rstrip().split("\f"))
    assert edition_counts[" embedded plates"] == len(
        re.findall(r"^ *Figure \d+:", pdf_text, re.MULTILINE)
    )


@pytest.fixture(scope="module")
def edition_counts():
    pages = _pdf_page_count_pure_python(PDF)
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


def test_m5_showcase_counts():
    with (ROOT / "supplementary/all-models-master.csv").open(
        newline="", encoding="utf-8"
    ) as file:
        tests = [
            row
            for row in csv.DictReader(file)
            if row["role_or_kind"] == "primary_test"
            and "S18" <= row["stage_id"] <= "S23"
        ]
    # Round 20 names the same model once per random seed.
    models = {row["model_name"].partition("(seed=")[0] for row in tests}
    # The plan records lack a pre-run hash date for Rounds 18 and 20.
    counts = {
        " planned tests of": len(tests),
        " models.": len(models),
        " passed.": sum(row["verdict"] == "PASSED" for row in tests),
        f" of the {len(tests)} tests used the same Bitcoin prices": sum(
            row["asset_universe"].startswith(("Bitcoin", "BTC /"))
            and row["evaluation_period"] == "2020–2026"
            for row in tests
        ),
        f" of the {len(tests)} tests, we have no record": sum(
            row["stage_id"] in {"S21", "S23"} for row in tests
        ),
    }
    page = (ROOT / "docs/showcase/M5.html").read_text(encoding="utf-8")
    assert_public_counts(page.partition("<main>")[2], counts)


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


def workspace_version():
    cargo = tomllib.loads((ROOT / "programs/rust/Cargo.toml").read_text())
    return cargo["workspace"]["package"]["version"]


def assert_root_inventory(readme):
    table = readme.split("**Table 1.**", 1)[1].split("\n## ", 1)[0]
    rows = re.findall(r"^\| \[([^]]+)\]\(([^)]+)\) \| (.+) \|$", table, re.MULTILINE)
    expected = sorted(
        path.name
        for path in ROOT.iterdir()
        if not path.name.startswith(".") and path.name != "secrets-config.json"
    )
    assert sorted(target.split("/")[0] for _, target, _ in rows) == expected
    for label, target, description in rows:
        name = target.split("/")[0]
        assert label in (name, name.removesuffix(".md")) and (ROOT / target).is_file()
        if name == "paper":
            version = workspace_version()
            tag = "v" + version.partition("-")[0]
            editions = set(re.findall(r"\bv?\d+\.\d+\.\d+(?:-[\w.-]+)?", description))
            assert target == "paper/README.md" and editions == {version, tag}, (
                f"paper edition: expected {version} and {tag}, got {editions}"
            )


def test_readme_root_inventory():
    assert_root_inventory((ROOT / "README.md").read_text(encoding="utf-8"))


def test_stale_paper_row_is_rejected():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    version = workspace_version()
    for stale in ("v2.1.0", version.partition("-")[0] + "-alpha.1"):
        if stale != version:
            with pytest.raises(AssertionError, match="paper edition"):
                assert_root_inventory(readme.replace(f"`{version}`", f"`{stale}`"))


@pytest.fixture(scope="module")
def status_counts(edition_counts):
    bib = (PAPER / "references.bib").read_text(encoding="utf-8")
    entries = set(re.findall(r"^@\w+\{([^,]+),", bib, re.MULTILINE))
    cited = set(re.findall(r"\\bibitem\[\\citeproctext\]\{ref-([^}]+)\}", TEX))
    assert entries and entries == cited
    return {
        unit: edition_counts[unit]
        for unit in (
            "-page working paper",
            " governed vector figure pairs",
            " provenance files",
            " model evaluations",
        )
    } | {
        " BibTeX entries": len(entries),
        " cited": len(cited),
        " accepted index marks": TEX.count(r"\index{"),
    }


def assert_current_milestone(status, counts, round14):
    status = status.replace("`", "")
    current = status.split("### 1.2 Current milestone")[1].split("### 1.3")[0]
    row = next(line for line in status.splitlines() if line.startswith("| M5 "))
    assert_public_counts(current, counts)
    assert_public_counts(row, counts)
    assert (
        f"{counts['-page working paper']}-page working paper"
        in status.split("## 2. Next steps")[1]
    )
    version = re.search(
        r'^version: "([^"]+)"', (PAPER / "README.md").read_text(), re.MULTILINE
    )[1]
    assert f"paper/README.md) {version}" in current and version in row
    for metric in ("Rust tests", "Python tests", "live tests"):
        result = re.search(r"(\d+)/\1 " + metric, current)
        assert result and result[0] in row, metric
    issues = (ROOT / "research/KNOWN-ISSUES.md").read_text(encoding="utf-8")
    last = max(map(int, re.findall(r"^\| (\d+) \|", issues, re.MULTILINE)))
    assert re.findall(r"KNOWN-ISSUES.md entries 1–(\d+)", current) == [str(last)]
    track = current.split("Track M5.2")[1].split("\n-")[0]
    for result in (
        "95.3% in baseline-1024 and miner-only-1024",
        "25.0% in etf-only-1024",
        "21.9% in both-1024 and both-10000",
        "May 30, 2026",
        "16–17 days earlier",
        "May 13–14",
        "20 days earlier on May 10",
        "6 days later on June 5",
        "3/15 benchmark rows",
        "4/15 for miner-only-1024",
    ):
        assert result in track, result
    for text in (track, round14.replace("`", "")):
        assert "etf_cumulative_btc (1.399x" in text
        assert not any(
            stale in text
            for stale in ("92.2%", "15.6%", "1.400x", "16–20 days earlier")
        )


STATUS = (ROOT / "docs/PROJECT-STATUS.md").read_text(encoding="utf-8")
ROUND14 = (ROOT / "research/round-14-simrepair/README.md").read_text(encoding="utf-8")


def test_current_milestone(status_counts):
    assert_current_milestone(STATUS, status_counts, ROUND14)


@pytest.mark.parametrize("delta", [-1, 1])
def test_status_off_by_one_is_rejected(status_counts, delta):
    for unit, count in status_counts.items():
        for section in ("### 1.2 Current milestone", "| M5 "):
            prefix, rest = STATUS.replace("`", "").split(section, 1)
            changed = rest.replace(f"{count:,}{unit}", f"{count + delta:,}{unit}", 1)
            with pytest.raises(AssertionError, match=re.escape(unit)):
                assert_current_milestone(
                    prefix + section + changed, status_counts, ROUND14
                )


def _latest_known_issue() -> int:
    issues = (ROOT / "research/KNOWN-ISSUES.md").read_text(encoding="utf-8")
    return max(map(int, re.findall(r"^\| (\d+) \|", issues, re.MULTILINE)))


@pytest.mark.parametrize(
    "right,wrong",
    [
        ("95.3%", "92.2%"),
        ("21.9%", "15.6%"),
        ("1.399x", "1.400x"),
        (f"1–{_latest_known_issue()}", f"1–{_latest_known_issue() - 1}"),
    ],
)
def test_superseded_status_is_rejected(status_counts, right, wrong):
    changed = STATUS.replace("`", "").replace(right, wrong)
    with pytest.raises(AssertionError):
        assert_current_milestone(changed, status_counts, ROUND14)


def test_superseded_round14_ratio_is_rejected(status_counts):
    with pytest.raises(AssertionError):
        assert_current_milestone(
            STATUS, status_counts, ROUND14.replace("1.399x", "1.400x")
        )


@pytest.mark.parametrize("base", [INITIAL, ASSESSED, REAUDIT_ASSESSED])
def test_changed_directories_have_changelog_entries(base):
    # Include tracked edits when running the lane before the package commit.
    paths = subprocess.check_output(
        ["git", "diff", "--name-only", "-z", base], cwd=ROOT, encoding="utf-8"
    )
    changed = {ROOT / path for path in paths.split("\0") if path}
    for path in changed:
        if path.name == "CHANGELOG.md" or path.is_relative_to(ROOT / "reviews"):
            continue
        owner = path.parent
        while owner != ROOT and not (owner / "CHANGELOG.md").is_file():
            owner = owner.parent
        assert owner / "CHANGELOG.md" in changed, (
            f"No changelog for {path.relative_to(ROOT)} since {base}"
        )


def test_known_issues_growth_is_accepted_when_status_matches(
    status_counts, tmp_path, monkeypatch
):
    last = _latest_known_issue()
    issues_text = (ROOT / "research/KNOWN-ISSUES.md").read_text(encoding="utf-8")
    (tmp_path / "research").mkdir()
    (tmp_path / "research/KNOWN-ISSUES.md").write_text(
        f"{issues_text.rstrip()}\n| {last + 1} | Synthetic follow-up entry |\n",
        encoding="utf-8",
    )
    monkeypatch.setitem(globals(), "ROOT", tmp_path)
    updated_status = STATUS.replace(f"`1`–`{last}`", f"`1`–`{last + 1}`")
    assert updated_status != STATUS
    assert_current_milestone(updated_status, status_counts, ROUND14)
    with pytest.raises(AssertionError):
        assert_current_milestone(STATUS, status_counts, ROUND14)


def assert_edition_date_synchronized(
    qmd_text: str,
    zenodo_text: str,
    status_text: str,
    paper_readme_text: str,
    paper_changelog_text: str,
    tex_text: str,
) -> None:
    # Only entries that rebuild the PDF set the edition date.
    changelog_dates = [
        match[1]
        for block in re.split(r"^(?=## CHG-)", paper_changelog_text, flags=re.MULTILINE)
        if '- "paper/paper.pdf"' in block
        and (match := re.search(r'^date: "(\d{4}-\d{2}-\d{2})"', block, re.MULTILINE))
    ]
    assert changelog_dates, "Missing PDF change date in paper/CHANGELOG.md"
    newest = max(changelog_dates)

    qmd_match = re.search(r'^date: "(\d{4}-\d{2}-\d{2})"$', qmd_text, re.MULTILINE)
    assert qmd_match is not None, "Missing frontmatter date in paper/paper.qmd"
    zenodo_date = json.loads(zenodo_text)["publication_date"]
    status_match = re.search(
        r"\*\*Current edition \([^)]+\)\.\*\*[^\n]*?dated `(\d{4}-\d{2}-\d{2})`",
        status_text,
    )
    assert status_match is not None, (
        "Missing Current edition date in docs/PROJECT-STATUS.md"
    )
    readme_match = re.search(
        r"of the `(\d{4}-\d{2}-\d{2})` `\d+`-page `paper\.pdf`",
        paper_readme_text,
    )
    assert readme_match is not None, "Missing edition date in paper/README.md"

    tex_match = re.search(
        r"^\\date\{(\d{4}-\d{2}-\d{2})\}$",
        tex_text,
        re.MULTILINE,
    )
    assert tex_match is not None, "Missing date in paper/paper.tex"

    found = {
        "paper/paper.qmd": qmd_match[1],
        "paper/.zenodo.json": zenodo_date,
        "docs/PROJECT-STATUS.md": status_match[1],
        "paper/README.md": readme_match[1],
        "paper/paper.tex": tex_match[1],
    }
    for surface, date_val in found.items():
        assert date_val == newest, (
            f"{surface} has edition date {date_val}, expected newest paper/CHANGELOG.md date {newest}"
        )


def test_edition_date_matches_newest_paper_changelog_entry():
    zenodo_text = (PAPER / ".zenodo.json").read_text(encoding="utf-8")
    paper_readme_text = (PAPER / "README.md").read_text(encoding="utf-8")
    paper_changelog_text = (PAPER / "CHANGELOG.md").read_text(encoding="utf-8")
    texts = (QMD, zenodo_text, STATUS, paper_readme_text)
    assert_edition_date_synchronized(*texts, paper_changelog_text, TEX)

    current = json.loads(zenodo_text)["publication_date"]
    later = (date.fromisoformat(current) + timedelta(days=1)).isoformat()
    change_id = f"CHG-{later.replace('-', '')}-001"
    readme_change = (
        f'## {change_id}\n\n```yaml\nid: "{change_id}"\ndate: "{later}"\n'
        'scope:\n  - "paper/README.md"\n```\n\n'
    )
    assert_edition_date_synchronized(*texts, readme_change + paper_changelog_text, TEX)
    pdf_change = readme_change.replace("paper/README.md", "paper/paper.pdf")
    updated = [text.replace(current, later) for text in texts]
    with pytest.raises(AssertionError, match=r"paper/paper\.tex has edition date"):
        assert_edition_date_synchronized(
            *updated, pdf_change + paper_changelog_text, TEX
        )

    for idx, stale in enumerate(("2026-12-27",)):
        with pytest.raises(AssertionError, match="expected newest paper/CHANGELOG.md"):
            assert_edition_date_synchronized(
                re.sub(
                    r'^date: "\d{4}-\d{2}-\d{2}"$',
                    f'date: "{stale}"',
                    QMD,
                    count=1,
                    flags=re.MULTILINE,
                ),
                zenodo_text,
                STATUS,
                paper_readme_text,
                paper_changelog_text,
                TEX,
            )
        with pytest.raises(AssertionError, match="expected newest paper/CHANGELOG.md"):
            assert_edition_date_synchronized(
                QMD,
                re.sub(
                    r'"publication_date": "\d{4}-\d{2}-\d{2}"',
                    f'"publication_date": "{stale}"',
                    zenodo_text,
                    count=1,
                ),
                STATUS,
                paper_readme_text,
                paper_changelog_text,
                TEX,
            )
        with pytest.raises(AssertionError, match="expected newest paper/CHANGELOG.md"):
            assert_edition_date_synchronized(
                QMD,
                zenodo_text,
                re.sub(
                    r"(dated `)\d{4}-\d{2}-\d{2}(`)",
                    rf"\g<1>{stale}\2",
                    STATUS,
                    count=1,
                ),
                paper_readme_text,
                paper_changelog_text,
                TEX,
            )

    def git_file(rev: str, rel: str) -> str:
        return subprocess.check_output(
            ["git", "show", f"{rev}:{rel}"], cwd=ROOT, encoding="utf-8"
        )

    with pytest.raises(AssertionError, match="expected newest paper/CHANGELOG.md"):
        assert_edition_date_synchronized(
            git_file(REAUDIT_ASSESSED, "paper/paper.qmd"),
            git_file(REAUDIT_ASSESSED, "paper/.zenodo.json"),
            git_file(REAUDIT_ASSESSED, "docs/PROJECT-STATUS.md"),
            git_file(REAUDIT_ASSESSED, "paper/README.md"),
            git_file(REAUDIT_ASSESSED, "paper/CHANGELOG.md"),
            git_file(REAUDIT_ASSESSED, "paper/paper.tex"),
        )


def _table_cells(line):
    # Escapes apply even inside code spans. A doubled backslash escapes itself.
    line = re.sub(r"\\[\\|]", "X", line.strip())
    return [
        cell.strip() for cell in line.removeprefix("|").removesuffix("|").split("|")
    ]


def test_tracked_markdown_table_widths():
    assert len(_table_cells(r"| 135 | `a\|b` | effect |")) == 3
    assert len(_table_cells(r"a\\|b")) == 2
    paths = (
        subprocess.run(
            ["git", "ls-files", "-z", "--", "*.md"],
            cwd=ROOT,
            check=True,
            capture_output=True,
        )
        .stdout.decode()
        .split("\0")
    )
    errors = []
    for name in filter(None, paths):
        width, previous, fence = None, None, None
        for number, line in enumerate(
            (ROOT / name).read_text(encoding="utf-8").splitlines(), 1
        ):
            if fence:
                if line.strip().startswith(fence):
                    fence = None
                continue
            if marker := re.match(r"^\s*(`{3,}|~{3,})", line):
                fence = marker[1]
            if fence or "|" not in line:
                width, previous = None, None
                continue
            cells = _table_cells(line)
            if previous and all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                width = previous
            if width and len(cells) != width:
                errors.append(f"{name}:{number}: expected {width}, got {len(cells)}")
            previous = len(cells)
    assert not errors, "\n".join(errors)
