"""Regression contracts for bibliography integrity and the literature register."""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re
import unicodedata
from collections import Counter

REPO = pathlib.Path(__file__).resolve().parents[2]
LIT_DIR = REPO / "literature"
PAPER_QMD = REPO / "paper" / "paper.qmd"
PAPER_BIB = REPO / "paper" / "references.bib"
PRIOR_ART = REPO / "concept" / "PRIOR-ART-EVALUATION.md"

TOPIC_RATIONALE_PREFIX = "**Topic inclusion rationale (pillar scope, not an individual claim of this source):**"
SEEDED_MARKER = "Project Scaffolder seeded this record"
BAD_FAMILY_SUFFIXES = frozenset(
    {"Jr.", "Jr", "Sr.", "Sr", "II", "III", "IV", "Ph.D.", "Dr."}
)
BAD_FAMILY_TOKENS = frozenset({"", "-", "NA", "N/A", "Unknown"})
KNOWN_PATRONYMIC_RE = re.compile(
    r"(?:ovich|evich|ovna|evna|ич|овна|евна)$", re.IGNORECASE
)
NON_LATIN_SCRIPT_RE = re.compile(r"[\u0400-\u04ff\u4e00-\u9fff]")
DOI_PUBLISHED_YEARS: dict[str, int] = {
    "10.1111/j.1540-6261.1997.tb03807.x": 1997,
    "10.1111/jofi.12727": 2018,
    "10.1016/j.cpc.2009.09.018": 2010,
    "10.1257/mac.5.3.1": 2013,
    "10.3934/jimo.2018047": 2019,
    "10.1142/s021902491850053x": 2018,
    "10.4230/lipics.aft.2025.24": 2025,
    "10.1093/rfs/hhaa040": 2021,
    "10.1093/jjfinec/nbac034": 2024,
    "10.1016/j.finmar.2012.09.001": 2013,
    "10.1109/tc.2014.2345391": 2015,
    "10.1007/s12083-015-0347-x": 2016,
    "10.1016/j.cpc.2011.12.020": 2012,
    "10.1145/3465456.3467591": 2021,
    "10.1016/j.jfs.2026.101569": 2026,
    "10.3905/jai.2025.1.239": 2025,
}
KNOWN_SWAPPED_NAMES = frozenset({("Xiong", "Huanliang")})
CORPORATE_SPLIT_RE = re.compile(
    r"bank for international|securities and exchange|federal reserve", re.IGNORECASE
)


def extract_csl_json(text: str) -> dict:
    match = re.search(r"```json\s*\n(.*?)\n```", text, re.DOTALL)
    assert match is not None, "Missing canonical CSL-JSON block"
    return json.loads(match.group(1))


def extract_contribution_base(text: str) -> str | None:
    if SEEDED_MARKER in text:
        return None
    sec4 = re.search(r"## 4\. Project use and limits\s*\n+(.*)", text, re.DOTALL)
    if sec4 is None:
        return None
    paragraphs = [p.strip() for p in sec4.group(1).strip().split("\n\n") if p.strip()]
    if len(paragraphs) < 2:
        return None
    body = paragraphs[1]
    base = re.split(
        r"\s+(?:Specific anchor note:|Pillar methodological boundary:|Source-specific methodological boundary:)",
        body,
    )[0].strip()
    return base


def find_unlabeled_duplicate_contributions(
    records: dict[str, str],
) -> dict[str, list[str]]:
    """Return unlabeled Section 4 contribution paragraphs shared by two or more records."""
    by_text: dict[str, list[str]] = {}
    for name, content in records.items():
        base = extract_contribution_base(content)
        if not base or base.startswith(TOPIC_RATIONALE_PREFIX):
            continue
        by_text.setdefault(base, []).append(name)
    return {text: sorted(names) for text, names in by_text.items() if len(names) > 1}


def check_csl_metadata(name: str, csl: dict) -> list[str]:
    """Validate venue, author name hygiene, and DOI-year consistency for one CSL-JSON record."""
    errors: list[str] = []
    container = (csl.get("container-title") or "").strip()
    if container == "Scholarly Publication":
        errors.append(f"{name}: placeholder container-title 'Scholarly Publication'")

    for author in csl.get("author", []):
        if "literal" in author:
            continue
        given = (author.get("given") or "").strip()
        family = (author.get("family") or "").strip()
        if family in BAD_FAMILY_SUFFIXES:
            errors.append(
                f"{name}: suffix stored as family name ({given!r}, {family!r})"
            )
        if family in BAD_FAMILY_TOKENS:
            errors.append(f"{name}: invalid family name ({given!r}, {family!r})")
        if len(family) == 1 and family.isalpha():
            errors.append(f"{name}: single-letter family name ({given!r}, {family!r})")
        if NON_LATIN_SCRIPT_RE.search(given + family):
            errors.append(
                f"{name}: non-Latin script in author name ({given!r}, {family!r})"
            )
        if KNOWN_PATRONYMIC_RE.search(family) and family not in {
            "Liskovich",
            "Yanovich",
        }:
            errors.append(
                f"{name}: patronymic stored as family name ({given!r}, {family!r})"
            )
        if (given, family) in KNOWN_SWAPPED_NAMES:
            errors.append(f"{name}: swapped given/family name ({given!r}, {family!r})")
        if CORPORATE_SPLIT_RE.search(f"{given} {family}"):
            errors.append(
                f"{name}: corporate author split into given/family ({given!r}, {family!r})"
            )

    doi = (csl.get("DOI") or "").strip().lower()
    date_parts = (csl.get("issued") or {}).get("date-parts", [[None]])
    issued = date_parts[0][0] if date_parts and date_parts[0] else None
    if doi in DOI_PUBLISHED_YEARS and issued != DOI_PUBLISHED_YEARS[doi]:
        errors.append(
            f"{name}: issued year {issued} disagrees with published DOI year "
            f"{DOI_PUBLISHED_YEARS[doi]} ({doi})"
        )
    return errors


def _load_literature_records() -> dict[str, str]:
    return {
        p.name: p.read_text(encoding="utf-8")
        for p in sorted(LIT_DIR.glob("*.md"))
        if p.name not in {"README.md", "CHANGELOG.md"}
    }


def _parse_bibtex(text: str) -> dict[str, dict[str, str]]:
    entries: dict[str, dict[str, str]] = {}
    for block in re.findall(r"@(\w+)\{([^@]+)", text):
        etype, body = block
        m_key = re.match(r"([^,]+),", body)
        if not m_key:
            continue
        key = m_key.group(1).strip()
        fields: dict[str, str] = {"_type": etype.lower()}
        for field_name in (
            "author",
            "title",
            "journal",
            "booktitle",
            "howpublished",
            "institution",
            "year",
            "doi",
            "url",
        ):
            m_val = re.search(rf"\b{field_name}\s*=\s*\{{(.+?)\}},?\s*\n", body)
            if m_val:
                fields[field_name] = m_val.group(1).strip()
        entries[key] = fields
    return entries


def test_no_unlabeled_duplicate_contributions():
    records = _load_literature_records()
    duplicates = find_unlabeled_duplicate_contributions(records)
    assert duplicates == {}, (
        f"Found unlabeled duplicate contribution paragraphs: {duplicates}"
    )


def test_negative_rejects_unlabeled_duplicate_contribution():
    shared = (
        "## 4. Project use and limits\n\n"
        "Assigned evaluation status **Tier A**.\n\n"
        "Generic repeated pillar contribution without an explicit topic label. "
        "Pillar methodological boundary: Example boundary."
    )
    duplicates = find_unlabeled_duplicate_contributions(
        {"a.md": shared, "b.md": shared}
    )
    assert len(duplicates) == 1
    assert next(iter(duplicates.values())) == ["a.md", "b.md"]


def test_csl_metadata_clean_across_register():
    records = _load_literature_records()
    all_errors: list[str] = []
    for name, content in records.items():
        csl = extract_csl_json(content)
        all_errors.extend(check_csl_metadata(name, csl))
    assert all_errors == [], "\n".join(all_errors)


def test_negative_rejects_mangled_names_placeholders_and_mixed_editions():
    bad_cases = [
        (
            "jr-sample.md",
            {
                "author": [{"given": "Guy Lewis Steele", "family": "Jr."}],
                "container-title": "OOPSLA",
            },
        ),
        (
            "patronymic-sample.md",
            {
                "author": [
                    {
                        "given": "\u041a\u0430\u043b\u0438\u043c\u0443\u043b\u043b\u0438\u043d\u0430",
                        "family": "\u042d\u043c\u0438\u0440\u043e\u0432\u043d\u0430",
                    }
                ],
                "container-title": "Heliyon",
            },
        ),
        (
            "swapped-sample.md",
            {
                "author": [{"given": "Xiong", "family": "Huanliang"}],
                "container-title": "Future Internet",
            },
        ),
        (
            "shleifer-sample.md",
            {
                "author": [{"given": "Andrei", "family": "Shleifer"}],
                "container-title": "The Journal of Finance",
                "issued": {"date-parts": [[1995]]},
                "DOI": "10.1111/j.1540-6261.1997.tb03807.x",
            },
        ),
        (
            "ben-david-sample.md",
            {
                "author": [{"given": "Itzhak", "family": "Ben-David"}],
                "container-title": "The Journal of Finance",
                "issued": {"date-parts": [[2014]]},
                "DOI": "10.1111/jofi.12727",
            },
        ),
        (
            "placeholder-venue-sample.md",
            {
                "author": [{"given": "Jane", "family": "Doe"}],
                "container-title": "Scholarly Publication",
            },
        ),
    ]
    for name, csl in bad_cases:
        assert check_csl_metadata(name, csl), (
            f"Expected metadata defect to be rejected: {name}"
        )


def test_register_readme_prior_art_and_paper_counts_agree():
    records = _load_literature_records()
    m1_pillars: Counter[str] = Counter()
    m1_tiers: Counter[str] = Counter()
    curated = 0
    seeded = 0
    trunc_1200 = 0

    for content in records.values():
        m_pil = re.search(r"Pillar `(P\d+)`", content)
        if not m_pil:
            seeded += 1
            continue
        if 'last_verified: "2026-12-27"' in content:
            curated += 1
            continue
        m1_pillars[m_pil.group(1)] += 1
        m_tier = re.search(r"Assigned evaluation status \*\*(Tier [SABC])\*\*", content)
        assert m_tier is not None
        m1_tiers[m_tier.group(1)] += 1
        if "1200 characters" in content:
            trunc_1200 += 1

    m1_total = sum(m1_pillars.values())
    active_total = len(records)
    assert active_total == m1_total + curated + seeded
    assert (m1_total, curated, seeded, active_total, trunc_1200) == (
        1112,
        48,
        26,
        1186,
        460,
    )

    readme = (LIT_DIR / "README.md").read_text(encoding="utf-8")
    linked = set(re.findall(r"\[[^\]]+\]\(([a-z0-9][a-z0-9-]*\.md)\)", readme))
    assert linked == set(records.keys())
    assert f"`{active_total}` active reference records" in readme
    assert f"`{m1_total}` screened Milestone `M1` domain prior-art records" in readme
    assert f"`{curated}` unscreened curated post-`M1` additions" in readme
    assert f"`{seeded}` seeded engineering and formatting standards" in readme
    assert f"`{trunc_1200}` remaining" in readme

    prior_art = PRIOR_ART.read_text(encoding="utf-8")
    assert f"| Admitted `M1` domain prior-art records | `{m1_total:,}` |" in prior_art
    assert f"| Curated post-`M1` additions (unscreened) | `{curated}` |" in prior_art
    assert f"| Seeded engineering and formatting standards | `{seeded}` |" in prior_art
    assert (
        f"| Total active `literature/` register records | `{active_total:,}` |"
        in prior_art
    )
    assert "| Excluded out of scope (`excluded-out-of-scope`) | `73` |" in prior_art
    for tier, count in m1_tiers.items():
        assert re.search(rf"\| `{tier}` \|[^|]+\| `{count}` \|", prior_art), (
            f"Tier count mismatch in PRIOR-ART-EVALUATION.md for {tier}: expected {count}"
        )
    for pillar, count in m1_pillars.items():
        assert re.search(rf"\| `{pillar}`[^|]+\| `{count}` \|", prior_art), (
            f"Pillar count mismatch in PRIOR-ART-EVALUATION.md for {pillar}: expected {count}"
        )

    qmd = PAPER_QMD.read_text(encoding="utf-8")
    assert "| Excluded out of scope (`excluded-out-of-scope`) | 73 |" in qmd
    assert f"| Admitted `M1` domain prior-art records | {m1_total:,} |" in qmd
    assert f"| Curated post-`M1` additions (unscreened) | {curated} |" in qmd
    assert f"| Seeded engineering and formatting standards | {seeded} |" in qmd
    assert f"| Total active reference register records | {active_total:,} |" in qmd
    for pillar, count in m1_pillars.items():
        assert re.search(rf"\| `{pillar}`[^|]+\| {count} \|", qmd), (
            f"Pillar count mismatch in paper/paper.qmd for {pillar}: expected {count}"
        )


def test_bibtex_citations_and_f40_corrections():
    bib_text = PAPER_BIB.read_text(encoding="utf-8")
    bib = _parse_bibtex(bib_text)
    qmd = PAPER_QMD.read_text(encoding="utf-8")
    cited = {
        k
        for k in re.findall(r"@([a-zA-Z0-9][a-zA-Z0-9_:-]*)", qmd)
        if not k.startswith(("fig-", "tbl-", "sec-", "eq-", "lst-"))
    }
    assert cited - set(bib.keys()) == set(), (
        f"Missing BibTeX keys: {sorted(cited - set(bib.keys()))}"
    )
    assert set(bib.keys()) - cited == set(), (
        f"Uncited BibTeX keys: {sorted(set(bib.keys()) - cited)}"
    )
    assert f"({len(bib)} entries, all cited)" in bib_text

    # Verify F-40 volume years, BIP 54, SEC 34-103571, PRISMA 26 authors, published editions
    expected_years = {
        "cong-2020-decentralized-mining-centralized": "2021",
        "hansen-2022-periodicity-cryptocurrency": "2024",
        "obizhaeva-2012-optimal-trading-strategy": "2013",
        "demmel-2014-parallel-reproducible-summation": "2015",
        "kraft-2015-difficulty-control-blockchain": "2016",
        "kucherenko-2012-estimation-global-sensitivity": "2012",
        "bip-0054-consensus-cleanup": "2025",
        "evci-2020-rigging-lottery": "2020",
        "hoefler-2021-sparsity": "2021",
        "sagawa-2019-robust": "2020",
    }
    for key, year in expected_years.items():
        assert bib[key]["year"] == year, (
            f"Expected year {year} for {key}, got {bib[key].get('year')}"
        )

    prisma_authors = [
        a.strip()
        for a in bib["page-2021-prisma-2020-statement"]["author"].split(" and ")
    ]
    assert len(prisma_authors) == 26
    prisma_csl = extract_csl_json(
        (LIT_DIR / "page-2021-prisma-2020-statement.md").read_text(encoding="utf-8")
    )
    assert len(prisma_csl["author"]) == 26

    sec_title = bib["ussec-2025-release-34-103571-inkind-etp"]["title"]
    assert (
        "Bitcoin" in sec_title
        and "Ether" in sec_title
        and "Crypto Exchange-Traded Products" not in sec_title
    )

    assert bib["evci-2020-rigging-lottery"]["_type"] == "inproceedings"
    assert bib["hoefler-2021-sparsity"]["_type"] == "article"
    assert bib["sagawa-2019-robust"]["_type"] == "inproceedings"

    # Verify supporting literature records exist for all corrected citation sources
    corrected_sources = [
        "zeng-2023-transformers-effective-time-series",
        "nie-2023-time-series-64-words-patchtst",
        "noguer-2026-pretrained-foundation-models",
        "hochreiter-1997-long-short-term-memory",
        "gers-2000-learning-to-forget",
        "fukushima-1980-neocognitron",
        "zhang-2020-deep-learning-portfolio-optimization",
        "moody-2001-direct-reinforcement",
        "radhakrishnan-2025-growing",
        "tolo-2020-crises-recurrent",
        "neela-2025-risk-radar",
        "fritzke-1994-growing-neural-gas",
        "watkins-1992-q-learning",
        "bai-2019-deep-equilibrium",
        "kupiec-1995-techniques-verifying-accuracy",
        "acerbi-2014-backtesting-expected-shortfall",
        "shu-2020-real-time-bubble",
        "choi-2025-alpha-go-everywhere",
        "campbell-1998-valuation-ratios",
        "gilchrist-2012-credit-spreads",
        "sullivan-1999-data-snooping",
        "hudson-2021-technical-trading-cryptocurrencies",
        "evci-2020-rigging-lottery",
        "hoefler-2021-sparsity",
        "sagawa-2019-robust",
    ]
    for key in corrected_sources:
        rec = LIT_DIR / f"{key}.md"
        assert rec.exists(), f"Missing supporting literature record: {rec.name}"
        text = rec.read_text(encoding="utf-8")
        assert "Specific anchor note:" in text, (
            f"Missing supporting anchor passage in {rec.name}"
        )


# ---- AP-04 register and claim contracts --------------------------------------

CATALOG = REPO / "supplementary" / "all-models-master.csv"
CAMPBELL = LIT_DIR / "campbell-1998-valuation-ratios.md"

WEAK_OUTLOOK_RE = re.compile(r"weak[^.]*(?:returns|price changes)")
SINGLE_BATTERY_RE = re.compile(
    r"\b(?:one|a single|the same|a common)\s+(?:[\w`-]+\s+){0,3}?"
    r"(?:battery|set of (?:[\w-]+\s+){0,3}?(?:rules|benchmarks|comparators))\b",
    re.IGNORECASE,
)
PRESENT_USE_RE = re.compile(
    r"\bdeploy(?:s|ed|ing|ments?)?\b|\bin production\b|"
    r"\bproduction (?:industry|systems?|deployment)\b|\btoday\b|"
    r"\bwidely used\b|\bdesks use\b",
    re.IGNORECASE,
)
# Sentence fragment -> BibTeX key of a source that documents the present use.
# The sentence must cite that key. No statement on present use has a reviewed
# source at the moment, so the list is empty.
REVIEWED_PRESENT_USE: dict[str, str] = {}
NETWORK_SECTIONS = ("{#sec-nn-foundations}", "{#sec-coupled-nn-prior-art}")


def _sentences(text: str) -> list[str]:
    """Split Markdown into table cells and sentences."""
    parts: list[str] = []
    for line in text.split("\n"):
        cells = line.split(" | ") if line.startswith("|") else [line]
        for cell in cells:
            parts.extend(re.split(r"(?<=[.!?])\s+(?=[A-Z@*`\[])", cell))
    return [part.strip() for part in parts if part.strip()]


def _section(qmd: str, anchor: str) -> str:
    lines = qmd.split("\n")
    start = next(i for i, line in enumerate(lines) if anchor in line)
    end = next(
        (
            i
            for i in range(start + 1, len(lines))
            if re.match(r"#{2,3} ", lines[i]) is not None
        ),
        len(lines),
    )
    return "\n".join(lines[start:end])


def valuation_direction_errors(text: str) -> tuple[list[str], int]:
    """Check sentences that link both valuation ratios to a weak outlook."""
    errors: list[str] = []
    checked = 0
    for sentence in _sentences(text):
        flat = re.sub(r"\s*\(`[PD]/[EP]`[^)]*\)", "", sentence).replace("`", "")
        flat = flat.lower()
        if "dividend-price" not in flat or not WEAK_OUTLOOK_RE.search(flat):
            continue
        checked += 1
        low_yield = r"\b(?:low|depressed)(?:\s*\(depressed\))?\s+dividend-price"
        high_multiple = r"\b(?:high|elevated)\s+price-earnings"
        if not re.search(low_yield, flat):
            errors.append(f"dividend-price direction is not 'low': {sentence}")
        if "price-earnings" in flat and not re.search(high_multiple, flat):
            errors.append(f"price-earnings direction is not 'high': {sentence}")
    return errors, checked


def test_valuation_ratios_have_opposite_directions():
    for path in (PAPER_QMD, CAMPBELL):
        errors, checked = valuation_direction_errors(path.read_text(encoding="utf-8"))
        assert errors == [], f"{path.name}: {errors}"
        assert checked >= 1, f"{path.name}: the directional statement is missing"


def test_negative_rejects_same_direction_for_both_ratios():
    for old in (
        "elevated price-earnings and dividend-price ratios precede weak long-run returns",
        (
            "elevated valuation price ratios—specifically price-earnings (`P/E`) "
            "and dividend-price (`D/P`) ratios—precede weak long-run stock returns"
        ),
        (
            "Examines price-earnings (`P/E`) and dividend-price (`D/P`) ratios—"
            "showing that elevated valuation ratios forecast weak long-run stock "
            "price changes."
        ),
    ):
        errors, checked = valuation_direction_errors(old)
        assert checked == 1 and errors, old


def _comparator_sets_by_stage() -> set[frozenset[str]]:
    by_stage: dict[str, set[str]] = {}
    with CATALOG.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            by_stage.setdefault(row["stage_id"], set()).add(row["benchmark_comparator"])
    return {frozenset(values) for values in by_stage.values()}


