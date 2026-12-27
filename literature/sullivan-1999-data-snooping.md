---
title: "Data-Snooping, Technical Trading Rule Performance, and the Bootstrap"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "sullivan-1999-data-snooping"
---
# Data-Snooping, Technical Trading Rule Performance, and the Bootstrap

This record registers and evaluates *Data-Snooping, Technical Trading Rule Performance, and the Bootstrap* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sullivan, R., Timmermann, A., & White, H. (1999). *Data-Snooping, Technical Trading Rule Performance, and the Bootstrap*. The Journal of Finance, *54*(5), 1647-1691. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1111/0022-1082.00163).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sullivan-1999-data-snooping",
  "type": "article-journal",
  "title": "Data-Snooping, Technical Trading Rule Performance, and the Bootstrap",
  "author": [
    {
      "given": "Ryan",
      "family": "Sullivan"
    },
    {
      "given": "Allan",
      "family": "Timmermann"
    },
    {
      "given": "Halbert",
      "family": "White"
    }
  ],
  "container-title": "The Journal of Finance",
  "volume": "54",
  "issue": "5",
  "page": "1647-1691",
  "issued": {
    "date-parts": [
      [
        1999
      ]
    ]
  },
  "accessed": {
    "date-parts": [
      [
        2026,
        12,
        27
      ]
    ]
  },
  "URL": "https://doi.org/10.1111/0022-1082.00163",
  "DOI": "10.1111/0022-1082.00163"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1111/0022-1082.00163`, OpenAlex `W2143152597`; inspected verbatim OpenAlex abstract; `1295` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated simple-rule benchmark prior-art record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `91/100`: methodological rigor `25/25`, coupled-model relevance `22/25`, citation authority `24/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Related Work Simple-Rule Benchmark Prior Art (`#sec-prior`) across **M3, M5**.

Applies White's Reality Check bootstrap across an expanded universe of technical trading rules over 100 years of daily Dow Jones Industrial Average data to quantify and correct for data-snooping bias. Specific anchor note: Documents foundational multi-rule, century-scale equity benchmark testing cited in Related Work (`#sec-prior`), bounding the novelty claim of our fixed 20-round simple-rule battery. Source-specific methodological boundary: Evaluates technical trading rules against buy-and-hold on a single equity index rather than auditing iterative forecast, policy, and simulation-repair rounds across daily three-asset decisions.
