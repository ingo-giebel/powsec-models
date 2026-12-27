"""Regression contracts for bibliography integrity and the literature register."""

from __future__ import annotations

import json
import pathlib
import re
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