def single_battery_claims(text: str, comparator_sets: set[frozenset[str]]) -> list[str]:
    """A single battery may be claimed only if the catalog lists a single set."""
    if len(comparator_sets) <= 1:
        return []
    return [match.group(0) for match in SINGLE_BATTERY_RE.finditer(text)]


def test_related_work_describes_round_specific_benchmarks():
    sets = _comparator_sets_by_stage()
    assert len(sets) > 1
    qmd = PAPER_QMD.read_text(encoding="utf-8")
    assert single_battery_claims(qmd, sets) == []
    paragraph = next(
        line for line in qmd.split("\n") if line.startswith("**Forecasting.**")
    )
    assert "each of the 20 research rounds" in paragraph
    assert "benchmarks fixed before that round" in paragraph


def test_negative_rejects_one_fixed_battery_claim():
    old = (
        "What differs here is applying one fixed simple-rule battery across 20 "
        "iterative forecast, policy, and simulation-repair rounds."
    )
    assert single_battery_claims(old, _comparator_sets_by_stage())


def unsourced_present_use(section: str, reviewed: dict[str, str]) -> list[str]:
    errors = []
    for sentence in _sentences(section):
        if not PRESENT_USE_RE.search(sentence):
            continue
        sourced = any(
            fragment in sentence and f"@{key}" in sentence
            for fragment, key in reviewed.items()
        )
        if not sourced:
            errors.append(sentence)
    return errors


def test_network_sections_have_no_unsourced_present_use():
    qmd = PAPER_QMD.read_text(encoding="utf-8")
    for anchor in NETWORK_SECTIONS:
        section = _section(qmd, anchor)
        assert unsourced_present_use(section, REVIEWED_PRESENT_USE) == [], anchor
    assert "| Typical Field of Application |" in _section(qmd, NETWORK_SECTIONS[0])


def test_negative_rejects_unsourced_present_use():
    for old in (
        "| Neural Family | Current Production Deployment |",
        "several are deployed in major systems today",
        "In production industry today, dense trunks serve as scoring backbones.",
        "Execution desks use these policies to split orders.",
        "`LSTM` encoders remain widely used in telemetry.",
        "In modern production systems, sparse execution powers edge inference.",
    ):
        assert unsourced_present_use(old, REVIEWED_PRESENT_USE), old
    sourced = {"widely used": "example-2026-survey"}
    assert not unsourced_present_use(
        "It is widely used [@example-2026-survey].", sourced
    )


def network_claim_errors(qmd: str) -> list[str]:
    errors = []
    for sentence in _sentences(_section(qmd, NETWORK_SECTIONS[0])):
        lowered = sentence.lower()
        if "dlinear`/ridge" in lowered or "reproduce this exact boundary" in lowered:
            errors.append(sentence)
        own = "our rounds" in lowered or "our linear comparator" in lowered
        if own and "dlinear" in lowered and not re.search(r"\b(?:not|none)\b", lowered):
            errors.append(sentence)
    if "rarely been combined" in qmd:
        errors.append("unsearched 'rarely been combined' claim")
    return errors


def test_own_rounds_are_not_credited_with_dlinear():
    assert network_claim_errors(PAPER_QMD.read_text(encoding="utf-8")) == []


def test_negative_rejects_dlinear_and_rarely_combined_claims():
    head = "### Families {#sec-nn-foundations}\n"
    for old in (
        "| Daily returns lack stationarity; `DLinear`/Ridge beats attention |",
        "Our Rounds 5, 16, and 18 reproduce this exact boundary.",
        "Our rounds show that `DLinear` wins.",
        "Traditions that have rarely been combined.",
    ):
        assert network_claim_errors(head + old), old


def test_total_effect_estimator_cites_saltelli_2010():
    key = "saltelli-2009-variance-sensitivity-model"
    qmd = PAPER_QMD.read_text(encoding="utf-8")
    assert f"pooled-mean-centered estimator of @{key} " in qmd
    bib = PAPER_BIB.read_text(encoding="utf-8")
    entry = re.search(rf"@article\{{{key},(.*?)\n\}}", bib, re.DOTALL)
    assert entry is not None
    for field in (
        "{Computer Physics Communications}",
        "{181}",
        "{2}",
        "{259--270}",
        "{2010}",
        "{10.1016/j.cpc.2009.09.018}",
    ):
        assert field in entry.group(1), field


def weak_power_credits_acerbi(text: str) -> bool:
    """True if the citation group after 'weak statistical power' names Acerbi."""
    return any(
        "acerbi" in match.group(0)
        for match in re.finditer(r"weak statistical (?:test )?power.*?\)\)", text)
    )


def test_prior_art_scope_rule_and_backtest_credit():
    text = PRIOR_ART.read_text(encoding="utf-8")
    assert "### 1.1 Topical scope rule" in text
    assert "**`D` (direct domain):**" in text
    assert "**`T` (methodological transfer):**" in text
    assert "the criterion that the retained corpus meets" not in text
    assert (
        "The rule was written afterward to describe the intended criterion. "
        "It was not applied record by record, and some retained works—spanning "
        "energy systems and general cloud high-performance computing—do not pass it."
    ) in text
    assert "some retained works on energy systems do not pass it." not in text
    assert "five named energy-system works" not in text
    assert "six named retained post-screening exceptions" in text
    assert "sharma-2019-high-performance-computing" in text
    qmd = PAPER_QMD.read_text(encoding="utf-8")
    assert "1,112 were retained" in qmd
    assert "1,112 met our criteria" not in qmd
    assert "weak statistical power" in text
    assert not weak_power_credits_acerbi(text)
    assert weak_power_credits_acerbi(
        "yield weak statistical test power ([kupiec](k.md), [acerbi](acerbi.md));"
    )


# ---- author names, author lists, venues

NAME_PARTICLE_RE = re.compile(
    r"\s(?:van|von|de|del|der|den|da|di|la|le|lo|el|ben)$", re.IGNORECASE
)
# Given names that end in a particle by the registry's own convention.
REVIEWED_PARTICLE_GIVEN = frozenset(
    {
        ("Caio Ibsen Rodrigues De", "Almeida"),
        ("Luciano Manhães de", "Andrade Filho"),
    }
)

# Names checked against the DOI registry, arXiv, or the staged title page.
REVIEWED_NAME_CORRECTIONS: dict[str, list[tuple[str, str]]] = {
    "albieri-2025-effective-dimensionality-qmc": [("Luca", "Albieri")],
    "aronoff-2024-targeted-nakamoto-bitcoin": [("Daniel", "Aronoff")],
    "austgen-2025-liquefaction-privately-assets": [("Jay", "Yu")],
    "borup-2022-anatomy-out-sample": [
        ("Philippe", "Goulet Coulombe"),
        ("Erik Christian", "Montes Schütte"),
    ],
    "brigham-2026-splitting-stability-modified": [("Nicholas", "Hopper")],
    "chen-2018-pricing-cryptocurrency-options": [("Wolfgang K.", "Härdle")],
    "fantini-2025-informational-efficiency-2015": [("Joy", "Jia")],
    "geng-2015-limit-order-book": [("Xin", "Geng")],
    "keller-2023-tailstorm-secure-fair": [("Gregory", "Griffith")],
    "kuznetsov-2025-machine-learning-analytics": [("Oleksandr", "Kuznetsov")],
    "laabidi-2026-wavelet-measurement-value": [("Mohamed", "El Aallaoui")],
    "li-2024-prediction-enhanced-monte": [("Honglei", "Zhao")],
    "liu-2021-research-advances-powered": [("Chun", "Hua")],
    "liu-2023-there-more-bitcoin": [("Chen", "Shi")],
    "polemis-2021-environmental-consequences": [("Mike G.", "Tsionas")],
    "pop-2018-blockchain-decentralized-demand": [("Marcel", "Antal")],
    "saad-2020-exploring-attack-surface": [("David", "Mohaisen")],
    "scium-2020-demand-response-service": [("Emilio José", "Palacios-García")],
    "shi-2022-analysis-blockchain-consensus": [("Shi", "Yan")],
    "stucke-2022-simulation-front-running": [("Theodoros", "Constantinides")],
    "tas-2022-babylon-reusing-bitcoin": [("Fisher", "Yu")],
    "vostrikov-2025-unpacking-maximum-value": [
        ("Alexey", "Smirnov"),
        ("Vladimir", "Gorgadze"),
    ],
    "wu-2025-cryptocurrency-risk-management": [("Hai-Tang", "Wu")],
}
# Lists that once ended early; the registry or title page gives these lengths.
REVIEWED_COMPLETED_AUTHOR_COUNTS = {
    "alves-2013-structure-resilience-european": 11,
    "appendino-2023-crypto-assets-cbdcs": 11,
    "korbmacher-2023-replication-crisis-has": 30,
    "leeuwenburg-2024-scores-python-package": 11,
    "rudd-2023-bitcoin-its-energy": 15,
    "vogginger-2024-neuromorphic-hardware-data": 12,
    "vostrikov-2025-unpacking-maximum-value": 7,
    "williams-2026-power-flexible-data": 18,
    "xu-2026-ghostcite-large-scale": 17,
}
# Records for which the DOI registry itself lists exactly ten authors.
REVIEWED_TEN_AUTHOR_RECORDS = frozenset(
    {
        "k-2022-smart-contracts-energy",
        "kim-2026-reviewing-socio-technical",
        "li-2024-prediction-enhanced-monte",
        "reddy-2026-xwind-cross-site",
    }
)

ARCHIVE_VENUE_RE = re.compile(
    r"\bDROPS\b|\bRePEc\b|Research Papers in Economics|^arXiv|^SSRN|Zenodo|^HAL$|ResearchGate|"
    r"Research Square|preprint|Publication Server|Institutional Repository|"
    r"Repository for Publications|Research (?:Repository|Archive|Explorer|Portal)|"
    r"Digiverse|eScholarship|OakTrust|UDSpace|MOspace|MOnAMi|reposiTUm|DSpace|"
    r"\bedoc\b|^WU Research$|University Librar|Hochschulbibliothek|\beBooks\b|^CRAN\b",
    re.IGNORECASE,
)


def author_name_errors(key: str, authors: list[dict]) -> list[str]:
    errors = []
    for author in authors:
        parts = [author.get("literal", "")]
        if "literal" not in author:
            given = author.get("given", "")
            family = author.get("family", "")
            parts = [given, family]
            if not given or not family:
                errors.append(f"{key}: empty name part ({given!r}, {family!r})")
            for part in parts:
                if part != part.strip() or re.search(r"[,;0-9_@&()\[\]/*]", part):
                    errors.append(f"{key}: damaged name part {part!r}")
                if re.search(r"\b(?:Dr|Prof|Mr|Mrs)\b", part):
                    errors.append(f"{key}: title inside name {part!r}")
                if re.fullmatch(r"[A-ZÀ-Þ]{3,}", part):
                    errors.append(f"{key}: all-capitals name part {part!r}")
                if re.search(r"\b([A-Z])\1[a-z]", part):
                    errors.append(f"{key}: doubled initial capital in {part!r}")
            if (
                NAME_PARTICLE_RE.search(given)
                and (given, family) not in REVIEWED_PARTICLE_GIVEN
            ):
                errors.append(f"{key}: surname particle left in given name {given!r}")
        for char in "".join(parts):
            if char.isalpha() and "LATIN" not in unicodedata.name(char, ""):
                errors.append(f"{key}: non-Latin letter {char!r} in {parts}")
    return errors


def contributors(csl: dict) -> list[dict]:
    """Authors of a record; an edited standard lists editors instead."""
    return csl.get("author") or csl.get("editor") or []


def author_digest(authors: list[dict]) -> str:
    names = [
        [a["literal"]]
        if "literal" in a
        else [a.get("family", ""), a.get("given", ""), a.get("suffix", "")]
        for a in authors
    ]
    payload = json.dumps(names, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()[:12]


def truncation_errors(key: str, authors: list[dict], citation: str) -> list[str]:
    """Reject unexplained ten-author lists and shortened citation author lists."""
    errors = []
    if len(authors) == 10 and key not in REVIEWED_TEN_AUTHOR_RECORDS:
        errors.append(f"{key}: author list ends after exactly ten names")
    head = re.split(r" \(\d{4}[a-z]?\)\. ", citation)[0]
    listed = authors if len(authors) <= 20 else [*authors[:19], authors[-1]]
    if len(authors) <= 20 and "..." in head:
        errors.append(f"{key}: citation omits authors")
    for author in listed:
        name = author.get("literal") or author["family"]
        if name not in head:
            errors.append(f"{key}: citation does not list {name!r}")
    return errors


def archive_venue_errors(key: str, csl: dict) -> list[str]:
    venue = (csl.get("container-title") or "").strip()
    errors = []
    if ARCHIVE_VENUE_RE.search(venue):
        errors.append(f"{key}: archive or aggregator stands as venue {venue!r}")
    if venue.endswith(".") or "..." in venue:
        errors.append(f"{key}: garbled venue {venue!r}")
    return errors


def _citation_line(content: str) -> str:
    match = re.search(r"## 1\. Citation\s*\n+(.*?)\n", content)
    assert match is not None
    return match.group(1)


def test_author_names_are_clean_and_match_the_reviewed_list():
    records = _load_literature_records()
    errors: list[str] = []
    for name, content in records.items():
        key = name.removesuffix(".md")
        authors = contributors(extract_csl_json(content))
        assert authors, f"{key}: no author or editor"
        errors.extend(author_name_errors(key, authors))
    assert errors == [], "\n".join(errors)

    reviewed = dict(line.split() for line in REVIEWED_AUTHOR_DIGESTS.split("\n"))
    actual = {
        name.removesuffix(".md"): author_digest(contributors(extract_csl_json(content)))
        for name, content in records.items()
    }
    changed = sorted(k for k in actual if actual[k] != reviewed.get(k))
    assert changed == [], (
        f"Author lists differ from the reviewed list; check them against the "
        f"primary source, then update the digest: {changed}"
    )
    assert sorted(set(reviewed) - set(actual)) == []

    for key, pairs in REVIEWED_NAME_CORRECTIONS.items():
        authors = contributors(extract_csl_json(records[f"{key}.md"]))
        present = {(a.get("given"), a.get("family")) for a in authors}
        assert set(pairs) <= present, f"{key}: {set(pairs) - present}"


def test_negative_rejects_swapped_and_damaged_names():
    for given, family in (
        ("Griffith,", "Gregory"),
        ("Yu,", "Fisher"),
        ("Khalid, Mohamed Laabidi, El", "Aallaoui"),
        ("Montes Schütte, Erik", "Christian"),
        ("Wolfgang K.", "HHrdle"),
        ("Alex de", "Vries"),
        ("Dr. Y", "SUKHI"),
        ("\u039dikolaos", "Kyriazis"),
    ):
        assert author_name_errors("x", [{"given": given, "family": family}]), given
    # A clean but swapped pair has no structural mark; the reviewed list finds it.
    assert author_digest([{"given": "Hopper", "family": "Nicholas"}]) != author_digest(
        [{"given": "Nicholas", "family": "Hopper"}]
    )


def test_no_author_list_is_silently_truncated():
    records = _load_literature_records()
    errors: list[str] = []
    ten = set()
    for name, content in records.items():
        key = name.removesuffix(".md")
        authors = contributors(extract_csl_json(content))
        if len(authors) == 10:
            ten.add(key)
        errors.extend(truncation_errors(key, authors, _citation_line(content)))
    assert errors == [], "\n".join(errors)
    assert ten == REVIEWED_TEN_AUTHOR_RECORDS
    for key, count in REVIEWED_COMPLETED_AUTHOR_COUNTS.items():
        assert len(contributors(extract_csl_json(records[f"{key}.md"]))) == count, key


def test_negative_rejects_ten_author_and_shortened_lists():
    ten = [{"given": "A.", "family": f"Author{i}"} for i in range(10)]
    full = ", ".join(a["family"] for a in ten) + " (2026). *T*."
    assert truncation_errors("new-record", ten, full)
    eight = ten[:8]
    short = "Author0, Author1, ... Author6 (2026). *T*."
    assert truncation_errors("new-record", eight, short)


def test_no_archive_or_aggregator_venue():
    errors: list[str] = []
    for name, content in _load_literature_records().items():
        errors.extend(archive_venue_errors(name, extract_csl_json(content)))
    assert errors == [], "\n".join(errors)


def test_negative_rejects_archive_and_aggregator_venues():
    for venue in (
        "DROPS (Schloss Dagstuhl – Leibniz Center for Informatics)",
        "HAL",
        "RePEc: Research Papers in Economics",
        "Publication Server of Kaiserslautern University of Technology",
        "SSRN Electronic Journal",
        "arXiv Preprint (1402.2009)",
        "Zenodo (CERN European Organization for Nuclear Research)",
        "Warwick Research Archive Portal (University of Warwick)",
        "Elsevier eBooks",
    ):
        assert archive_venue_errors("x", {"container-title": venue}), venue
    specification = {"container-title": "Bitcoin Improvement Proposals Repository"}
    assert not archive_venue_errors("x", specification)


# ---- F-18 reconciled bibliographic records

DAGSTUHL_PUBLISHER = "Schloss Dagstuhl – Leibniz-Zentrum für Informatik"

F18_EXPECTED_RECORDS: dict[str, dict] = {
    "burgos-2014-computation-greeks-multilevel": {
        "type": "thesis",
        "title": "The computation of Greeks with multilevel Monte Carlo",
        "authors": [("Sylvestre", "Burgos")],
        "year": 2014,
        "container-title": None,
        "publisher": "University of Oxford",
        "genre": "Doctoral dissertation",
        "DOI": "10.5287/ora-no8pqnad5",
        "forbidden_csl_keys": ("number", "container-title"),
    },
    "campbell-1998-valuation-ratios": {
        "type": "article-journal",
        "title": "Valuation Ratios and the Long-Run Stock Market Outlook",
        "authors": [("John Y.", "Campbell"), ("Robert J.", "Shiller")],
        "year": 1998,
        "container-title": "The Journal of Portfolio Management",
        "volume": "24",
        "issue": "2",
        "page": "11-26",
        "DOI": "10.3905/jpm.24.2.11",
        "forbidden_text": ("inspected verbatim OpenAlex abstract",),
        "required_text": ("Winter 1998", "1872–1997"),
    },
    "hill-2022-reproducibility-simulations-high": {
        "type": "paper-conference",
        "title": "Reproducibility of simulations and High Performance Computing",
        "authors": [("David R.C.", "Hill")],
        "year": 2022,
        "container-title": "ESM 2022, European Simulation and Modelling Conference",
        "publisher": "EUROSIS-ETI",
        "page": "5-9",
        "archive": "HAL",
        "archive_location": "hal-04045230",
    },
    "keller-2023-tailstorm-secure-fair": {
        "type": "paper-conference",
        "title": "Tailstorm: A Secure and Fair Blockchain for Cash Transactions",
        "authors": [
            ("Patrik", "Keller"),
            ("Ben", "Glickenhaus"),
            ("George Dean", "Bissias"),
            ("Gregory", "Griffith"),
        ],
        "year": 2023,
        "container-title": "5th Conference on Advances in Financial Technologies (AFT 2023), LIPIcs, Volume 282",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "282",
        "page": "6:1-6:26",
        "DOI": "10.4230/lipics.aft.2023.6",
        "forbidden_text": ("DROPS",),
    },
    "bahrani-2024-transaction-fee-mechanism": {
        "type": "paper-conference",
        "title": "Transaction Fee Mechanism Design in a Post-MEV World",
        "authors": [
            ("Maryam", "Bahrani"),
            ("Pranav", "Garimidi"),
            ("Tim", "Roughgarden"),
        ],
        "year": 2024,
        "container-title": "6th Conference on Advances in Financial Technologies (AFT 2024), LIPIcs, Volume 316",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "316",
        "page": "29:1-29:24",
        "DOI": "10.4230/lipics.aft.2024.29",
        "forbidden_text": ("DROPS",),
    },
    "bahrani-2025-selfish-mining-general": {
        "type": "paper-conference",
        "title": "Selfish Mining Under General Stochastic Rewards",
        "authors": [
            ("Maryam", "Bahrani"),
            ("Michael", "Neuder"),
            ("Seth Matthew", "Weinberg"),
        ],
        "year": 2025,
        "container-title": "7th Conference on Advances in Financial Technologies (AFT 2025), LIPIcs, Volume 354",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "354",
        "page": "20:1-20:23",
        "DOI": "10.4230/lipics.aft.2025.20",
        "forbidden_text": ("DROPS",),
    },
    "fox-2023-censorship-resistance-chain": {
        "type": "paper-conference",
        "title": "Censorship Resistance in On-Chain Auctions",
        "authors": [
            ("Elijah", "Fox"),
            ("Mallesh M.", "Pai"),
            ("Max", "Resnick"),
        ],
        "year": 2023,
        "container-title": "5th Conference on Advances in Financial Technologies (AFT 2023), LIPIcs, Volume 282",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "282",
        "page": "19:1-19:20",
        "DOI": "10.4230/lipics.aft.2023.19",
        "forbidden_text": ("DROPS",),
    },
    "kiayias-2024-blockchain-space-tokenization": {
        "type": "paper-conference",
        "title": "Blockchain Space Tokenization",
        "authors": [
            ("Aggelos", "Kiayias"),
            ("Elias", "Koutsoupias"),
            ("Philip", "Lazos"),
            ("Giorgos", "Panagiotakos"),
        ],
        "year": 2024,
        "container-title": "6th Conference on Advances in Financial Technologies (AFT 2024), LIPIcs, Volume 316",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "316",
        "page": "9:1-9:20",
        "DOI": "10.4230/lipics.aft.2024.9",
        "forbidden_text": ("DROPS",),
    },
    "pietrzak-2019-proofs-catalytic-space": {
        "type": "paper-conference",
        "title": "Proofs of Catalytic Space",
        "authors": [("Krzysztof", "Pietrzak")],
        "year": 2019,
        "container-title": "10th Innovations in Theoretical Computer Science Conference (ITCS 2019), LIPIcs, Volume 124",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "124",
        "page": "59:1-59:25",
        "DOI": "10.4230/lipics.itcs.2019.59",
        "forbidden_text": ("DROPS",),
    },
    "pugatsov-2026-blockchain-execution-dilemma": {
        "type": "paper-conference",
        "title": "The Execution Dilemma in Pessimistic Blockchains: Profitability XOR Fair Ordering",
        "authors": [
            ("Artjom", "Pugatsov"),
            ("Can Umut", "Ileri"),
            ("Jérémie", "Decouchant"),
        ],
        "year": 2026,
        "container-title": "8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "395",
        "page": "27:1-27:26",
        "DOI": "10.4230/lipics.aft.2026.27",
        "forbidden_text": (
            "DROPS",
            "The Blockchain Execution Dilemma: Optimizing Revenue XOR Fair Ordering",
        ),
    },
    "sarenche-2026-towards-decentralized-mev": {
        "type": "paper-conference",
        "title": "Towards Decentralized Searcher Competition in MEV Markets",
        "authors": [("Roozbeh", "Sarenche"), ("Yunwen", "Liu")],
        "year": 2026,
        "container-title": "8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "395",
        "page": "21:1-21:24",
        "DOI": "10.4230/lipics.aft.2026.21",
        "forbidden_text": ("DROPS",),
    },
    "solmaz-2025-optimistic-mev-ethereum": {
        "type": "paper-conference",
        "title": "Optimistic MEV in Ethereum Layer 2s: Why Blockspace Is Always in Demand",
        "authors": [
            ("Ozan", "Solmaz"),
            ("Lioba", "Heimbach"),
            ("Yann", "Vonlanthen"),
            ("Roger P.", "Wattenhofer"),
        ],
        "year": 2025,
        "container-title": "7th Conference on Advances in Financial Technologies (AFT 2025), LIPIcs, Volume 354",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "354",
        "page": "28:1-28:24",
        "DOI": "10.4230/lipics.aft.2025.28",
        "forbidden_text": ("DROPS",),
    },
    "wu-2026-wait-probe-arbitrage": {
        "type": "paper-conference",
        "title": "To Wait or To Probe: Arbitrage Competition on High-Throughput Blockchains",
        "authors": [("Fei", "Wu"), ("Burak", "Öz")],
        "year": 2026,
        "container-title": "8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "395",
        "page": "24:1-24:24",
        "DOI": "10.4230/lipics.aft.2026.24",
        "forbidden_text": ("DROPS",),
    },
    "z-2024-who-wins-ethereum": {
        "type": "paper-conference",
        "title": "Who Wins Ethereum Block Building Auctions and Why?",
        "authors": [
            ("Burak", "Öz"),
            ("Danning", "Sui"),
            ("Thomas", "Thiery"),
            ("Florian", "Matthes"),
        ],
        "year": 2024,
        "container-title": "6th Conference on Advances in Financial Technologies (AFT 2024), LIPIcs, Volume 316",
        "publisher": DAGSTUHL_PUBLISHER,
        "volume": "316",
        "page": "22:1-22:25",
        "DOI": "10.4230/lipics.aft.2024.22",
        "forbidden_text": ("DROPS",),
    },
}

# ---- F-11 reconciled bibliographic records (additional seven named records)

F11_EXPECTED_RECORDS: dict[str, dict] = {
    "roughgarden-2021-transaction-fee-mechanism": {
        "type": "paper-conference",
        "title": "Transaction Fee Mechanism Design",
        "authors": [("Tim", "Roughgarden")],
        "year": 2021,
        "container-title": "Proceedings of the 22nd ACM Conference on Economics and Computation",
        "publisher": "ACM",
        "page": "792-792",
        "DOI": "10.1145/3465456.3467591",
    },
    "scharnowski-2026-bitcoin-blackout-proof": {
        "type": "article-journal",
        "title": "Bitcoin blackout: Proof-of-work and the risks of mining centralization",
        "authors": [("Stefan", "Scharnowski"), ("Yanghua", "Shi")],
        "year": 2026,
        "container-title": "Journal of Financial Stability",
        "publisher": "Elsevier BV",
        "volume": "85",
        "page": "101569",
        "DOI": "10.1016/j.jfs.2026.101569",
        "required_text": ("10.2139/ssrn.3936787",),
    },
    "mazur-2025-spot-bitcoin-etfs": {
        "type": "article-journal",
        "title": "Spot Bitcoin ETFs: The Effect of Fund Flows on Bitcoin Price Formation",
        "authors": [("Mieszko", "Mazur"), ("Efstathios", "Polyzos")],
        "year": 2025,
        "container-title": "The Journal of Alternative Investments",
        "publisher": "With Intelligence LLC",
        "volume": "27",
        "issue": "4",
        "page": "110-123",
        "DOI": "10.3905/jai.2025.1.239",
        "required_text": ("10.2139/ssrn.4810965",),
    },
    "geng-2015-limit-order-book": {
        "type": "thesis",
        "title": "Limit order book resilience and cross impact limit order book model",
        "authors": [("Xin", "Geng")],
        "year": 2015,
        "publisher": "University of Warwick",
        "genre": "Thesis",
        "DOI": "10.82444/warw.33688075",
        "required_text": ("February 2015", "2026"),
    },
    "wong-2002-pricing-corporate-debt": {
        "type": "thesis",
        "title": "The pricing of corporate debt and related issues",
        "authors": [("Chi Wing Mark", "Wong")],
        "year": 2002,
        "publisher": "University of Warwick",
        "genre": "Thesis",
        "DOI": "10.82444/warw.33489520",
        "required_text": ("March 2002", "2026"),
    },
    "rozental-2019-essays-exchange-traded": {
        "type": "thesis",
        "title": "Essays on exchange-traded funds",
        "authors": [("Hari", "Rozental")],
        "year": 2019,
        "publisher": "University of Warwick",
        "genre": "Thesis",
        "DOI": "10.82444/warw.33815752",
        "required_text": ("September 2019", "2026"),
    },
    "artforz-2011-bitcoin-timewarp-off-by-one": {
        "type": "report",
        "title": "Possible way to make a very profitable 50 plus ish attack for pools?",
        "authors": ["ArtForz"],
        "year": 2011,
        "container-title": "Bitcoin Forum (Topic 43692, replies #6–#14)",
        "required_text": ("Grinder", "#6", "#14", "Topic 43692"),
        "forbidden_text": (
            'title: "Disclosure of Bitcoin\'s 2015-Interval Retarget Off-by-One and Timewarp Timestamp Vulnerability"',
        ),
    },
}

CONFERENCE_VENUE_RE = re.compile(
    r"\b(?:proceedings|conference|symposium|workshop|workshops|congress|"
    r"lecture notes in (?:computer science|operations research)|"
    r"springer proceedings|lipics|ceur|neural information processing systems|"
    r"acm sustainability week|adaptive agents and multi-agents systems|"
    r"ieee global emerging technology blockchain forum)\b",
    re.IGNORECASE,
)
JOURNAL_SERIALS_WITH_PROCEEDINGS_OR_CONFERENCE_NAME = frozenset(
    {
        "Exploring Science Academic Conference Series",
        "Journal of Physics Conference Series",
        "Proceedings of the ACM on Measurement and Analysis of Computing Systems",
        "Proceedings of the IEEE",
        "Proceedings of the National Academy of Sciences",
        "Proceedings of the Royal Society A: Mathematical, Physical and Engineering Sciences",
        "Proceedings on Privacy Enhancing Technologies",
    }
)


def expected_record_errors(key: str, content: str, spec: dict) -> list[str]:
    csl = extract_csl_json(content)
    errors: list[str] = []
    errors.extend(archive_venue_errors(key, csl))
    if csl.get("type") != spec["type"]:
        errors.append(f"{key}: expected type {spec['type']!r}, got {csl.get('type')!r}")
    if "title" in spec:
        if csl.get("title") != spec["title"]:
            errors.append(
                f"{key}: expected title {spec['title']!r}, got {csl.get('title')!r}"
            )
        if f'title: "{spec["title"]}"' not in content:
            errors.append(f"{key}: frontmatter title disagrees with {spec['title']!r}")
        if f"# {spec['title']}\n" not in content:
            errors.append(f"{key}: H1 heading disagrees with {spec['title']!r}")
    authors = [
        a["literal"] if "literal" in a else (a.get("given"), a.get("family"))
        for a in contributors(csl)
    ]
    if authors != spec["authors"]:
        errors.append(f"{key}: expected authors {spec['authors']!r}, got {authors!r}")
    issued = (csl.get("issued") or {}).get("date-parts", [[None]])[0][0]
    if issued != spec["year"]:
        errors.append(f"{key}: expected year {spec['year']!r}, got {issued!r}")
    for field in (
        "container-title",
        "publisher",
        "genre",
        "volume",
        "issue",
        "page",
        "DOI",
        "archive",
        "archive_location",
    ):
        if field in spec and csl.get(field) != spec[field]:
            errors.append(
                f"{key}: expected {field}={spec[field]!r}, got {csl.get(field)!r}"
            )
    for forbidden_key in spec.get("forbidden_csl_keys", ()):
        if forbidden_key in csl:
            errors.append(f"{key}: forbidden CSL key {forbidden_key!r} present")
    for token in spec.get("forbidden_text", ()):
        if token in content:
            errors.append(f"{key}: forbidden text {token!r} present")
    for token in spec.get("required_text", ()):
        if token not in content:
            errors.append(f"{key}: required text {token!r} missing")
    return errors


def f18_record_errors(key: str, content: str) -> list[str]:
    return expected_record_errors(key, content, F18_EXPECTED_RECORDS[key])


def conference_type_errors(key: str, csl: dict) -> list[str]:
    if csl.get("type") != "article-journal":
        return []
    venue = (csl.get("container-title") or "").strip()
    if (
        venue
        and venue not in JOURNAL_SERIALS_WITH_PROCEEDINGS_OR_CONFERENCE_NAME
        and CONFERENCE_VENUE_RE.search(venue)
    ):
        return [
            f"{key}: conference-proceedings venue {venue!r} must not carry type 'article-journal'"
        ]
    return []


def test_f18_fourteen_reconciled_records():
    assert len(F18_EXPECTED_RECORDS) == 14
    records = _load_literature_records()
    errors: list[str] = []
    for key in F18_EXPECTED_RECORDS:
        errors.extend(f18_record_errors(key, records[f"{key}.md"]))
    assert errors == [], "\n".join(errors)


def test_f11_reconciled_records_and_readme_rows():
    assert len(F11_EXPECTED_RECORDS) == 7
    records = _load_literature_records()
    for stale_key in (
        "xin-2026-limit-order-book.md",
        "wong-2026-pricing-corporate-debt.md",
        "rozental-2026-essays-exchange-traded.md",
    ):
        assert stale_key not in records, (
            f"Stale Warwick thesis file still present: {stale_key}"
        )
    errors: list[str] = []
    for key, spec in F11_EXPECTED_RECORDS.items():
        errors.extend(expected_record_errors(key, records[f"{key}.md"], spec))
    assert errors == [], "\n".join(errors)

    readme = (LIT_DIR / "README.md").read_text(encoding="utf-8")
    assert (
        "The Execution Dilemma in Pessimistic Blockchains: Profitability XOR Fair Ordering"
        in readme
    )
    assert (
        "The Blockchain Execution Dilemma: Optimizing Revenue XOR Fair Ordering"
        not in readme
    )
    assert (
        "Possible way to make a very profitable 50 plus ish attack for pools?" in readme
    )
    assert "[geng-2015-limit-order-book](geng-2015-limit-order-book.md)" in readme
    assert (
        "[wong-2002-pricing-corporate-debt](wong-2002-pricing-corporate-debt.md)"
        in readme
    )
    assert (
        "[rozental-2019-essays-exchange-traded](rozental-2019-essays-exchange-traded.md)"
        in readme
    )


def test_conference_proceedings_are_not_typed_article_journal():
    errors: list[str] = []
    paper_conf_count = 0
    for name, content in _load_literature_records().items():
        csl = extract_csl_json(content)
        if csl.get("type") == "paper-conference":
            paper_conf_count += 1
        errors.extend(conference_type_errors(name.removesuffix(".md"), csl))
    assert errors == [], "\n".join(errors)
    assert paper_conf_count >= 166


def test_negative_rejects_f18_defects():
    records = _load_literature_records()
    burgos_bad = records["burgos-2014-computation-greeks-multilevel.md"].replace(
        '"type": "thesis"', '"type": "report"'
    )
    assert f18_record_errors("burgos-2014-computation-greeks-multilevel", burgos_bad)
    campbell_bad = records["campbell-1998-valuation-ratios.md"].replace(
        "Winter 1998", "inspected verbatim OpenAlex abstract"
    )
    assert f18_record_errors("campbell-1998-valuation-ratios", campbell_bad)
    hill_bad = records["hill-2022-reproducibility-simulations-high.md"].replace(
        '"type": "paper-conference"', '"type": "report"'
    )
    assert f18_record_errors("hill-2022-reproducibility-simulations-high", hill_bad)
    keller_bad = records["keller-2023-tailstorm-secure-fair.md"].replace(
        "5th Conference on Advances in Financial Technologies (AFT 2023), LIPIcs, Volume 282",
        "DROPS (Schloss Dagstuhl – Leibniz Center for Informatics)",
    )
    assert f18_record_errors("keller-2023-tailstorm-secure-fair", keller_bad)
    pugatsov_bad = records["pugatsov-2026-blockchain-execution-dilemma.md"].replace(
        "The Execution Dilemma in Pessimistic Blockchains: Profitability XOR Fair Ordering",
        "The Blockchain Execution Dilemma: Optimizing Revenue XOR Fair Ordering",
    )
    assert f18_record_errors("pugatsov-2026-blockchain-execution-dilemma", pugatsov_bad)


def test_negative_rejects_conference_typed_as_article_journal():
    for key, venue in (
        ("eyal-2015-miner-dilemma", "IEEE Symposium on Security and Privacy (S&P)"),
        ("garay-2017-bitcoin-backbone-protocol", "Lecture notes in computer science"),
        ("benedetti-2024-impact-layer-scalability", "CEUR Workshop Proceedings"),
        (
            "alberge-2025-survival-models-proper",
            "International Conference on Artificial Intelligence and Statistics",
        ),
    ):
        assert conference_type_errors(
            key, {"type": "article-journal", "container-title": venue}
        ), key
    assert not conference_type_errors(
        "lecun-1998-gradient-based-learning",
        {"type": "article-journal", "container-title": "Proceedings of the IEEE"},
    )


# ---- topical scope: non-core venues, venue-less records, and named exceptions

CORE_VENUE_RE = re.compile(
    # computing
    r"comp[u]t|cyber|software|inform[a]t|algorithm|programming|internet|network|"
    r"blockchain|crypto|bitcoin|ledger|distributed|sec[u]r|privacy|cloud|digital|"
    r"\bdata\b|electronic|machine|neural|intelligen|learning|parallel|simulat|"
    r"numeric|quantum (?:inform|science)|protocol|specification|cipher|haskell|"
    r"improvement proposals|bitcoin core|\barray\b|LIPIcs|"
    r"\b(?:ACM|IEEE|AFT|USENIX|AAAI|NDSS|CEUR)\b|"
    # economics and finance
    r"financ|econom|bank|monet|market|invest|account|business|negocios|asset|"
    r"\brisks?\b|capital|trading|pric(?:e|ing)|derivative|management|operation|"
    r"decision|logistics|portfolio|Federal Reserve|\b(?:NBER|OECD|IMF|FEDS)\b|"
    # statistics and mathematics
    r"statist|probab|stochastic|forecast|quantitative|mathemat|optimi[sz]|"
    r"uncertainty|monte carlo|bayes|bernoulli|\bSIAM\b|journal of complexity|"
    r"\bR Journal\b|"
    # energy
    r"energ|power|electric|solar|renewable|\bjoule\b",
    re.IGNORECASE,
)

# Named records kept in M1 under D-04 Option A (five energy-system works) and
# D-02 Option A (general cloud HPC) despite passing neither test D nor test T
# of the retrospective scope rule.
RETAINED_SCOPE_EXCEPTIONS = frozenset(
    {
        "charbonnier-2022-coordination-resources",
        "e-2026-generation-meteorological-data",
        "ghobadzadeh-2026-coalition-energy-grid",
        "ibrahimov-2026-driven-household-load",
        "olanrewaju-2024-engineering-solutions-data",
        "sharma-2019-high-performance-computing",
    }
)

# Reviewed one-line entries under the written scope rule of
# concept/PRIOR-ART-EVALUATION.md (section 1.1): D = direct domain,
# T = methodological transfer to P08-P10, and retained_exception = kept in M1
# under D-04 Option A or D-02 Option A despite passing neither test (allowed
# ONLY for RETAINED_SCOPE_EXCEPTIONS). Covers every screened record without a
# venue or outside CORE_VENUE_RE, plus all RETAINED_SCOPE_EXCEPTIONS.
CROSS_DISCIPLINARY_VENUES: dict[str, str] = {
    "ab-2025-analytic-estimation-parameters": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "abbiati-2020-global-sensitivity-analysis": "T: variance-based sensitivity analysis framework for simulation models (P08).",
    "abdo-2022-evolutionary-random-graph": "D: Bitcoin overlay and mining-network graph modeling of forks, difficulty, and resilience (P02).",
    "abraham-2016-solida-blockchain-protocol": "D: proof-of-work-augmented Byzantine blockchain consensus addressing selfish mining and transaction withholding (P02).",
    "abram-2020-democratising-blockchain-agency": "D: hybrid DAG-blockchain consensus for collective block construction, fair transaction pricing, and censorship resistance (P04).",
    "adadurov-2026-open-sealed-auction": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "adams-2024-layer-layer-not": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "agarwal-2018-etfs-increase-commonality": "D: ETFs, corporate debt, credit risk, or institutional financial channels (P07).",
    "aggarwal-2015-limits-arbitrage-case": "D: arbitrage limits, futures-spot basis, and institutional trading channels (P07).",
    "aggarwal-2019-structural-analysis-bitcoin": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "ahmadian-2026-minimal-superior-penalties": "T: strictly proper scoring rules and probabilistic forecast evaluation (P09).",
    "akkaya-2021-evaluation-cryptocurrency": "D: cryptocurrency payment-channel networks addressing blockchain transaction fees and privacy (P04).",
    "albieri-2025-effective-dimensionality-qmc": "T: randomized QMC for option Greeks (P08).",
    "allen-2022-evaluating-forecasts-high": "T: strictly proper scoring rules and probabilistic forecast evaluation (P09).",
    "almeida-2024-risk-premia-bitcoin": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "alpos-2025-bitcoin-ipc-scaling": "D: Bitcoin layer-1 settlement security and proof-of-stake layer-2 scaling subnets (P01).",
    "alpos-2026-censorship-resistant-sealed": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "alqithami-2026-autonomous-agents-standards": "D: autonomous-agent blockchain transaction-execution pipelines, standards, and adversarial execution risks (P04).",
    "alsahan-2020-local-bitcoin-network": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "alves-2013-structure-resilience-european": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "alzayat-2021-modeling-coordinated-p2p": "D: efficiency and latency inequality in P2P and coordinated proof-of-work mining pools (P02).",
    "anchuri-2026-priority-gas-auction": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "anguiano-2025-technical-analysis-meets": "D: digital-asset financial markets and Bitcoin return predictability (P07).",
    "anon-2024-bitcoin-pricing-analysis": "D: Bitcoin price dynamics, market volatility, and network-difficulty regression modeling (P03).",
    "appiah-2025-game-theoretic-analysis": "D: transaction fees, fee-market mechanisms, or blockspace (P04).",
    "aronoff-2024-targeted-nakamoto-bitcoin": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "aronoff-2026-model-estimation-bitcoin": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "ashish-2026-impact-bitcoin-etf": "D: ETFs, corporate debt, credit risk, or institutional financial channels (P07).",
    "atzori-2017-blockchain-technology-state": "D: blockchain governance and its structure (P02).",
    "aufiero-2026-cryptocurrencies-balance": "D: institutional channels, treasuries, funds, credit, or their regulation (P07).",
    "aumayr-2025-optimal-reward-allocation": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "avarikioti-2019-bitcoin-security-temporary": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "azzini-2020-monte-carlo-estimators": "T: variance-based global sensitivity analysis and Sobol or Shapley estimators (P08).",
    "b-2026-role-measurement-practices": "T: empirical replicability, measurement practices, or citation validity (P10).",
    "b10c-2021-miningpool-observer-template-attribution": "D: mining pools, selfish mining, or network attacks (P02).",
    "bach-2026-learning-probabilistic-filters": "T: strictly proper scoring rules and probabilistic forecast evaluation (P09).",
    "bagnulo-2025-pooling-liquidity-pools": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "bahack-2013-theoretical-bitcoin-attacks": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "bahagia-2025-advancements-communication": "D: blockchain and AI technologies for decentralized renewable energy systems (P03).",
    "bahrani-2024-resonance-transaction-fees": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "bai-2025-determining-blockchain-timing": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "bailey-2024-attack-via-difficulty": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "baldacci-2021-optimal-incentives-limit": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "ballester-2018-sobol-tensor-trains": "T: Sobol index estimators and surrogates (P08).",
    "ballester-2022-computing-sobol-indices": "T: Sobol index estimators and surrogates (P08).",
    "bansal-2026-pirannn-random-feature": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "bar-2025-proof-work-external": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "barakbayeva-2026-achieving-efficiency": "D: transaction fees, fee-market mechanisms, or blockspace (P04).",
    "bartuska-2023-double-loop-randomized": "T: quasi-Monte Carlo point sets, scrambling, or variance-reduction estimators (P08).",
    "bartuska-2026-median-randomized-quasi": "T: quasi-Monte Carlo point sets, scrambling, or variance-reduction estimators (P08).",
    "barzykin-2019-optimal-vwap-execution": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "barzykin-2026-optimal-execution-passive": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "bayer-2014-functional-limit-theorem": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "bayer-2024-quasi-monte-carlo": "T: quasi-Monte Carlo point sets, scrambling, or variance-reduction estimators (P08).",
    "bechler-2014-optimal-execution-dynamic": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "bellani-2021-non-average-price": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "ben-2026-replication-framework-research": "T: replication and research-integrity practice that protects planned tests (P10).",
    "benedetti-2022-pow-less-bitcoin": "D: proof-of-authority consensus alternative replacing Bitcoin proof-of-work machinery (P01).",
    "bentov-2016-bitcoin-beacon": "D: Bitcoin-based publicly verifiable randomness beacon and adversarial-budget security (P01).",
    "bernardi-2020-bayesian-econometrics": "D: Bayesian econometric methods for macro-finance and financial markets (P07).",
    "bertrand-2026-reproducible-requires": "T: pseudorandom number generation and reproducible randomness (P10).",
    "bettels-2022-multinomial-backtesting-risk": "T: Value-at-Risk, Expected Shortfall, and tail-risk backtesting methods (P09).",
    "bianchetti-2015-pricing-risk-management": "T: variance-based global sensitivity analysis and Sobol or Shapley estimators (P08).",
    "bieganowski-2026-explainable-patterns": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "bilokon-2022-quasi-monte-carlo": "T: quasi-Monte Carlo point sets, scrambling, or variance-reduction estimators (P08).",
    "bissias-2017-bobtail-proof-work": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "bissias-2019-bonded-mining-difficulty": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "bissias-2020-pricing-security-proof": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "blair-2016-modeling-approaches-optimal": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "blake-2026-merged-bitcoin-proof": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "blondeel-2021-improving-rate-convergence": "T: rate improvement for quasi-Monte Carlo expectations (P08).",
    "bolonhez-2022-core-quota-allocation": "D: proof-of-work consensus design or security (P01).",
    "bonneel-2026-perfectly-equidistributed": "T: quasi-Monte Carlo point sets, scrambling, or variance-reduction estimators (P08).",
    "borras-2026-revaluation-bitcoin-miners": "D: economics, energy use, or demand response of cryptocurrency mining (P03).",
    "bouchaud-2010-endogenous-dynamics-markets": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "boyarchenko-2019-static-semi-static": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "boyarchenko-2023-alternative-models-double": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "br-2009-reliability-sufficiency-proper": "T: proper-score decomposition and forecast verification method (P09).",
    "brier-1950-verification-forecasts-terms": "T: proper-score decomposition and forecast verification method (P09).",
    "brigham-2026-splitting-stability-modified": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "brugger-2014-parallel-random-number": "T: pseudorandom number generation and its statistical quality (P10).",
    "buchholz-2022-low-variance-estimation": "T: quasi-Monte Carlo point sets, scrambling, or variance-reduction estimators (P08).",
    "bundi-2026-optimal-block-time": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "burgos-2014-computation-greeks-multilevel": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "cai-2026-comparison-efficient-path": "T: path generation and variance reduction with Sobol points (P08).",
    "cai-2026-estimation-inference-joint": "T: Value-at-Risk, Expected Shortfall, and tail-risk backtesting methods (P09).",
    "calimani-2020-simulating-fire-sales": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "camargo-2023-managing-write-access": "D: credit-based write-access control replacing token fees in leaderless DAG-based blockchains (P04).",
    "capponi-2021-market-making-stochastic": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "capponi-2022-evolution-blockchain-lit": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "capponi-2023-decentralized-finance-risks": "D: decentralized-finance protocols, smart-contract transactions, frontrunning, and systemic risks (P04).",
    "capponi-2026-auctioning-time-mitigate": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "capponi-2026-viability-blockchain-markets": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "carollo-2011-trading-activity-price": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "cha-2026-nest-stale-robust": "D: ETFs, corporate debt, credit risk, or institutional financial channels (P07).",
    "chaliasos-2025-unaligned-incentives": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "chang-2020-share-withholding-attack": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "chaouch-2026-conditional-extreme-market": "T: Value-at-Risk, Expected Shortfall, and tail-risk backtesting methods (P09).",
    "chapp-2017-study-impact-non": "T: floating-point arithmetic accuracy and numerical reproducibility (P10).",
    "charbonnier-2022-coordination-resources": "retained_exception: kept in M1 P03 under D-04 Option A; grid-edge distributed energy coordination taxonomy without a mining, blockchain, market, or datacenter link.",
    "charteris-2014-does-law-one": "D: institutional channels, treasuries, funds, credit, or their regulation (P07).",
    "chaudhary-2026-detection-synchronized-data": "D: computing and power infrastructure of AI datacenters or HPC systems (P03).",
    "chawla-2025-comparative-backtesting-value": "T: Value-at-Risk and Expected Shortfall backtest comparison (P09).",
    "chen-2018-efficient-method-variance": "T: Sobol index estimators and surrogates (P08).",
    "chen-2018-pricing-cryptocurrency-options": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "chen-2022-volatility-movement-bitcoin": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "chen-2026-diagnostic-analytics-framework": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "chen-2026-diffusion-quasi-monte": "T: quasi-Monte Carlo point sets, scrambling, or variance-reduction estimators (P08).",
    "chen-2026-electricity-demand-grid": "D: computing and power infrastructure of datacenters (P03).",
    "cheng-2018-new-hybrid-consensus": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "cimini-2016-entangling-credit-funding": "D: market microstructure, liquidity, price impact, or contagion (P06).",
    "cocco-2016-modeling-simulation-economics": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "cont-2003-financial-modeling-jump": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "courtois-2013-unreasonable-fundamental": "D: economics, energy use, or demand response of cryptocurrency mining (P03).",
    "courtois-2014-subversive-miner-strategies": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "damblin-2021-adaptive-use-replicated": "T: Sobol index estimators and surrogates (P08).",
    "datcu-2020-chaos-cryptographic-pseudo": "T: pseudorandom number generation and its statistical quality (P10).",
    "deng-2020-option-pricing-two": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "detlefsen-2005-hedging-exotic-options": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "dilley-2016-strong-federations-blockchain": "D: blockchain transaction processing across a Byzantine-robust federation (P02).",
    "dubrovsky-2019-optical-proof-work": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "dwivedi-2024-novel-classification-attacks": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "e-2026-generation-meteorological-data": "retained_exception: kept in M1 P03 under D-04 Option A; solar PV generation forecasting without a mining, blockchain, market, or datacenter link.",
    "ehre-2020-global-sensitivity-analysis": "T: Sobol index estimators and surrogates (P08).",
    "emmanuel-2025-analyzing-bitcoin-inflation": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "entezari-2024-quantifying-impact-risk": "D: electricity-market price volatility and regime-switching GARCH modeling (P05).",
    "eyal-2015-bitcoin-scalable-blockchain": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "farzulla-2026-asri-aggregated-systemic": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "fel-2021-look-variance-efficient": "T: variance-based global sensitivity analysis and Sobol or Shapley estimators (P08).",
    "ferdous-2020-blockchain-consensus-survey": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "filippi-2020-blockchain-confidence-machine": "D: blockchain governance and its structure (P02).",
    "fissler-2015-expected-shortfall-jointly": "T: Value-at-Risk, Expected Shortfall, and tail-risk backtesting methods (P09).",
    "friederichs-2012-forecast-verification": "T: verification of probabilistic and ensemble forecasts (P09).",
    "gafni-2022-discrete-bayesian-transaction": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "geng-2015-limit-order-book": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "ghobadzadeh-2026-coalition-energy-grid": "retained_exception: kept in M1 P03 under D-04 Option A; residential smart-home energy coalition management without a mining, blockchain, market, or datacenter link.",
    "giebel-2026-quantitative-risk-assessment": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "ginzburg-2024-leveraging-bitcoin-mining": "D: economics, energy use, or demand response of cryptocurrency mining (P03).",
    "giungato-2017-current-trends-bitcoins": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "goessling-2018-probabilistic-verification": "T: verification of probabilistic and ensemble forecasts (P09).",
    "gogol-2025-when-priority-fails": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "gonzalez-2021-factors-determining-maximum": "D: economics, energy use, or demand response of cryptocurrency mining (P03).",
    "greenberg-2009-how-citation-distortions": "T: publication and citation bias in evidence selection (P10).",
    "grunspan-2018-profitability-selfish-mining": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "grunspan-2018-profitability-stubborn": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "grunspan-2018-profitability-trailing": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "gualdi-2016-statistically-validated-risk": "D: market microstructure, liquidity, price impact, or contagion (P06).",
    "guo-2022-bitcoin-latency-security": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "guru-2023-survey-consensus-protocols": "D: mining pools, selfish mining, or network attacks (P02).",
    "hamadou-2026-digital-evidence-acquisition": "D: mining pools, selfish mining, or network attacks (P02).",
    "hamill-2001-interpretation-rank-histograms": "T: verification of probabilistic and ensemble forecasts (P09).",
    "hansen-2012-choice-sample-split": "T: forecast evaluation, sample-split choice, or predictive accuracy assessment (P09).",
    "hasan-2024-unified-analytical-modeling": "D: market microstructure, liquidity, price impact, or contagion (P06).",
    "helou-2023-physical-economic-viability": "D: economics, energy use, or demand response of cryptocurrency mining (P03).",
    "hemri-2020-how-create-operational": "T: verification of probabilistic and ensemble forecasts (P09).",
    "herrero-2017-quantum-random-number": "T: pseudorandom number generation and its statistical quality (P10).",
    "higham-2002-accuracy-stability-numerical": "T: floating-point arithmetic accuracy and numerical reproducibility (P10).",
    "hirsch-2026-probabilistic-forecasting-day": "T: forecast evaluation, sample-split choice, or predictive accuracy assessment (P09).",
    "houy-2014-economics-bitcoin-transaction": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "hu-2023-novel-bribery-mining": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "huang-2022-predictive-performance-ensemble": "T: verification of probabilistic and ensemble forecasts (P09).",
    "huang-2022-valuation-european-style": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "iba-2023-bitcoin-carbon-footprint": "D: energy and carbon footprint of proof-of-work mining (P01).",
    "ibrahimov-2026-driven-household-load": "retained_exception: kept in M1 P03 under D-04 Option A; household electricity load forecasting survey without a mining, blockchain, market, or datacenter link.",
    "ioannidis-2005-why-most-published": "T: replication and research-integrity practice that protects planned tests (P10).",
    "jab-2023-energy-cost-efficiency": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "jordan-2016-scoringrules-scoring-rules": "T: strictly proper scoring rules and probabilistic forecast evaluation (P09).",
    "jumbe-2022-credit-risk-assessment": "D: institutional channels, treasuries, funds, credit, or their regulation (P07).",
    "jun-2020-vectorization-random-number": "T: pseudorandom number generation and its statistical quality (P10).",
    "jung-2024-proof-work-random": "D: proof-of-work consensus design or security (P01).",
    "kaiser-2018-looming-threat-china": "D: concentration, energy footprint, and economics of Bitcoin mining (P03).",
    "kamronnaher-2024-estimating-value-risk": "T: Value-at-Risk, Expected Shortfall, and tail-risk backtesting methods (P09).",
    "kelechi-2020-artificial-intelligence-tool": "D: computing and power infrastructure of datacenters (P03).",
    "klonsky-2024-campbell-law-explains": "T: replication and research-integrity practice that protects planned tests (P10).",
    "kokoris-2016-enhancing-bitcoin-security": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "konakli-2016-global-sensitivity-analysis": "T: Sobol index estimators and surrogates (P08).",
    "kong-2026-spot-bitcoin-etf": "D: institutional channels, treasuries, funds, credit, or their regulation (P07).",
    "kontani-2024-integrating-variable-energy": "D: renewable power purchase agreements and flexible supply for data centers (P03).",
    "korbmacher-2023-replication-crisis-has": "T: replication and research-integrity practice that protects planned tests (P10).",
    "kri-2015-what-are-main": "D: fundamental, speculative, and technical drivers of Bitcoin prices via wavelet coherence (P03).",
    "kucherenko-2017-different-numerical-main": "T: Sobol index estimators and surrogates (P08).",
    "kucherenko-2017-sobol-indices-problems": "T: Sobol index estimators and surrogates (P08).",
    "kucherenko-2018-quantile-global-measures": "T: Sobol index estimators and surrogates (P08).",
    "kuznetsov-2025-machine-learning-analytics": "D: market microstructure, liquidity, price impact, or contagion (P06).",
    "lang-2026-sensitivity-machine-learned": "T: strictly proper scoring rules and probabilistic forecast evaluation (P09).",
    "lange-2019-estimating-contingent-credit": "D: institutional channels, treasuries, funds, credit, or their regulation (P07).",
    "law-2015-simulation-modeling-analysis": "T: discrete-event simulation methodology (P10).",
    "lee-2020-dynamics-aggressive-order": "D: market microstructure, liquidity, price impact, or contagion (P06).",
    "lee-2025-hybrid-hydropower-mining": "D: power systems and flexible demand that host mining load (P03).",
    "lee-2026-bitcoin-after-block": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "lee-2026-liquidity-volatility-etf": "D: ETFs, corporate debt, credit risk, or institutional financial channels (P07).",
    "lehar-2020-miner-collusion-bitcoin": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "lewenberg-2015-bitcoin-mining-pools-cooperative": "D: mining pools, selfish mining, or network attacks (P02).",
    "lewis-2023-permissionless-consensus": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "li-2018-blockchain-queueing-theory": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "li-2021-new-theoretical-framework": "D: mining pools, selfish mining, or network attacks (P02).",
    "li-2024-prediction-enhanced-monte": "T: unbiased Monte Carlo simulation variance reduction via control variates (P10).",
    "li-2025-bribery-stubborn-mining": "D: mining pools, selfish mining, or network attacks (P02).",
    "lin-2023-proof-work-proof": "D: proof-of-work consensus design or security (P01).",
    "liu-2019-option-pricing-jump": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "liu-2019-survey-applications-game": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "liu-2021-research-advances-powered": "D: computing and power infrastructure of datacenters (P03).",
    "liu-2023-there-more-bitcoin": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "lockhart-2025-betting-everything": "D: institutional channels, treasuries, funds, credit, or their regulation (P07).",
    "lvarez-2022-improving-statistical-pseudo": "T: pseudorandom number generation and its statistical quality (P10).",
    "macpherson-2023-adversarial-blockchain": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "majumder-2025-econometric-analysis-large": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "majumder-2026-hashprice-moderates-demand": "D: economics, energy use, or demand response of cryptocurrency mining (P03).",
    "mancino-2026-sok-evolution-maximal": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "mardiansyah-2022-simblock-simulator-level": "D: proof-of-work consensus design or security (P01).",
    "mason-2008-understanding-forecast": "T: proper-score decomposition and forecast verification method (P09).",
    "mazorra-2026-timing-games-probabilistic": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "mohan-2024-blockchains-mev-knapsack": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "morgan-2021-spacefillr-space-filling": "T: quasi-Monte Carlo point sets, scrambling, or variance-reduction estimators (P08).",
    "moroz-2020-double-spend-counterattacks": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "mostafa-2020-bitcoin-blockchain-peer": "D: mining pools, selfish mining, or network attacks (P02).",
    "motepalli-2023-sok-decentralized-rollups": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "n-2025-predictors-citation-rates": "T: publication and citation bias in evidence selection (P10).",
    "oecd-2024-global-debt-report": "D: ETFs, corporate debt, credit risk, or institutional financial channels (P07).",
    "okonkwo-2026-beyond-value-risk": "T: Value-at-Risk, Expected Shortfall, and tail-risk backtesting methods (P09).",
    "okorie-2024-electricity-cryptocurrency": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "olanrewaju-2024-engineering-solutions-data": "retained_exception: kept in M1 P03 under D-04 Option A; clean-energy data analytics review without a mining, blockchain, market, or datacenter link.",
    "page-2021-prisma-2020-statement": "T: systematic-review reporting standard used for this corpus (P10).",
    "pagnotta-2018-equilibrium-valuation-bitcoin": "D: equilibrium valuation and economics of Bitcoin and proof-of-work mining (P03).",
    "pahari-2026-there-will-spam": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "pan-2017-etf-arbitrage-liquidity": "D: ETFs, corporate debt, credit risk, or institutional financial channels (P07).",
    "papadopoulos-2018-truth-web-mining": "D: economics, energy use, or demand response of cryptocurrency mining (P03).",
    "parvin-2025-blockchain-technology": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "paschoalin-2026-multi-memory-approach": "T: pseudorandom number generation and its statistical quality (P10).",
    "pasupuleti-2026-physics-informed-learning": "D: market microstructure, liquidity, price impact, or contagion (P06).",
    "piet-2022-extracting-godl-sic": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "pinto-2025-high-frequency-dynamics": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "pircher-2025-repowering-hydro-improving": "D: economics, energy use, or demand response of cryptocurrency mining (P03).",
    "polcumpally-2024-blockchain-governance": "D: blockchain governance and its structure (P02).",
    "pontiggia-2026-pathwise-roughness-bitcoin": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "pop-2018-blockchain-decentralized-demand": "D: blockchain-based demand-response transactions in smart energy grids (P03).",
    "razavi-2016-new-framework-comprehensive": "T: global sensitivity analysis method tested on environmental models (P08).",
    "reddy-2026-xwind-cross-site": "D: computing and power infrastructure of AI datacenters or HPC systems (P03).",
    "reijers-2018-now-code-runs": "D: blockchain governance and its structure (P02).",
    "rico-2023-models-used-characterise": "D: systematic review of analytical and empirical models of blockchain architectures and economic threats (P04).",
    "rodarmor-2024-ordinals-runes-protocol-spec": "D: transaction fees, fee-market mechanisms, or blockspace (P04).",
    "romiti-2019-deep-dive-bitcoin": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "rosenfeld-2011-analysis-bitcoin-pooled": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "rosenfeld-2014-analysis-hashrate-double": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "rosolem-2012-fully-multiple-criteria": "T: global sensitivity analysis method tested on environmental models (P08).",
    "roughgarden-2020-transaction-fee-mechanism": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "rozental-2019-essays-exchange-traded": "D: ETFs, corporate debt, credit risk, or institutional financial channels (P07).",
    "rudd-2022-100-important-questions": "D: economics, energy use, or demand response of cryptocurrency mining (P03).",
    "rudd-2023-bitcoin-its-energy": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "rukhiran-2024-sustainable-optimizing-proof": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "s-2025-fast-pick-freeze": "T: Sobol index estimators and surrogates (P08).",
    "sahoo-2026-crypto-derivatives-markets": "D: price, volatility, jump-diffusion, or derivatives modeling of financial and crypto markets (P05).",
    "sakurai-2025-fiberpool-leveraging-multiple": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "sarkodie-2023-assessment-bitcoin-carbon": "D: energy and carbon footprint of proof-of-work mining (P01).",
    "sayeed-2019-assessing-blockchain-consensus": "D: mining pools, selfish mining, or network attacks (P02).",
    "scheuerer-2015-variogram-proper-scoring": "T: verification of probabilistic and ensemble forecasts (P09).",
    "scoleri-2021-application-quasi-monte": "T: randomized QMC for option Greeks (P08).",
    "sevim-2026-signals-spoils-speculative": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "shao-2026-pricing-settlement-priority": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "sharma-2019-high-performance-computing": "retained_exception: kept in M1 P03 under D-02 Option A; general cloud high-performance computing architecture without a mining, blockchain, market, or AI-datacenter link.",
    "sharma-2026-decoding-market-voices": "D: market microstructure, liquidity, price impact, or contagion (P06).",
    "siddiqui-2020-bitcoinf-achieving-fairness": "D: transaction fees, fee-market mechanisms, or blockspace (P04).",
    "solat-2016-zeroblock-timestamp-free": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "sompolinsky-2016-bitcoin-security-model": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "spurr-2020-challenging-practical-features": "D: blockchain governance and its structure (P02).",
    "stepanova-2024-current-analysis-mining": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "strehle-2021-exclusive-mining-blockchain": "D: proof-of-work consensus design or security (P01).",
    "su-2020-dynamic-sentiment-spillovers": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "sun-2022-spatial-analysis-global": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "sun-2026-towards-robust-blockchain": "D: proof-of-work consensus design or security (P01).",
    "surineni-2017-performance-accuracy-trade": "T: floating-point arithmetic accuracy and numerical reproducibility (P10).",
    "sz-2017-when-null-hypothesis": "T: replication and research-integrity practice that protects planned tests (P10).",
    "sza-2019-strongchain-transparent-proof": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "t-2011-anomalous-price-impact": "D: market microstructure, liquidity, price impact, or contagion (P06).",
    "tang-2026-structural-impact-bitcoin": "D: market microstructure, liquidity, price impact, or contagion (P06).",
    "tao-2026-beyond-energy-semiconductor": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "tas-2022-babylon-reusing-bitcoin": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "teerachannarong-2019-does-introduction": "D: ETFs, corporate debt, credit risk, or institutional financial channels (P07).",
    "tripathi-2022-empirical-analysis-potential": "D: institutional channels, treasuries, funds, credit, or their regulation (P07).",
    "valastro-2024-did-superbowl-curse": "D: institutional channels, treasuries, funds, credit, or their regulation (P07).",
    "veiga-2021-kernel-anova-decomposition": "T: variance-based global sensitivity analysis and Sobol or Shapley estimators (P08).",
    "velick-2023-renewable-energy-transition": "D: economics, energy use, or emissions of cryptocurrency mining (P03).",
    "venkatesan-2024-blockchain-security-hybrid": "D: proof-of-work consensus design or security (P01).",
    "vogginger-2024-neuromorphic-hardware-data": "D: computing and power infrastructure of AI datacenters or HPC systems (P03).",
    "vranken-2017-sustainability-bitcoin": "D: energy and carbon footprint of proof-of-work mining (P01).",
    "vrugt-2024-distribution-model-evaluation": "T: elicitability and proper scoring rules applied to hydrographs (P09).",
    "vyzovitis-2020-gossipsub-attack-resilient": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "wang-2007-three-essays-corporate": "D: ETFs, corporate debt, credit risk, or institutional financial channels (P07).",
    "webster-2023-handbook-price-impact": "D: market microstructure, price impact, fire-sale liquidation, or systemic risk (P06).",
    "wessel-2025-improving-probabilistic-wind": "T: verification of probabilistic and ensemble forecasts (P09).",
    "westland-2021-trade-informativeness": "D: market microstructure, liquidity, price impact, or contagion (P06).",
    "wijewardhana-2024-examining-attacks-proof": "D: mining pools, selfish or bribery mining, or blockchain network attacks (P02).",
    "williams-2026-power-flexible-data": "D: computing and power infrastructure of AI datacenters or HPC systems (P03).",
    "wong-2002-pricing-corporate-debt": "D: ETFs, corporate debt, credit risk, or institutional financial channels (P07).",
    "wright-2026-pool-operator-concentration": "D: mining pools, selfish mining, or network attacks (P02).",
    "xu-2026-ghostcite-large-scale": "T: empirical replicability, measurement practices, or citation validity (P10).",
    "yang-2026-valuation-engines-market": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "yao-2018-incentive-analysis-some": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "yarandi-2026-uncertainty-aware-transactive": "D: power systems and flexible demand that host mining load (P03).",
    "yeboah-2026-cryptocurrency-integration": "D: institutional channels, treasuries, funds, credit, or their regulation (P07).",
    "yemi-2026-assessing-itcoin-viability": "D: digital-asset financial markets, Bitcoin safe-haven dynamics, and equity-index correlations (P07).",
    "yi-2023-market-efficiency-cryptocurrency": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "yiu-2021-overview-forks-coordination": "D: forks, decentralized consensus, and coordination in blockchain development (P02).",
    "yli-2016-where-current-research": "D: blockchain governance and its structure (P02).",
    "yu-2018-design-implementation-evaluation": "D: blockchain-enabled multi-energy transaction infrastructure (P03).",
    "yue-2023-event-analysis-bitcoin": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "zeng-2019-seele-new-anti": "D: proof-of-work consensus, difficulty adjustment, or mining security (P01).",
    "zhang-2022-sok-blockchain-decentralization": "D: taxonomy and entropy/HHI quantification of blockchain consensus, network, governance, and transaction decentralization (P04).",
    "zhang-2023-examining-green-finance": "D: institutional channels, treasuries, funds, credit, or their regulation (P07).",
    "zhang-2023-option-pricing-fractional": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "zhang-2023-survey-deep-learning": "D: survey of deep-learning models for cryptocurrency price prediction, trading, and digital-asset markets (P01).",
    "zhang-2023-understand-waiting-time": "D: blockchain transaction fees, mempool queues, rollups, or MEV auctions (P04).",
    "zhang-2024-forward-starting-option": "D: price, volatility, and jump-diffusion models of traded assets (P05).",
    "zhang-2026-carbon-aware-compute": "D: computing and power infrastructure of AI datacenters or HPC systems (P03).",
    "zouari-2026-landauer-economic-temperature": "D: transaction fees, fee-market mechanisms, or blockspace (P04).",
}


def _screened_venues() -> dict[str, str]:
    venues = {}
    for name, content in _load_literature_records().items():
        if not re.search(r"Pillar `P\d+`", content):
            continue
        if 'last_verified: "2026-12-27"' in content:
            continue
        venue = (extract_csl_json(content).get("container-title") or "").strip()
        venues[name.removesuffix(".md")] = venue
    return venues


def unjustified_venues(venues: dict[str, str], justified: dict[str, str]) -> list[str]:
    return sorted(
        key
        for key, venue in venues.items()
        if not CORE_VENUE_RE.search(venue) and key not in justified
    )


def scope_justification_errors(
    venues: dict[str, str],
    justified: dict[str, str],
    retained_exceptions: frozenset[str] = RETAINED_SCOPE_EXCEPTIONS,
) -> list[str]:
    errors: list[str] = []
    for key in unjustified_venues(venues, justified):
        errors.append(f"{key}: missing scope justification (venue={venues[key]!r})")
    for key in sorted(retained_exceptions):
        if key not in venues:
            errors.append(f"{key}: retained exception missing from screened corpus")
            continue
        reason = justified.get(key)
        if reason is None:
            errors.append(f"{key}: retained exception missing from justification map")
        elif not re.fullmatch(r"retained_exception: .{20,}\.", reason):
            errors.append(
                f"{key}: retained exception must carry 'retained_exception:' mark, not {reason!r}"
            )
    for key, reason in sorted(justified.items()):
        if key not in venues:
            errors.append(f"{key}: stale entry not in screened corpus")
            continue
        if key in retained_exceptions:
            continue
        if reason.startswith("retained_exception:"):
            errors.append(
                f"{key}: 'retained_exception:' mark is allowed only for RETAINED_SCOPE_EXCEPTIONS"
            )
        elif CORE_VENUE_RE.search(venues[key]):
            errors.append(f"{key}: stale justification for core venue {venues[key]!r}")
        elif not re.fullmatch(r"[DT]: .{20,}\.", reason):
            errors.append(f"{key}: invalid justification format {reason!r}")
    return errors


def test_venues_outside_core_disciplines_are_justified():
    assert len(RETAINED_SCOPE_EXCEPTIONS) == 6
    venues = _screened_venues()
    assert len(venues) == 1112
    assert sum(1 for venue in venues.values() if not venue) == 176
    errors = scope_justification_errors(venues, CROSS_DISCIPLINARY_VENUES)
    assert errors == [], "\n".join(errors)


def test_negative_rejects_unjustified_off_domain_venue():
    venues = {
        "new-record": "Journal of Marine Mammal Science",
        "new-venueless": "",
    }
    assert unjustified_venues(venues, CROSS_DISCIPLINARY_VENUES) == [
        "new-record",
        "new-venueless",
    ]


def test_negative_rejects_misjustified_or_unauthorized_scope_exceptions():
    venues = _screened_venues()
    for key in sorted(RETAINED_SCOPE_EXCEPTIONS):
        claimed_pass = {
            **CROSS_DISCIPLINARY_VENUES,
            key: "D: power systems and flexible demand that host mining load (P03).",
        }
        assert scope_justification_errors(venues, claimed_pass), key
        omitted = {k: v for k, v in CROSS_DISCIPLINARY_VENUES.items() if k != key}
        assert scope_justification_errors(venues, omitted), key

    unauthorized = {
        **CROSS_DISCIPLINARY_VENUES,
        "abbiati-2020-global-sensitivity-analysis": (
            "retained_exception: unauthorized exception mark on a non-listed work."
        ),
    }
    assert scope_justification_errors(venues, unauthorized)


# ---- reviewed author lists: record key and digest of its names

REVIEWED_AUTHOR_DIGESTS = """\
ab-2025-analytic-estimation-parameters 3df39894fad5
abbiati-2020-global-sensitivity-analysis a90c48a9676f
abdelhamid-2024-review-blockchain-current 7eb481212b66
abdellah-2021-density-estimation-quasi 511e43f47b92
abdo-2022-evolutionary-random-graph 3f80e1ab9708
abraham-2016-solida-blockchain-protocol 51f009e75ad8
abram-2020-democratising-blockchain-agency 3b30d43d100c
acerbi-2014-backtesting-expected-shortfall 1fc12c73949b
acerbi-2023-backtestability-ridge-backtest 4d3596131428
ackermann-2022-self-exciting-price 8a684d7b4d93
adadurov-2026-open-sealed-auction c4a5f471fdc5
adams-2024-layer-layer-not 420be97c648c
agapova-2025-etfs-price-volatility 570c72656cfe
agarwal-2018-etfs-increase-commonality 1623d07e7dd2
agazzotti-2025-calibration-option-pricing 7cfce1f30afa
aggarwal-2015-limits-arbitrage-case e8c6dcf1dca1
aggarwal-2019-structural-analysis-bitcoin 9fa32ff43e7e
ahlip-2018-semi-analytical-option c162e9a0b8db
ahmadian-2026-minimal-superior-penalties 0761a0527b96
ahmed-2024-cryptocurrency-volatility aeca66e5fb1d
ahmed-2024-robust-drivers-cryptocurrency ccd8cb7aa1af
akbar-2021-distributed-hybrid-double 676b417e8670
akkaya-2021-evaluation-cryptocurrency 8ce8c1b6cf25
alangot-2020-decentralized-lightweight a31be9c0ec8f
alberge-2025-survival-models-proper 1d7f73e054bc
albers-2021-fragmentation-price-formation 39aeab32e3b7
albieri-2025-effective-dimensionality-qmc d97259500761
albrecher-2021-profitability-selfish-ruin 9a011c72866a
albrecher-2024-empirical-risk-analysis a0541008ebd0
aldamen-2012-governance-default-risk a6a3d99bd8c0
alexander-2019-critical-investigation-data d8e29d8b6f58
alexander-2020-price-discovery-bitcoin 21e0ca03cf53
alexander-2022-evaluating-discrimination 1b7196d5210c
alexander-2023-assessing-accuracy-weighted d8e29d8b6f58
alexander-2025-price-discovery-efficiency 2c25286f3eba
alfonsi-2010-optimal-trade-execution e1559f811a0c
algieri-2026-dance-markets-unveiling 842ef41b5c9c
alharby-2020-blocksim-extensible-tool babe56f851f4
alipanahloo-2024-maximum-extractable-value d1f98db93daa
alitab-2019-realized-volatility-approach 548867c6d91d
allen-2021-survey-fintech-research 2955b4fca029
allen-2022-evaluating-forecasts-high 8d920b0cf478
almeida-1989-feedback 650fe063c7e7
almeida-2024-risk-premia-bitcoin 8a062e453917
almgren-2001-optimal-execution-portfolio 0dbd3cf05643
alpos-2025-bitcoin-ipc-scaling c67bfd9c8ec8
alpos-2026-censorship-resistant-sealed 42e0b0f89511
alqithami-2026-autonomous-agents-standards d3ebe06be92c
alsahan-2020-local-bitcoin-network d5f183ad1996
alston-2022-blockchain-networks-orders 7636f882489f
alves-2013-structure-resilience-european 9e304bbb3d31
alzayat-2021-modeling-coordinated-p2p 9cc14c2b7465
amendola-2026-combining-value-risk 9ed15ae575b4
amiram-2022-coins-bombs-predictive d042bb76c290
anchuri-2026-priority-gas-auction 27d33f3d0de7
andersen-2016-fire-sales-house 0d9f0c41a994
andoni-2018-blockchain-technology-energy bca10839dd6b
andral-2026-combining-normalizing-flows 6cee9b058383
andriychuk-2025-cryptocurrency-volatility 891f78f833f4
angerer-2025-order-book-liquidity 53a0041d54da
angeris-2024-multidimensional-blockchain 46182346d031
anguiano-2025-technical-analysis-meets 3801f9edf1ab
anon-2024-bitcoin-pricing-analysis b89468fd37fc
anon-2025-randomized-quasi-monte 7a064dc7c463
ante-2024-time-varying-bidirectional 8432095ada6c
antunes-2024-reproducibility-replicability 1253cb8708d4
antunes-2025-statistical-quality-number c2ee9b75c1f8
apa-style b3887ccbfba0
apache-license 56bb9d1306a8
apostolaki-2017-hijacking-bitcoin-routing c4ccf6b5879f
appendino-2023-crypto-assets-cbdcs 483c0592d38d
appiah-2025-game-theoretic-analysis b266e0c43015
aquilina-2023-sharks-dark-quantifying e2cb6d45b947
arali-2024-efficient-secure-blockchain 336b0a3d8784
ardia-2018-forecasting-risk-markov 62c0661a7bf0
ardia-2019-downside-risk-evaluation 9bd67d49eeaf
argyropoulos-2019-backtesting-var-glass ecf36bcacbca
arnold-2022-policy-learning-evaluation c4ab45534363
arnold-2024-decompositions-mean-continuous f74bb0ca8a69
arnosti-2022-bitcoin-natural-oligopoly 278d333489cc
aronoff-2024-targeted-nakamoto-bitcoin 956bb1556e11
aronoff-2026-model-estimation-bitcoin 2a5f0269f7d9
artforz-2011-bitcoin-timewarp-off-by-one e13e9c6e369f
ashish-2026-impact-bitcoin-etf 2b9f01bc9b61
asif-2023-shaping-future-ethereum 87a2b394ce1a
asmussen-2007-stochastic-simulation a1ed20ea03c4
ateniese-2017-redactable-blockchain de8f1e9e85b6
atzori-2017-blockchain-technology-state 8f43f6c2de22
aubert-2026-option-market-making da9291847a5b
auer-2022-embedded-supervision-how-2 a5b5c4a04458
aufiero-2026-cryptocurrencies-balance 28d9f3b3092a
augustin-2021-volmageddon-failure-short e23356a2889a
augustin-2023-impact-derivatives-spot ddecbee51013
aumayr-2025-optimal-reward-allocation eb72724421b1
austgen-2025-liquefaction-privately-assets 8da0c90e2ec5
avarikioti-2019-bitcoin-security-temporary 8ed255fe0342
azzini-2020-monte-carlo-estimators d9cabf435f43
azzini-2021-comparison-two-sets d9cabf435f43
b-2022-fairness-seen-global 34b60ff56f48
b-2024-insights-bitcoin-energy ccc4570150ef
b-2025-estimation-multifactor-stochastic dadd964c37be
b-2026-role-measurement-practices 64285c27d4bf
b10c-2021-miningpool-observer-template-attribution cd41938c97b5
ba-2016-using-fast-weights e43b9bcadfea
babel-2026-prof-protected-order 5c4a36885f7b
babur-2024-preventing-attack-consecutive 49d495340e66
bach-2026-learning-probabilistic-filters 8942e4788d4f
badea-2021-economic-environmental-impact 7652e7d9fab0
bagnulo-2025-pooling-liquidity-pools 8be737dca83b
bahack-2013-theoretical-bitcoin-attacks 3aa09f96ceb4
bahagia-2025-advancements-communication ec457e82ea8a
bahrani-2024-resonance-transaction-fees 4240f1147f2d
bahrani-2024-transaction-fee-mechanism-2 947a8dc612ce
bahrani-2024-transaction-fee-mechanism 947a8dc612ce
bahrani-2024-undetectable-selfish-mining ba49a86c4055
bahrani-2025-selfish-mining-general ac7a77974620
bai-2018-empirical-evaluation-tcn 6c41369a493b
bai-2019-deep-equilibrium 6c41369a493b
bai-2023-blockchain-mining-multiple 0b9efad6da38
bai-2025-determining-blockchain-timing 698a9a5b4cb0
bailey-2024-attack-via-difficulty 1c66aa4de280
bakshi-2001-investigating-sources-default 5f69baf00f81
balandat-2020-botorch-framework-efficient 2e61639ea53f
baldacci-2021-optimal-incentives-limit bb80342244b7
baldi-1999-pricing-general-barrier 7ad022f248ba
ballester-2018-sobol-tensor-trains 2fb87d3982a6
ballester-2022-computing-sobol-indices fd8fbbfb2223
banegas-2026-government-bond-backed 70fa3ff610ff
bank-2019-continuous-time-duality c05b9ed0676d
bank-2019-optimal-investment-transient 4fc9fdae368a
banno-2019-simulating-blockchain-network 7ba3c124d7cf
bano-2019-sok-consensus-age 665becc0073b
bansal-2025-quasi-monte-carlo f1e358b1002c
bansal-2026-pirannn-random-feature 6007c64fdead
bar-2023-werlman-tackle-whale fb212f3d5148
bar-2025-proof-work-external 64d0061b0765
bar-2026-mad-dag-protecting 5d1ae2e8e03f
barakbayeva-2026-achieving-efficiency b6d9666b84bf
barbon-2026-quality-cryptocurrency-markets 229a8a03cd30
bard-2022-quantum-advantage-proof 07b7825cceca
barendse-2021-backtesting-value-risk 3112a56e045a
barger-2019-optimal-liquidation-stochastic f26cf2b9204b
barone-2021-explaining-credit-ratings b78127da64ec
barroso-2025-energy-sustainability 429cac693336
bartram-2021-credit-default-swaps 0b3be93cff52
bartuska-2023-double-loop-randomized 2010fae1cbcc
bartuska-2026-median-randomized-quasi bfe70c17e192
barzykin-2019-optimal-vwap-execution 6c4eb76b89c7
barzykin-2026-optimal-execution-passive a84fee628e69
bash 8097a8f8b4c4
bastian-2020-hedging-renewable-energy 5d45a42dc9b0
basu-2023-stablefees-predictable-fee bb6a3ac6a1a7
bates-1996-jumps-stochastic-volatility f168d26e9799
baur-2018-think-again-volatility 130941f700ee
baur-2019-price-discovery-bitcoin 130941f700ee
bayer-2014-functional-limit-theorem 964078e2dc81
bayer-2020-regression-expected-shortfall 5e611389a59e
bayer-2022-numerical-smoothing-adaptive 57962f9530fa
bayer-2024-quasi-monte-carlo 74d6416fa0b4
becherer-2017-optimal-liquidation ae97754cf0a1
bechler-2014-optimal-execution-dynamic b52410b53db5
bechler-2017-order-flows-limit b52410b53db5
bellani-2021-non-average-price fd84d7523fbf
ben-2014-etfs-increase-volatility 043965ff026a
ben-2026-replication-framework-research a3dc2b523ae6
benedetti-2022-pow-less-bitcoin a6af51b70210
benedetti-2024-impact-layer-scalability 47dd55060349
benth-2006-quasi-monte-carlo a6f4e44a6af8
bentov-2016-bitcoin-beacon 9ad0638ded3c
bernardi-2020-bayesian-econometrics 0c70d585a50d
bernstein-2008-chacha-variant-salsa20 1ae7d8733ca2
bertrand-2026-reproducible-requires f2853c5fbff7
bertucci-2024-bitcoin-ordinals-impact f80c21246fc6
bertucci-2024-mean-field-game ab55ba512094
beskos-2012-epsilon-strong-simulation 6231ade28a60
bessac-2021-forecast-score-distributions 50a54960a499
bettels-2022-multinomial-backtesting-risk b1c6229b7c9a
biais-2019-blockchain-folk-theorem d9b956778bb0
bianchetti-2015-pricing-risk-management 49dcf0bfce2b
bieganowski-2026-explainable-patterns ed089b5c8bec
bilokon-2022-quasi-monte-carlo 079ad5ae32d8
bip-0008-version-bits-lockin-height 93e504eaf71c
bip-0009-version-bits-soft-fork c647f3a53fa8
bip-0022-getblocktemplate-fundamentals c646f5af0cfe
bip-0023-getblocktemplate-pooled-mining c646f5af0cfe
bip-0054-consensus-cleanup 0b581e1b6924
bip-0090-buried-deployments 60b76e672776
bip-0091-reduced-threshold-segwit-masf bf91e9c6b532
bip-0094-testnet4 ba88eafefe80
bip-0110-reduced-data-softfork 332b71811acb
bip-0113-median-time-past 66b020451660
bip-0125-replace-by-fee 08db4374d8f9
bip-0141-segregated-witness 524dc7e6e429
bip-0148-mandatory-activation-segwit-uasf 587c1ad6b4a5
bip-0310-stratum-version-rolling 289660c9ce1c
bip-0320-version-bits-general-purpose e15e27638c6b
bip-0331-ancestor-package-relay 458768bde758
bip-0341-taproot-segwit-v1 d10c7865da4c
bip-0343-mandatory-activation-taproot 2b20c12d92de
bip-0431-truc-topology-restrictions 458768bde758
bip-0433-pay-to-anchor 85c713a65e8c
bissias-2017-bobtail-proof-work d7bf5262d4dc
bissias-2018-economic-risk-model f5c8769a20f4
bissias-2019-bonded-mining-difficulty 32b6e177e626
bissias-2020-pricing-security-proof 18f9499b9706
bitcoin-core-2021-v0211-taproot-speedy-trial b18bb9a3a8c9
bitcoin-core-2024-v28-full-rbf-package-relay b18bb9a3a8c9
bitcoin-core-pow-cpp-consensus-daa b18bb9a3a8c9
blair-2016-modeling-approaches-optimal cdc842bca1d0
blake-2026-merged-bitcoin-proof 377819f4e3fa
blondeel-2021-improving-rate-convergence 93a6138cfed4
boldo-2023-floating-point-arithmetic 7a9f1485395f
bolin-2022-local-scale-invariance c74106ccccc1
bolonhez-2022-core-quota-allocation 96d731a36500
bonneau-2015-sok-research-perspectives 1457a8389e90
bonneau-2016-why-buy-when 8153b4746642
bonneel-2026-perfectly-equidistributed ecc3d8bb300d
bonnier-2024-proper-scoring-rules 8daacd135dfe
bormetti-2019-stochastic-volatility-model 0329f40d7862
borras-2026-revaluation-bitcoin-miners 99540e38d1c3
borup-2022-anatomy-out-sample 056b8874159e
botha-2026-sok-preconfirmations 2b952ed50ea9
boucharif-2026-importance-sampling-sobol 57a3e38dd970
bouchaud-2009-how-markets-slowly 2d5fe79d67bf
bouchaud-2010-endogenous-dynamics-markets e530b229030f
boursicot-2019-contingent-convertible-debt 38a307d00782
bouskraoui-2017-pricing-option-stochastic 2d97a95a93c3
bouteska-2025-market-efficiency-its 183f5b302f9d
boyarchenko-2010-valuation-continuously 39fd51b06253
boyarchenko-2019-static-semi-static e40172e371db
boyarchenko-2023-alternative-models-double e40172e371db
br-2007-scoring-probabilistic-forecasts 696829e4cafa
br-2009-reliability-sufficiency-proper 5df5662a3ba0
bracher-2021-evaluating-epidemic-forecasts af51c262684e
brauneis-2021-how-measure-liquidity 3cb6613244e8
brauneis-2022-bitcoin-unchained-exchange 3cb6613244e8
brehmer-2019-properization-constructing 754294800a9d
brennan-1977-convertible-bonds-valuation 73d99de3a242
brier-1950-verification-forecasts-terms 099a17f9d065
brigham-2026-splitting-stability-modified c25d9bb78501
brignone-2019-asian-options-pricing b62080c7c0b7
brini-2024-comparison-cryptocurrency-new e07a32fed852
broadie-1997-continuity-correction-barrier f7ea3504a0ec
broadie-2006-exact-simulation-stochastic a64d6737070a
brown-1988-calendar-queues-fast 23ae559154f6
brown-2022-what-drives-bitcoin 6d9dcb40696d
brugger-2014-parallel-random-number 252a0dbc2ebb
brunnermeier-2008-market-liquidity-funding 9a33edc3284c
bruno-2023-can-bitcoin-mining 4bec0284cb0c
buchholz-2018-improving-approximate-via d5eda5c1803c
buchholz-2022-low-variance-estimation e63449e42c8d
budish-2024-economic-limits-permissionless 0306edcf41c9
budish-2024-trust-scale-economic 9eb788adf31d
bundi-2024-optimal-trade-execution d4fc09b7d281
bundi-2026-optimal-block-time 0bd52e6ff988
burgos-2014-computation-greeks-multilevel 0d5edaf9f96f
burley-2020-practical-hash-owen-scrambling b5d4cbdb5fd2
busch-2012-optimal-consumption-investment f90a64941fcb
caginalp-2021-fat-tails-arise c4c2a842358d
cai-2018-institutional-herding-its 7120273849e6
cai-2026-comparison-efficient-path 4816f65a1f21
cai-2026-estimation-inference-joint 9b005e746e76
cai-2026-expected-revenue-risk 5e5d87243f94
calamia-2019-liquidity-provision-etf e4a8f58eed40
calimani-2020-simulating-fire-sales 0bd3a1ee0134
camara-2022-mechanism-design-common f4ae1ee13cd7
camargo-2023-managing-write-access c17cd4b2d0d8
campbell-1998-valuation-ratios 74b4f36c2249
campbell-2026-optimal-execution-among c2d1fec3fd5d
campi-2008-systematic-equity-credit 16bdad957573
candila-2023-mixed-frequency-quantile a829092bc53d
cao-2022-blockchain-systems-technologies f0d5aaf68d1f
caporale-2018-modeling-volatility-markov d158762b4758
capponi-2021-market-making-stochastic 828bd1c26dd4
capponi-2021-proof-work-cryptocurrencies 4d8b280d0faa
capponi-2022-evolution-blockchain-lit 2f9a828a6a5f
capponi-2023-decentralized-finance-risks 8fcbbed66a08
capponi-2026-auctioning-time-mitigate d4434687dd71
capponi-2026-price-discovery-decentralized 93889867fea1
capponi-2026-viability-blockchain-markets 060ce4950b64
carandini-2012-normalization 258721a6f46f
cargo-deny 3b93388039f4
cargo-llvm-cov f16393dcea87
cargo 7a40f66723e8
carlsten-2016-instability-bitcoin-without 5ad450a5011c
carollo-2011-trading-activity-price 45343bc817e3
carrero-2025-medici-compensaci-del 0d4a92aa5a2d
carriero-2013-bayesian-vars-specification 83dc6b514a08
cartea-2025-decentralised-finance-market bd62317da3ca
cartea-2026-nash-equilibrium-brokers 2f530453833f
casella-2008-exact-monte-carlo 5289d42066ae
cha-2026-nest-stale-robust bc349b5bcdbd
chaganti-2022-comprehensive-review-denial 424063042767
chaliasos-2025-unaligned-incentives 78691a99ffb0
chandy-1979-distributed-simulation-case 863b959d19e5
chang-2014-regression-discontinuity-price 0df4ef1a55d5
chang-2020-share-withholding-attack ad78f772debc
chang-2021-option-pricing-double 3ff656d406ec
chaouch-2026-conditional-extreme-market 68df10a2c440
chapp-2017-study-impact-non d5143483f3d2
charbonnier-2022-coordination-resources 4132343eebfd
charteris-2014-does-law-one 1c43203a8fee
chatterjee-2024-fully-automated-selfish 7b0ceeae404c
chatzigiannis-2022-diversification-across 47a89e52947f
chaudhary-2026-detection-synchronized-data fbd24abdcef5
chawla-2025-comparative-backtesting-value d6e93501dc6d
chen-2017-option-pricing-double 446e5bc6c1b4
chen-2018-efficient-method-variance 9900382127ae
chen-2018-pricing-cryptocurrency-options d4aedb0a4ace
chen-2019-axiomatic-approach-block 3af10c1ae7d8
chen-2020-impact-temporary-fork 9a7c2ebb7f45
chen-2020-survey-ethereum-systems e2b888f70948
chen-2021-detecting-jump-risk cb8c5db3e937
chen-2021-survey-blockchain-systems 14f85a1d871f
chen-2022-volatility-movement-bitcoin 4ad38324dc3b
chen-2023-parametric-optimal-execution 6236844d97c3
chen-2024-pricing-green-financial 9ef3071ef149
chen-2025-financial-traits-convertible 66c0cb592be7
chen-2025-optimal-trade-execution fa7afa7eae34
chen-2026-defer-shift-role eb3d7d56486e
chen-2026-diagnostic-analytics-framework 9fa87ffac4dd
chen-2026-diffusion-quasi-monte bf506685480a
chen-2026-electricity-demand-grid e757f6dfd18b
chen-2026-floating-point-autotuning ff03056cbee9
chen-2026-prrr-personal-random ff3dc6a449f4
chen-2026-randomized-quasi-monte c1f70cfcd989
cheng-2018-new-hybrid-consensus fe3ab232e39a
cheng-2022-lawyer-perspective-payment cc84b7de0ceb
chevalier-2026-optimal-execution-liquidity 9fe40c06db7a
chiu-2026-defi-lending-returns 6b78f602d4fc
cho-2018-asic-resistance-multi cb1d531590a3
choi-2025-alpha-go-everywhere 982354553c62
choi-2026-leveraging-surplus-electricity 5a311a89b9bd
chotkan-2025-starvespam-mitigating-spam 8b0a666b7940
chou-2018-personalized-difficulty-double ae4d9b15790c
christensen-2018-transparency-credibility c20d6495efb4
christoffersen-1998-evaluating-interval 6b27d09a0fb3
chung-2023-foundations-transaction-fee 2e3a177fd954
cimini-2016-entangling-credit-funding e79b5e890981
claessen-2013-splittable-pseudorandom e1a19b470812
clark-2001-tests-equal-forecast 3a7a309a9037
clippy 7a40f66723e8
cocco-2016-modeling-simulation-economics 217bd745a288
cocco-2019-agent-model-analyze bf7313c42bba
colberg-2011-highly-accelerated-glassy f146e1429a15
commonmark 1ffb9e650ade
cong-2020-decentralized-mining-centralized 2058146f2774
cont-2003-financial-modeling-jump 246ff0918c94
conti-2018-survey-security-privacy 17d067a757e5
corallo-2018-betterhash-decentralized-mining 9e915492824d
corbet-2020-environmental-effects 72b4e32a8c1c
cordoni-2022-instabilities-multi-asset 448650c202f3
coroneo-2020-comparing-predictive-accuracy 60803314ef6d
costanzino-2018-simple-traffic-light e9252989a5aa
courbet-2021-nsan-floating-point 646ff8936b7b
courtois-2013-unreasonable-fundamental f5dd2941c648
courtois-2014-subversive-miner-strategies ec111a0f7750
covitz-2005-empirical-analysis-bond 91fd91661036
cr-2023-arbitrage-market-cryptocurrencies 646d11cad11d
csl-json ccfee6758f3d
cumming-2026-hedge-fund-investment 8f5b34da19c4
d-2019-high-order-compact 0755be8be346
dai-2022-eclipse-attack-detection f4a74a08963c
daian-2020-flash-boys-frontrunning 35d49e283ce9
damblin-2021-adaptive-use-replicated 01b43eef0391
daniel-2022-ipfs-friends-qualitative aa2a8cf48e30
darges-2024-extreme-learning-machines 5d94265096a3
das-2025-survey-attacks-blockchain ecd057af707c
datcu-2020-chaos-cryptographic-pseudo 2116b4f45654
decker-2013-information-propagation 866a7c9aa2e0
delgado-2019-txprobe-discovering-bitcoin 9d7f564ee87e
dembo-2020-everything-race-nakamoto e6149ebf6551
demmel-2014-parallel-reproducible-summation fe80ef2de5ba
deng-2020-option-pricing-two 1ef502eb0dc6
derks-2018-chaining-blocks-breaking ea505faa79e1
detemple-2025-pricing-double-barrier ac1425f19c66
detlefsen-2005-hedging-exotic-options 3ff82342fa87
dhawan-2022-new-wolf-town c70400d455fe
diao-2026-study-relationship-limit 952c80d14bd6
dick-2008-walsh-spaces-containing a6b0f0133d9c
diebold-1995-comparing-predictive-accuracy 7d0a5d7d9fd8
diebold-1998-evaluating-density-forecasts 535d917836c7
digiacomo-2020-model-checking-bitcoin ac744aa7eebc
diks-2010-out-sample-comparison ed666317f678
diks-2011-likelihood-scoring-rules ed666317f678
dilley-2016-strong-federations-blockchain 7e57a3dd9352
dimitri-2019-transaction-fees-block a526a10bf0f7
dimitriadis-2021-encompassing-tests-value dd7daeef3eab
doan-2025-exchange-traded-funds 055103db4c72
dodson-2026-signature-kernel-scoring 4a2241e4491d
doe-2023-incentive-mechanism-design 3018d507302b
doger-2024-refined-bitcoin-security be1e3801373f
dong-2022-genselfholding-fusing-selfish 763ecca85c22
donier-2015-million-metaorder-market-impact 9c27944cfd1b
donnelly-2022-optimal-execution-review a0921cefecf9
dote-2025-review-mathematical-models e39127e2ec6e
dovern-2010-accuracy-unbiasedness 477e667a1c6c
du-2016-backtesting-expected-shortfall ae5007d96bbf
du-2021-beyond-strictly-proper 8c8301e0f459
dubrovsky-2019-optical-proof-work 1c0ee53d636e
duffie-2000-transform-analysis-asset 3995decd291a
dwivedi-2024-novel-classification-attacks 0694d5e18a5a
dzyuba-2023-managing-electricity-costs 019e261d8009
e-2026-generation-meteorological-data 99861591a1d5
easley-2019-mining-markets-evolution 44d1d5a08dd7
ebrahimpour-2024-bitcoin-future-secure b85e464e257c
edwards-2026-mining-wind-blockchain a3fe0b02b1e5
ehre-2020-global-sensitivity-analysis 7bc95070c4d6
eisenbarth-2021-comprehensive-study-p2p 43d102f4b876
ekparinya-2020-attack-clones-against 728defa9292b
ekren-2019-portfolio-choice-small 93beb39c79e8
emmanuel-2025-analyzing-bitcoin-inflation cc042ddb5b05
emmer-2015-what-best-risk 292753a6f8f7
entezari-2024-quantifying-impact-risk 4b42541a9a1e
eraker-2003-impact-jumps-volatility 878fddf45174
eraker-2004-stock-prices-volatility a26d213a4b73
esmaili-2025-performance-modeling-public 2b8453c66eef
evci-2020-rigging-lottery 76623ea4de76
evens-2023-blockchain-enabled-microgrids 3e542492adb0
eyal-2015-bitcoin-scalable-blockchain 4595f54381df
eyal-2015-miner-dilemma 6adc85768961
eyal-2018-majority-not-enough 8cc5fae51e3a
fabre-2025-neural-hawkes-non 3e9f754c82bc
fantazzini-2020-does-hashrate-affect cf66d443cda3
fantini-2025-informational-efficiency-2015 9cb9018fd8de
farzulla-2026-asri-aggregated-systemic 65ebcb1cf562
fauzi-2020-bitcoin-cryptocurrency-future a5f1e9d5094e
fel-2021-look-variance-efficient f4d7faa20e70
feldh-2023-debt-dynamics-credit e3af6a455b27
ferdous-2020-blockchain-consensus-survey 5b33b3dbc0b9
ferreira-2021-dynamic-posted-price bc9ab8b37b96
feunou-2018-good-volatility-bad 077f0dcebb8e
fiat-2019-energy-equilibria-proof 0e8b8fe0a479
field-2023-risk-translation-how b5e94c057a7c
filipovi-2013-density-approximations-jump 7a6a454622f0
filippi-2020-blockchain-confidence-machine 4eddc31f4fc7
firouzi-2026-quantifying-crypto-portfolio 62a01b82ea01
fissler-2015-expected-shortfall-jointly 0328228715fc
fissler-2016-higher-order-elicitability f7e3e35a7afe
fiszeder-2024-robust-estimation-range f6c37decae52
fort-2021-global-sensitivity-analysis 8cd6a6d96de7
fox-2023-censorship-resistance-chain 7ea68fdb2f90
franzoni-2021-atom-active-topology a3fe6d932bc9
friederichs-2012-forecast-verification 24b961e775cd
fritzke-1994-growing-neural-gas c505b5a977c0
fruth-2013-optimal-trade-execution 29466d4524c0
fu-2022-portfolio-liquidation-games 49f961a25c1e
fu-2026-mean-field-game d4f6d26945c0
fukushima-1980-neocognitron 3c11a39bdfcb
fullmer-2018-analysis-difficulty-control 5febaaceba41
ga-2020-tight-consistency-bounds b9b090ecf96c
gafni-2022-discrete-bayesian-transaction df34575b9c99
galati-2024-exchange-market-share 24de15c1b997
gamboa-2022-global-sensitivity-analysis 106d6c1bb03d
gammel-1998-hurst-rescaled-range a6e3aec1bec1
gan-2024-convertible-bond-maturity 750d0918d01d
ganesh-2024-revisiting-primitives-fee 27422252cf93
gao-2019-generative-adversarial-nets c8944835efaf
gao-2026-market-risk-measurement 6ca4ad84b57c
garay-2017-bitcoin-backbone-protocol 25e478c6fcf5
garay-2024-bitcoin-backbone-protocol 25e478c6fcf5
garces-2021-numerical-approach-pricing 372f15c494d5
gatheral-2010-dynamic-arbitrage-market 277461996df4
ge-2022-survey-consensus-algorithms 76d517070eb1
gencer-2018-decentralization-bitcoin bf7adbee14ec
geng-2015-limit-order-book b1a673c4242e
gers-2000-learning-to-forget 0196ae4265e8
gervais-2016-security-performance-proof 2e14d4100cbb
ghobadzadeh-2026-coalition-energy-grid fd38bedc9f23
giacomini-2005-evaluation-combination fef4c6ddfd8e
giacomini-2006-tests-conditional-predictive 792a12e415f8
giannopoulos-2024-estimating-tail-risk 61c38c5ffb62
giebel-2026-quantitative-risk-assessment abac03fea1b9
gilchrist-2012-credit-spreads c32d12f0ac0e
giles-2014-antithetic-multilevel-monte 2556d69d8a36
ginzburg-2024-leveraging-bitcoin-mining d0f7a82d4ef9
git 0baa116c11cd
github-flavored-markdown d8bf89c7a60a
gitleaks f5686a37f359
giungato-2017-current-trends-bitcoins 8a061476ec4b
glasserman-2003-monte-carlo-methods bec6421478df
gneiting-2007-strictly-proper-scoring eb2362583e6d
gneiting-2010-comparing-density-forecasts 106ff0fa0242
gneiting-2023-probabilistic-solar-post 8466883d23b3
goda-2024-universal-median-quasi d72d1d5b1392
goessling-2018-probabilistic-verification 23bd19cc20e2
gogol-2025-when-priority-fails 02d91b19725c
goldberg-1991-what-every-computer a05adc14dd53
gong-2024-new-era-bitcoin 334756d82996
gonzalez-2021-factors-determining-maximum 39c9772e6cf0
gordy-2018-spectral-backtests-forecast 5d5a82700ec8
goren-2019-mind-mining 9445d52a6dfa
gourio-2011-credit-risk-disaster 2735bf02b5d4
gramlich-2024-maximal-extractable-value 610749203620
greenberg-2009-how-citation-distortions 12674160c8be
greenwood-2014-vulnerable-banks a0167f68e98f
grobys-2021-speculation-lottery-like fbea54c05047
grunspan-2017-double-spend-races b27b3d61b8a4
grunspan-2018-profitability-selfish-mining b27b3d61b8a4
grunspan-2018-profitability-stubborn b27b3d61b8a4
grunspan-2018-profitability-trailing b27b3d61b8a4
grzelak-2025-randomization-affine-pricing a0ee53d884a4
gu-2020-empirical-asset-pricing-ml 74837d2561cc
gualdi-2016-statistically-validated-risk 5ae220f52344
guillaume-2025-analytical-valuation-form 8ed5c87b532d
guo-2022-bitcoin-latency-security a0d39eafb4e8
guru-2023-survey-consensus-protocols ddbcd978cc69
h-2020-understanding-cryptocurrencies 9bbda02ee766
h-2024-centralized-exchanges-decentralized b39a29bf33c8
h-2024-proportional-marginal-effects 703bfc61170e
ha-2017-hypernetworks ce5258608e4c
ha-2022-microeconomics-cryptocurrencies ebdfbf0e1e82
haastrecht-2010-generic-pricing-inflation 9cffbe5ff08c
hafner-2018-testing-bubbles-time ece541c35182
hajiaghapour-2023-hedging-investments-grid e5cb1f56874d
hajiaghapour-2024-cryptocurrency-mining 5fa3e974c9d0
hajiaghapour-2026-modeling-potential ec6cf844bf77
halaburda-2021-economic-model-consensus 514dff8f28bf
hall-2025-carbon-aware-computing db0c2799f238
hallinan-2023-review-demonstration-bitcoin 414c16d81fdd
hamadou-2026-digital-evidence-acquisition 567c0e17dc9c
hamill-2001-interpretation-rank-histograms 480345cddf06
han-2022-how-can-incentive ee3bc852ab18
hansen-2012-choice-sample-split 5dacafbac372
hansen-2015-equivalence-out-sample 5dacafbac372
hansen-2022-periodicity-cryptocurrency a679052ced72
happersberger-2020-estimating-portfolio c4a05d44d347
haq-2025-carbyne-ultra-lightweight c53f349d9aca
harase-2019-comparison-sobol-sequences 18e40690c013
harding-2020-real-time-block 1d9509b39140
harenberg-2019-uncertainty-quantification a42afedc5d52
hart-2017-efficient-computation-sobol 44aaebcff0cd
hart-2019-robustness-sobol-indices-2 049c6bfbe93c
hart-2019-robustness-sobol-indices 049c6bfbe93c
hasan-2024-unified-analytical-modeling c9feac4f5ee8
hassani-2015-kolmogorov-smirnov-test 4cd436d85cac
hausken-2026-game-theoretic-model 63d937180690
hautsch-2024-building-trust-takes 61e8ade5a792
he-2012-rollover-risk-credit cb238cf2fb01
he-2016-deep-residual-learning efdbaaea26a0
he-2020-convergence-analysis-quasi 09e8e6f99b93
he-2021-risk-measures-robustness 1f20807e954c
he-2021-sensitivity-estimation-conditional 0ce76d2f04a4
he-2023-robust-estimation-inference 35ef623f7981
heeger-1992-normalization 19b41efebf93
heilman-2015-eclipse-attacks-bitcoin-p2p 20b244c99d33
heinrich-2024-validation-point-process b2fb4d306953
helou-2023-physical-economic-viability 30c72ed48325
hemri-2020-how-create-operational 0f9bb78046bd
herrero-2017-quantum-random-number 96f77c1d07e0
herrmann-2022-trading-liquidity-bond 46b5e8206c57
heston-1993-closed-form-solution 2a404316f475
hewamalage-2022-forecast-evaluation-data 0f94235c8b3f
hickernell-2026-quasi-monte-carlo 16cda463c4f1
higham-2002-accuracy-stability-numerical 65c853b9d210
higham-2022-mixed-precision-algorithms 630b921721ff
hill-2012-distribution-random-streams 40f5c42c5879
hill-2022-reproducibility-simulations-high a35b172c5889
hirsch-2026-probabilistic-forecasting-day 973b024e6e2a
hitaj-2018-lambda-value-risk eed14102171e
ho-2026-quasi-monte-carlo 1fb23d8c71b2
hochreiter-1997-long-short-term-memory d52886f4a906
hoefler-2021-sparsity 56aecb23ea74
hoffmann-2022-challenges-proof-useful 32e660ffce66
homoliak-2020-security-reference-toward 77f3d2a3fa28
hopfield-1982-neural-networks e6e7c0be2a11
hopfield-1984-graded-response e6e7c0be2a11
horst-2024-optimal-trade-execution 2220db5249b1
hossain-2025-unraveling-ethereum-mempool 7efbe8512fde
hou-2021-squirrl-automating-attack d984e7f3879e
houy-2014-economics-bitcoin-transaction 20bd7b6d6f56
houy-2016-bitcoin-mining-game 20bd7b6d6f56
howell-2019-initial-coin-offerings 5f0a0fc472e0
hu-2020-jumping-mining-attack 85859ed48080
hu-2023-novel-bribery-mining e6e419009579
huang-2013-fast-fourier-transform 466cf2baaca5
huang-2021-sequential-learning-volatility 69d845c3681c
huang-2021-survey-state-art 1f5c476814b2
huang-2022-population-quasi-monte 5530b8182955
huang-2022-predictive-performance-ensemble 12a5922df38f
huang-2022-valuation-european-style 806bf8f8991b
huang-2025-constrained-liquidity-provision f76c62abcfda
huanliang-2022-research-progress-consensus 4efef6275cf9
huber-2022-boom-bust-bitcoin a9782c579773
huberman-2021-monopoly-without-monopolist cc028304aadf
hubrich-2004-forecasting-euro-area bbfe1ffe2a87
hudima-2025-bitcoin-central-bank 40311b9c409c
hudson-2021-technical-trading-cryptocurrencies 60faba8677a5
hurd-2016-double-cascade-model 8100dfa2135a
hussein-2023-evolution-blockchain-review 62ff35beaf51
iba-2023-bitcoin-carbon-footprint fbb5a103da7c
ibrahimov-2026-driven-household-load 66ee0195ebbf
ieee-2019-std-754-floating-point 2c85c0264e42
ikenga-2026-blockchain-security-integrity 6be7ed5db3bb
ioannidis-2005-why-most-published a4b637c49615
iooss-2015-review-global-sensitivity 14ec30001bdf
iooss-2019-shapley-effects-sensitivity 7d922abbb552
islam-2019-why-blockchains-split 0431b9e85d62
islam-2025-cryptocurrency-price-machine 1280d7a0b4ae
ivan-2026-reliable-value-risk ee8ed8c90201
jab-2023-energy-cost-efficiency c2d82b967e4c
jackson-2021-systemic-risk-financial ffe5a56098e0
jacobs-1991-adaptive-mixtures-local-experts b85c76da0f6d
jafari-2025-energy-economic-environmental a249e042bebd
jain-2023-blockchain-transaction-fee 1a7964e8aebc
jain-2026-empirical-bernstein-betting a407a920ed2b
jalan-2022-role-interpersonal-trust 69107a8fe589
janardhanan-2024-driven-load-balancing 168447ab358c
jansen-1999-analysis-variance-designs 734933df0f65
jasra-2011-sequential-monte-carlo 0175c5743fcd
jefferson-1985-virtual-time 2b603a1a7a84
jessen-2012-empirical-performance-models 5290bfe812f9
jim-2021-semi-nonparametric-risk c0e29b797773
jim-2024-bitcoin-halving-integration c0e29b797773
joe-2008-constructing-sobol-sequences 314e0a64ba76
jordan-2016-scoringrules-scoring-rules 27b876755fe6
jr-2014-fast-splittable-pseudorandom 846bc85fb4c5
json-schema eb9ab5b55e35
judmayer-2021-sok-algorithmic-incentive e57ef42645ff
jumbe-2022-credit-risk-assessment 3eb76f83ec9a
jun-2020-vectorization-random-number dd95d7c714c2
jung-2024-proof-work-random 993638826bed
k-2022-smart-contracts-energy ad03d1ea8bfa
kaeck-2012-volatility-dynamics-500 c9c9c930c441
kaeck-2013-stochastic-volatility-jump c9c9c930c441
kaiser-2018-looming-threat-china 7b56630c90e5
kamronnaher-2024-estimating-value-risk c2c36e9aa1fe
kang-2015-inflation-risk-corporate e700458b94c9
kang-2025-bitcoin-financial-asset 7e8ce801c85b
kareem-2025-systematic-review-security 81b02fd957ca
kasahara-2016-effect-bitcoin-fee 9b06406a8d76
katal-2022-energy-efficiency-cloud e788a8643a71
kelechi-2020-artificial-intelligence-tool 06a6b561cc11
keller-2023-tailstorm-secure-fair b1522a0a1e8b
khemka-2025-statistical-entropy-analysis 2327e1d236b1
kia-2025-price-discovery-bitcoin 09ea7e1aa493
kiayias-2016-blockchain-mining-games abb8bee1ad02
kiayias-2024-blockchain-space-tokenization 03cd9cd32050
kiayias-2024-tiered-mechanisms-blockchain 03cd9cd32050
kiffer-2018-better-method-analyze e25b499c93d0
kim-2016-credit-derivatives-commitment 5cc58f9eb44c
kim-2018-dynamically-adjusting-mining 2ba08597aa9d
kim-2018-measuring-ethereum-network cb71e4b62320
kim-2024-does-higher-hashrate 405968c09588
kim-2025-mind-gap-mining 667ed3124e2d
kim-2026-reviewing-socio-technical 7c57383076f6
kipf-2017-semi-supervised-gcn eadbf1e0520a
kirk-2024-improved-halton-sequence b49aaa9b7f7a
klages-2020-stablecoins-economic-risk 3f2311c75141
klages-2022-while-stability-lasts 3d84f3c8b157
klein-2023-efficiency-averaged-rank e794b0fbbc0f
klonsky-2024-campbell-law-explains d6fa0389dbbd
knittel-2025-flexible-data-centers e8ef820bf0a2
kock-2011-forecasting-oracle-efficient f48c4b589e83
kohonen-1982-self-organized-feature-maps e16d18491f84
kokoris-2016-enhancing-bitcoin-security ff38aeb09d17
konakli-2016-global-sensitivity-analysis 9c10d9db243a
kong-2026-spot-bitcoin-etf 846cd4bc9e5e
kontani-2024-integrating-variable-energy 6d48d9d21429
korbmacher-2023-replication-crisis-has b86413eca222
kou-2002-jump-diffusion-model 826d52e35074
kou-2016-measurement-economic-tail 4a55f67d266d
koutsandreas-2021-selection-forecasting 4ae73172c20c
kouye-2025-regularizing-nested-monte 1eaf6b0aaf0b
kov-2026-enerhash-real-time e38899f73d97
kraft-2015-difficulty-control-blockchain e54d95bdc0bc
kraner-2022-agent-modeling-bitcoin a35c789ddd72
kratz-2018-multinomial-var-backtests 37e74b954d1f
kri-2015-what-are-main 646af8ab9234
kruminis-2022-game-theoretic-analysis c0020f76a0e9
krystyniak-2024-myth-tightening-credit a4e9ab06a050
kucherenko-2012-estimation-global-sensitivity 8fd6d8a81062
kucherenko-2017-different-numerical-main 31524fcab3f3
kucherenko-2017-sobol-indices-problems 40c535166d3e
kucherenko-2018-quantile-global-measures 6a87b8286019
kucherenko-2023-importance-being-scrambled ef05071ab6a7
kumar-2026-systematic-analysis-peer f3df9005c6d3
kupiec-1995-techniques-verifying-accuracy a94566b94173
kuznetsov-2025-machine-learning-analytics 56b5160cce44
kwon-2017-selfish-avoid-dilemmas 7f7a942b66fa
kwon-2019-bitcoin-bitcoin-cash 9ce94f19f236
kwon-2019-eye-eye-economics 9bf18360b1e8
kwon-2019-impossibility-full-blockchains 5ae64a8ce282
kyle-1985-continuous-auctions-insider f54f033d977f
kyle-2023-large-bets-stock 8d1056afb964
kyriazis-2021-survey-volatility-financial 1d33b32a4f6c
l-2002-object-oriented-random fed22a59fe34
l-2002-recent-advances-randomized ce6c14189177
l-2007-testu01-library-empirical 281b12fee162
l-2015-random-number-generation 3634bb4a115a
l-2016-random-numbers-parallel 073631cdf346
l-2023-confidence-intervals-randomized 2e61d84497b2
laabidi-2026-wavelet-measurement-value 0eb93c92f988
lafsd-2024-locally-tail-scale 179049ec1102
lai-2021-survey-security-threats 9a62e6ee907d
laitsos-2024-state-art-electricity 9bd56b5e0111
lang-2026-sensitivity-machine-learned 290833c850d5
lange-2019-estimating-contingent-credit 24f61667c1fd
larsson-2011-jumps-stochastic-volatility e1059468270b
lasla-2022-green-pow-energy e840ef376e78
lauret-2019-verification-solar-irradiance 62f29a951a8f
lavi-2022-redesigning-bitcoin-fee 7dd66de64503
law-2015-simulation-modeling-analysis b82e62fad84f
lazar-2020-forecasting-risk-measures 269d3aa9e731
lazar-2024-estimation-value-risk eec67c510bce
lecun-1998-gradient-based-learning c95f4a87aa57
lee-2020-dynamics-aggressive-order d27bc3489aeb
lee-2022-multi-step-reflection 1a88f6da8c51
lee-2024-variance-decomposition-return 93273320cdd5
lee-2025-hybrid-hydropower-mining de1f60d924d2
lee-2026-bitcoin-after-block 77903f0309ac
lee-2026-liquidity-volatility-etf fbf8761f5317
leeuwenburg-2024-scores-python-package 64bbfc5a7e35
lehar-2020-miner-collusion-bitcoin 87302b4e663b
lejay-2016-snapping-out-brownian 86ed2310dfed
leland-1994-corporate-debt-value 769728edcb0e
lerch-2017-forecaster-dilemma-extreme 158ac9e5aa51
leshno-2020-bitcoin-axiomatic-approach c47f6d1ea665
lettau-2018-exchange-traded-funds fdc6a9ec7e0b
levendis-2022-efficient-pricing-spread bdcc12198397
lewenberg-2015-bitcoin-mining-pools-cooperative 50e9f134a469
lewis-1979-simulation-nonhomogeneous-poisson 8cd1bfd6f0c9
lewis-2023-permissionless-consensus 255cda025971
li-2018-blockchain-queueing-theory cb483feb702b
li-2020-comparison-decentralization-dpos cb0609b27030
li-2020-rational-protocols-attacks 4a2072998f5b
li-2021-new-theoretical-framework 52321c8c1a32
li-2022-tree-representation-growth 78503338aada
li-2024-prediction-enhanced-monte 24b0077102ca
li-2025-bribery-stubborn-mining 5259b18e9690
li-2025-equilibrium-pricing-bitcoin 7ef209be5ebb
li-2026-load-dynamics-power 8ef622d743c1
li-2026-sok-stablecoins-retail 67f8f34d0048
liao-2017-incentivizing-blockchain-forks 894d29ce46c8
lilburne-2009-sensitivity-analysis-spatial a2ec71715c15
lillicrap-2016-feedback-alignment d01498e9d756
lin-2021-measuring-decentralization 11db64ca09ad
lin-2023-adapting-datacenter-capacity 7d34d7b54910
lin-2023-proof-work-proof 9939e0ed5c7a
lindberg-2023-day-ahead-probabilistic bd4565bcb258
liu-2019-decentralization-vulnerable-gap 9b8b06b8fbe3
liu-2019-option-pricing-jump 3671a2359973
liu-2019-survey-applications-game b6cda17fc818
liu-2019-survey-blockchain-game b6cda17fc818
liu-2021-quasi-newton-quasi f46ce27a93fa
liu-2021-research-advances-powered b374b83d859e
liu-2022-empirical-analysis-eip b55e898ff305
liu-2022-surrogate-scoring-rules 89f91b97085a
liu-2023-modeling-exchange-rate a06c1a59876e
liu-2023-there-more-bitcoin 4578bfc84a98
liu-2024-conditional-quasi-monte 7434374986f4
liu-2025-kan-kolmogorov-arnold-networks 3b4ca7ceccc8
liu-2025-randomized-quasi-monte 4d0144bf4a4e
lockhart-2025-betting-everything da119f74b0bd
long-2023-dynamic-mining-interval 6efe97bcb52b
lorenz-2013-drift-dependence-optimal 89f38808ed7b
lundeberg-2020-aserti3-2d-exponential-daa 22e79df93203
luo-2024-when-midas-meets adef864a5f6f
lv-2023-dynamic-portfolio-choice 50f278f8086e
lvarez-2022-improving-statistical-pseudo a2ce7a10623f
ma-2018-market-structure-bitcoin 8eb09da5f622
ma-2020-performance-analysis-blockchain e1e644526ca7
maciel-2020-cryptocurrencies-value-risk e31a231c9a93
macpherson-2023-adversarial-blockchain 06cc725d93db
majumder-2025-econometric-analysis-large f4c2dfef7ee6
majumder-2026-hashprice-moderates-demand 8dbdf8374cf4
makarov-2019-trading-arbitrage-markets c137ad608ba6
malik-2024-bitcoin-multifractal-influence 5c76075ba41b
mancino-2026-sok-evolution-maximal 90abfdf9614c
maniadis-2017-replicate-not-replicate 94d217c72894
mannalath-2023-comprehensive-review-random 9247f7fe918d
mao-2020-perigee-efficient-peer 2f58f3f0bea5
mara-2015-non-parametric-methods 5beb7322a688
mardiansyah-2022-simblock-simulator-level 4071792a3001
marrel-2011-global-sensitivity-analysis 30f1c370b171
marsh-2026-mev-multiple-concurrent c0b241a36e50
marthinsen-2022-price-cost-bitcoin 2ce6c297a5f8
martynova-2018-convertible-bonds-bank 52a129d6ed5a
mason-2008-understanding-forecast 00e07314087e
materwala-2025-maximal-extractable-value 4b27140bcad5
matheson-1976-scoring-rules-continuous e7ace52e5303
matsumoto-1998-mersenne-twister-623 e0f883990f47
mazorra-2022-price-mev-towards 189ba96408ee
mazorra-2026-timing-games-probabilistic 1003a488f5b0
mazur-2025-spot-bitcoin-etfs e056de35779b
mcclelland-1995-complementary-learning 7bf5491be565
mccorry-2019-smart-contracts-bribing de96033ac4f6
mcdonald-2023-economics-open-source b1df7f145f8c
medvedev-2006-approximation-calibration 5693f755c668
medvedev-2010-pricing-american-options 5693f755c668
meghwar-2026-blockchain-technology 69d0caabc3f2
mehrabi-2025-optimal-mechanisms-demand 80176d26c3ae
meister-2024-gas-fees-ethereum eff5fa16fe22
memon-2019-simulation-model-blockchain 58a5a9513f51
menati-2023-modeling-analysis-utilizing 00327677b7c1
mensi-2023-tail-spillover-effects 0252b52b3ce4
merton-1974-pricing-corporate-debt 926265696134
merton-1976-option-pricing-when 926265696134
meshkov-2017-short-paper-revisiting c0df83d92b08
messias-2021-selfish-opaque-transaction aa7a1eeba942
messias-2023-dissecting-bitcoin-ethereum df1a2c8962a3
messias-2025-writing-wall-analyzing 7b802f9aa700
metwally-2002-brownian-bridge-fast 17f272951247
meynkhard-2019-fair-market-value 5d0d01fb45d9
miller-2013-feather-forks-sub50-blacklist 583131021fee
miller-2014-permacoin-repurposing-bitcoin a3eea8ed985e
miller-2015-shadow-bitcoin-scalable-simulation a2775c9bdb3f
miller-2026-price-efficiency 188f99674060
mirkin-2020-bdos-blockchain-denial a23cb84e25b9
mnih-2015-human-level-control-dqn c7c0735669d8
mohamed-2026-flexible-load-management 2d862535a889
mohan-2024-blockchains-mev-knapsack 0da86a379a32
moody-2001-direct-reinforcement 2a89887aa7c7
moon-2026-execution-aware-filtering b5e213c81f59
morgan-2021-spacefillr-space-filling 27c8701573f0
morgan-2023-systemic-stablecoin-brave 2e4c45589d54
moroz-2020-double-spend-counterattacks d040d87632a2
mostafa-2020-bitcoin-blockchain-peer eae5ae533741
motepalli-2023-sok-decentralized-rollups f16e4ef0356d
muhle-2012-option-pricing-multivariate 3c425e52b778
mungoli-2023-deciphering-blockchain-future 8e7a8b4e10a6
murray-2016-parallel-resampling-particle fbf23c2a7ae0
mustafa-2024-green-gold-carbon 8e76e6b960ab
n-2025-predictors-citation-rates 551317fae24e
nakamoto-2008-bitcoin-whitepaper aef8ef893b76
namaki-2026-forecasting-value-risk bde17119931d
nasekin-2019-model-driven-statistical 8e7f4a6dcd03
naumenko-2019-erlay-efficient-transaction 594606ad6932
navaux-2023-challenges-high-performance 8b133f955fd4
nayak-2016-stubborn-mining-generalizing 55dedbab5438
ndiaye-2025-blockchain-price-quantity 535d6e26d81e
neela-2025-risk-radar 19ef62f81eff
negy-2020-selfish-mining-examined 53452c07396f
neudecker-2016-timing-analysis-inferring f3bc78c7c1f7
neuman-2022-optimal-signal-adaptive f889057f965e
nguyen-2019-proof-stake-consensus 72dcacf1eb46
nicolas-2020-blockchain-system-defensive 484f9dc87c8e
nicolas-2026-bitcoin-hedge-against fd291ee5e2ba
nie-2023-time-series-64-words-patchtst d20a4303216c
nir-2018-chacha20-poly1305-ietf f19b972efdad
noda-2020-economic-analysis-difficulty 62bd0858fb15
noguer-2026-pretrained-foundation-models b4b71a0e3468
nong-2026-valuing-digital-asset d58345d3a662
notland-2025-empirical-study-governance 17ec84691f2d
novales-2018-backtesting-extreme-value 6beecf45167c
oates-2016-control-functionals-quasi 810240c8cc04
obizhaeva-2012-optimal-trading-strategy 32a1e6a79bb9
ocean-2024-datum-decentralized-template-protocol 93db713df025
oecd-2024-global-debt-report 9f6af246a721
oja-1982-simplified-neuron-pca 3ee66288c33d
okonkwo-2026-beyond-value-risk 60af5b3df1a3
okorie-2024-electricity-cryptocurrency fde0ebaddc55
olanrewaju-2024-engineering-solutions-data fef00f8a8d5b
oneill-2014-pcg-family-simple d0d002edcff9
ouyang-2024-achieving-high-convergence bddae9eb307b
owen-1995-randomly-permuted-nets 93db98687863
owen-1997-monte-carlo-variance 93db98687863
owen-1997-scrambled-net-variance 93db98687863
owen-1998-scrambling-sobol-niederreiter 93db98687863
owen-2013-better-estimation-small 93db98687863
owen-2013-variance-components-generalized 93db98687863
owen-2014-sobol-indices-shapley 93db98687863
owen-2026-error-estimation-quasi 93db98687863
page-2021-prisma-2020-statement 694d7a93662f
pagnotta-2018-equilibrium-valuation-bitcoin a7b26758fffb
pagnotta-2021-decentralizing-money-bitcoin 1bcc368552bc
pahari-2026-there-will-spam 5e6486a6cf27
pan-2006-quasi-monte-carlo 49884e7a62c9
pan-2017-etf-arbitrage-liquidity 861e388080a4
papadopoulos-2018-truth-web-mining 7b8f358828c2
parvin-2025-blockchain-technology a9e2ab73c394
paschoalin-2026-multi-memory-approach 58f643b9b7f7
pass-2017-analysis-blockchain-protocol 7986126992f0
pass-2017-fruitchains-fair-blockchain b59185e6b8e2
pasupuleti-2026-physics-informed-learning 87e76eaf03e9
patalano-2020-structural-developments-rise cf4c8169dfca
paulavi-2021-systematic-review-empirical 307785f5401b
peck-2013-bitcoin-arms-race 6ba6e7745117
pic-2025-proper-scoring-rules f078e408bc0e
piet-2022-extracting-godl-sic 814ef3890c61
pietrzak-2019-proofs-catalytic-space f10f11c8a9cc
pindza-2024-neural-network-valuing b10469751e78
pineda-1987-recurrent 05ff99456757
pinto-2025-high-frequency-dynamics efdee58946f2
pircher-2025-repowering-hydro-improving 8ab90a9c72c9
podhorsky-2023-taxing-bitcoin-difficulty c263f4a8c6e3
polcumpally-2024-blockchain-governance ba53db59498b
polemis-2021-environmental-consequences 1c4557c161f6
pollock-2015-exact-varepsilon-strong c9a88b1065df
pontiggia-2026-pathwise-roughness-bitcoin 5251b5c734d5
pop-2018-blockchain-decentralized-demand 35f5420085fc
posix-shell 2554de99919c
potts-2025-grid-planning-insights 32fbfb0f9fc4
prakash-2022-blockchain-technology-text 1efd992fa209
prat-2021-equilibrium-model-market 37166fc15e66
pugatsov-2026-blockchain-execution-dilemma 814c24d91731
punder-2026-localizing-strictly-proper 628216b12e65
puy-2020-sensitivity-analysis-pawn c815a2421b11
puy-2021-comprehensive-comparison-total 956322f6ef95
puy-2021-vars-more-intuitive c815a2421b11
puy-2022-sensobol-package-compute 7062090a729b
qi-2025-sok-bitcoin-layer 72d1b13568b6
qian-2018-multifidelity-monte-carlo 75f53c0998c1
qin-2022-quantifying-blockchain-value 5a17c7159301
radanliev-2024-rise-fall-cryptocurrencies c01aa6988ec7
radhakrishnan-2025-growing e54e0ca1fd2d
rahman-2026-energy-storage-systems d0c088da827a
rappoport-2020-arbitrage-liquidity-panel fb9e7bd3326f
razavi-2016-new-framework-comprehensive 505aced0fdf8
razi-2023-non-fungible-tokens 7d6f622ec1d9
recabarren-2017-hardening-stratum-bitcoin d79c3c807f33
rech-2022-bitcoin-transaction-fees 08f467daf221
reddy-2026-xwind-cross-site b2698d03a21a
rehman-2025-eclipse-attacks-blockchain f2f9e7152973
rehman-2026-intelligent-forecasting-linear d3dff4e02c9f
reijers-2018-now-code-runs 3e816767b890
reina-2025-decentralized-secure-blockchain b333cad0336d
rfc-2119 744ec6714131
rfc-8174 63a7daaa080f
rfc-8259 f1a6718bc92f
riard-2021-time-dilation-attacks ce58a6fa2a63
rico-2023-models-used-characterise 1ec334d26a7e
rink-2025-role-technical-chart c65b177a1dec
rizun-2015-transaction-fee-market-without-limit 2abd34543a77
rodarmor-2024-ordinals-runes-protocol-spec dca4e73d1d8a
romiti-2019-deep-dive-bitcoin fafd15ede8e1
rosenfeld-2011-analysis-bitcoin-pooled 3a362c0c53f5
rosenfeld-2014-analysis-hashrate-double 3a362c0c53f5
rosolem-2012-fully-multiple-criteria e9a6f188aea8
roughgarden-2020-transaction-fee-mechanism 89b8ceaa5460
roughgarden-2021-transaction-fee-mechanism 89b8ceaa5460
rozental-2019-essays-exchange-traded b777c275a956
rudd-2022-100-important-questions 3ee127153e11
rudd-2023-bitcoin-its-energy 5e5b9ea51e81
rudd-2025-bitcoin-supply-demand 470a9c623945
rukhiran-2024-sustainable-optimizing-proof a60623d5c025
rumelhart-1986-backpropagating-errors 9e11be9b6a4f
rust-language 7a40f66723e8
rustfmt 7a40f66723e8
rustup 7a40f66723e8
s-2025-fast-pick-freeze e874fa325ba8
s-2026-monotone-forward-expected f900b8f19d2a
saad-2020-exploring-attack-surface bc85d5697e3f
sabry-2020-cryptocurrencies-artificial 0f1a2f5c3fe9
sadikov-2026-llm-guided-evolutionary f40b7c7524ec
sagawa-2019-robust 30bffdd26600
sahoo-2026-crypto-derivatives-markets ec90b4c0bf62
sai-2021-taxonomy-centralization-public 5e7a179de47c
saito-2019-how-make-digital 624310783eee
sakurai-2025-fiberpool-leveraging-multiple f054fc63f955
salem-2025-analyzing-transaction-fee fbf1a00e18d6
salmi-2014-imex-scheme-pricing f506dcd477d4
salmon-2011-parallel-random-numbers b7fd1d51c4ce
saltelli-2002-making-best-use c0899e5edcdb
saltelli-2009-variance-sensitivity-model 36ba46b7a289
sandve-2013-ten-simple-rules f8cad9454b56
santiago-2024-risks-decentralized-finance 2536db6f211e
sapirshtein-2015-optimal-selfish-mining 7b612c53e370
sarenche-2025-bitcoin-volatile-block 20a76e28526a
sarenche-2026-towards-decentralized-mev 8741edaa5d96
sarkodie-2023-assessment-bitcoin-carbon 0807028dea42
sattath-2020-insecurity-quantum-bitcoin ef3263352cf4
savelli-2023-demand-energy-flexibility 3485ffe033b8
sayeed-2019-assessing-blockchain-consensus 1dc4a55168fc
sayeed-2020-smart-contract-attacks 8bff5ae29149
sch-2023-analyzing-decision-making 5bb1a7f41571
sch-2026-unruly-design-fee 501be21c6018
scharnowski-2026-bitcoin-blackout-proof 855fc919db99
scheuerer-2015-variogram-proper-scoring c315c153984e
scheule-2016-role-model-risk 6a2a60291e9f
schmeling-2026-crypto-carry 7248194f7cf4
schnaubelt-2021-deep-reinforcement-optimal a86e1577bb3b
schwarz-2018-mind-gap-disentangling 0b158cbfd6a4
scium-2020-demand-response-service 535e0888232f
scoleri-2021-application-quasi-monte 5d58d615ce0d
sec-2024-release-34-99306-spot-btc-etp 9f69e5d4d617
sec-2025-release-34-103571-inkind-etp 9f69e5d4d617
semantic-versioning 2c6382e4db31
settlements-2019-beyond-doomsday-economics 1b25a70baf35
sevim-2026-signals-spoils-speculative 0676a3580dbd
shao-2026-pricing-settlement-priority a1ab2c26a15c
sharma-2019-high-performance-computing 87acfbcf5540
sharma-2026-decoding-market-voices 9bb388303c8b
shazeer-2017-sparsely-gated-moe 643c34749830
shellcheck fa1d474b009f
shen-2025-blockchain-consensus-mechanisms 9e60201c898f
sheraz-2020-bitcoin-cash-stochastic 07c3e1e8ba67
shevchenko-2003-addressing-bias-monte f61e14178d49
shevchenko-2016-valuation-barrier-options 211e17dc6832
shi-2022-analysis-blockchain-consensus 66de529ac72d
shi-2025-eclipse-attacks-monero ad5b53741381
shittu-2021-blockchain-energy-trading 3c560cae184c
shleifer-1986-demand-curves-stocks 11f0b2b6fd98
shleifer-1992-liquidation-values-debt b780210f0082
shleifer-1995-limits-arbitrage b780210f0082
shleifer-2011-fire-sales-finance b780210f0082
shu-2020-real-time-bubble eb63cc3989e1
siddiqui-2020-bitcoinf-achieving-fairness fec304b6b1bc
silva-2023-review-decarbonization-high 7156120b54e4
sinai-2024-rtop-quantum-secure 906ec1fa7a82
singh-2024-braidpool-dag-decentralized-pool 288b02ac6d28
singh-2025-proof-work-consensus ec7a53621aef
six-2022-blockchain-software-patterns 095829b360e8
sobol-1967-distribution-points-cube 5e6ecafc74f5
sobol-1993-sensitivity-estimates-nonlinear 5e6ecafc74f5
sobol-2001-global-sensitivity-indices 5e6ecafc74f5
solat-2016-zeroblock-timestamp-free 61a20be2b58a
solmaz-2025-optimistic-mev-ethereum 21bfaaf2f2d1
sompolinsky-2015-secure-high-rate 57a5224bef85
sompolinsky-2016-bitcoin-security-model 57a5224bef85
sompolinsky-2018-bitcoin-underlying 57a5224bef85
sornette-2024-transaction-flows-holding 5f826358ae32
sorokin-2026-qmcpy-python-framework 42f34947d6b4
souza-2022-regularized-optimal-execution e77a0455a756
sovacool-2022-whole-systems-energy f74c30f4a411
spagnol-2019-global-sensitivity-analysis 73e321d69b97
spdx-license-list 126c4ec256d5
spurr-2020-challenging-practical-features 47fe089a2156
staenly-2025-simulating-bitcoin-price 7d03a4ee7c6f
stella-2026-econometrics-conometrics ee70c837344d
stepanova-2024-current-analysis-mining ec34fb03af5b
storti-2025-semi-parametric-dynamic 7f13c9622124
stouka-2023-centralization-fruitchains 4cc98a1d4119
stratum-v2-job-declaration-spec b953430220c8
stratum-v2-template-distribution-spec b953430220c8
strehle-2021-exclusive-mining-blockchain 6118f75e50c1
stucke-2022-simulation-front-running 9ba0aea4c4ab
su-2020-dynamic-sentiment-spillovers 03eef1f09377
sukamulya-2026-liquidity-market-tokenized 3072a7cd0fa7
sullivan-1999-data-snooping 56dc956ce622
sun-2022-spatial-analysis-global 21216dff7a15
sun-2026-towards-robust-blockchain 0dae1b6fb059
surineni-2017-performance-accuracy-trade b417e0cac4c8
sz-2017-when-null-hypothesis c0d1ba12416a
sza-2019-strongchain-transparent-proof a0a5aa83b59a
t-2011-anomalous-price-impact ad20febe6ccc
taillardat-2022-evaluating-probabilistic 7c981d8389e7
takaishi-2024-multifractality-sample-size 0fa96adc4aef
tan-2021-blockchain-governance-public 61f2d8dc16a0
tang-2023-strategic-latency-reduction 6e6ca7c4a013
tang-2026-structural-impact-bitcoin e51d5448c825
tao-2026-beyond-energy-semiconductor 3c3f221e6b9e
taplo a2cba1a4cbac
tapsell-2018-evaluation-security-bitcoin cdba9911089e
tas-2022-babylon-reusing-bitcoin b7f7be27dd09
tasi-2024-cost-effective-management a8b7f224d367
taylor-2017-forecasting-value-risk 9bff73c63bd9
taylor-2019-forecast-combinations-value 9bff73c63bd9
teerachannarong-2019-does-introduction 794b382f26fa
teutsch-2017-when-cryptocurrencies-mine 0f2f68d5e10b
thasnimol-2020-paradigm-revolution-grid 54fc3cb3bb5b
thukral-2021-emergence-blockchain-peer 6a1014b87057
tini-2023-adverse-selection-cryptocurrency 6f70a95e2e04
tjiam-2021-your-smart-contracts 846aaea91241
todorov-2025-efficient-evaluation-sobol a50661cea48c
tolo-2020-crises-recurrent 6c515bb7ba1d
tomescu-2017-catena-efficient-non d902e80a6135
toml 357e8186e135
tovanich-2022-evolution-mining-pools 362a1f1811e6
tran-2020-stealthier-partitioning-attack d80193b44d45
tran-2024-order-book-inspired d41569d0aa9d
triki-2022-contingent-convertible-lease 5a5306a4a7ca
trimborn-2024-influencer-detection-meets 9e81e8304b88
tripathi-2022-empirical-analysis-potential 23ba25446acb
trolle-2008-general-stochastic-volatility ce913a79b5d5
trolle-2009-unspanned-stochastic-pricing ce913a79b5d5
truc-2022-comparison-methods-forecasting 4cfd1dd10f53
tsabary-2018-gap-game 30159b08b531
tsabary-2021-mad-htlc-because 8a5864949712
umar-2026-blockchain-integrated-model 0fcb9ae0cab3
valastro-2024-did-superbowl-curse 2d23e646bbef
valta-2016-strategic-default-debt f685a487f8c6
vaswani-2017-attention-is-all-you-need a1ea42442067
veiga-2014-global-sensitivity-analysis b7ad48e8bee7
veiga-2021-kernel-anova-decomposition b7ad48e8bee7
velick-2023-renewable-energy-transition 103675a8c215
venkatesan-2024-blockchain-security-hybrid 05c6f39edde8
vesel-2019-efficient-computation-sobol 1e5fa2f2b092
vogginger-2024-neuromorphic-hardware-data 04b5fe54c4b7
voica-2026-energy-demand-infrastructure a214f1aa03f2
voight-2011-p2pool-decentralized-mining-pool 9da643e88198
vostrikov-2025-unpacking-maximum-value 3a56799e8763
vranken-2017-sustainability-bitcoin 4989326bb24b
vries-2018-bitcoin-growing-energy 733ba34cab1d
vries-2019-renewable-energy-will 733ba34cab1d
vrugt-2024-distribution-model-evaluation 46cdcc123ec1
vukoli-2016-quest-scalable-blockchain dc3d1f58cd91
vyzovitis-2020-gossipsub-attack-resilient a4f414898e44
waghmare-2025-proper-scoring-rules 85e685389b88
waibel-1989-time-delay-neural-networks 718d61e9c4c9
wang-2007-three-essays-corporate 35b04b092e79
wang-2019-survey-consensus-mechanisms 0a7a73f86d1d
wang-2020-measurement-analysis-bitcoin 7a1aba4e73fb
wang-2021-forkdec-accurate-detection 3d39c3a6e59c
wang-2022-effects-central-bank 5439023406a4
wang-2022-platform-free-proof 6bdac2f47a40
wang-2022-power-type-derivatives d815d0aa9bc2
wang-2024-cryptocurrency-aftermath-impact b582dc7dea8f
wang-2026-blockspace-pressure-analysis 6a2ec83e898a
wang-2026-evaluation-two-vulnerable 78f9040d80ad
wang-2026-framework-combined-transaction 4be42a61ef8a
wang-2026-semi-closed-form 78f9040d80ad
watkins-1992-q-learning 021ee3d4c951
webster-2023-handbook-price-impact d0a8eed021a2
wei-2020-multi-stage-sensitivity 60bcdc48d5b6
weintraub-2022-flash-bot-pan 6e32c1a9ebbd
wessel-2025-improving-probabilistic-wind c84fcb80fbbe
westland-2021-trade-informativeness 3abc68ae34c8
wiedenmann-2026-bitcoin-ordinals-analysis 6350456e3aef
wijewardhana-2024-examining-attacks-proof 5fe6010103a3
williams-2026-power-flexible-data 20cd9cc90aad
winston-2020-monotone-equilibrium 9ad26bab3380
winzer-2019-temporary-censorship-attacks 8113c27724c3
woebbeking-2021-cryptocurrency-volatility 38815e69a4f5
wong-2002-pricing-corporate-debt 8338d32b1743
wright-2026-beyond-permissionless-rule 67a98caa95f7
wright-2026-pool-operator-concentration 67a98caa95f7
wu-2024-strategic-bidding-wars f8f3bfdf7592
wu-2025-cryptocurrency-risk-management b00e472879ba
wu-2026-analysis-pricing-biases 42bbe2147d08
wu-2026-strategic-bidding-incentives f8f3bfdf7592
wu-2026-wait-probe-arbitrage 4e6e44b581bc
xiao-2020-modeling-impact-network eae5ff969a48
xu-2023-survey-blockchain-consensus 6b737bda54a4
xu-2024-efficient-risk-estimation 5a3a0a49f409
xu-2026-ghostcite-large-scale 57d1ac8fadc4
yaish-2023-correct-cryptocurrency-asic-pricing ee1e0ca8d2f1
yaml f599902cdba0
yanagisawa-2023-proper-scoring-rules be747259b0bf
yang-2019-delegated-proof-stake 76e8a36bde02
yang-2023-exchange-traded-fund 5123a328e067
yang-2026-multi-objective-optimization cff0ff7b4bff
yang-2026-valuation-engines-market 14932b3f256a
yao-2018-incentive-analysis-some d42af4c71c0c
yao-2021-investor-attention-idiosyncratic 666fa062dab1
yarandi-2026-uncertainty-aware-transactive bc9e8167a2be
ye-2025-overlapping-coalition-game d97fe204cdb4
yeboah-2026-cryptocurrency-integration a8e80cb6faa7
yemi-2026-assessing-itcoin-viability ab3a1aeb9a66
yeo-2026-rational-censorship-attack d4d4afd16595
yi-2023-market-efficiency-cryptocurrency 50dbb37863a1
yiu-2021-overview-forks-coordination 512f554ffdd1
yli-2016-where-current-research 36b3efde946c
yousafzai-2025-blockchain-metaverse-recent cf5bd620b8bd
yu-2010-mcmc-estimation-jump 58e2670495db
yu-2018-design-implementation-evaluation a3e671a3c83d
yuan-2023-comparison-analysis-exchange a77678b74a6c
yudha-2024-bitcoin-adoption-strategy 94d4c601c95c
yue-2023-event-analysis-bitcoin 1c42468f2796
z-2024-playing-mev-game 702d2f790b41
z-2024-study-mev-extraction 210749adea5b
z-2024-who-wins-ethereum 9b35253a19ce
zaghloul-2020-bitcoin-blockchain-security 7fd1e4d80259
zahedi-2023-life-cycle-assessment e7b4367150ee
zamo-2017-estimation-continuous-ranked bec4149dc524
zarinelli-2015-beyond-square-root-impact e28c0b270352
zawy12-2018-lwma-difficulty-algorithms face4255812d
zeng-2019-seele-new-anti 1923316bd13a
zeng-2023-transformers-effective-time-series dbee4c9c0bc8
zhang-2012-fast-fourier-transform 6452c6cc8496
zhang-2015-markov-chain-approximation 707fbc975e93
zhang-2019-lay-down-common b34d0a63c4d5
zhang-2020-deep-learning-portfolio-optimization 48dfcba56e75
zhang-2020-load-probability-density 95c9259fad1c
zhang-2022-jump-not-jump a5b2f47cb6f7
zhang-2022-sok-blockchain-decentralization 13a3864817df
zhang-2023-examining-green-finance 1cb04759acfc
zhang-2023-option-pricing-fractional 4ffe3ea867e9
zhang-2023-survey-deep-learning aee8ddeb7fac
zhang-2023-understand-waiting-time 6e6400d67ed9
zhang-2024-denial-service-attack 32614aff75c4
zhang-2024-forward-starting-option 264c98ac527f
zhang-2025-deep-learning-analysis 04d78b71135d
zhang-2025-unlocking-flexibilities-data 5e0bb138f2b6
zhang-2026-carbon-aware-compute fbef822c7e3a
zhao-2021-dynamic-transaction-storage 44e5b25f4360
zhao-2023-emerging-information-smart 7dd6d3faaf37
zhao-2024-energy-blockchain-smart 8023ecebe03d
zherlitsyn-2026-benchmarking-machine-joint 22d5efa26469
zhivkov-2026-two-tiered-structure bf7851a21d86
zhou-2019-blockchain-witness-model 727c39f615f4
zhou-2020-solutions-scalability-blockchain 560ad7bf2f3a
zhu-2006-empirical-comparison-credit 14839ce01bd3
zouari-2026-landauer-economic-temperature 5e23692ad638
zur-2020-efficient-mdp-analysis 5c728dc47e32
zwitter-2020-decentralized-network-future 7fc1ebb86ede"""
