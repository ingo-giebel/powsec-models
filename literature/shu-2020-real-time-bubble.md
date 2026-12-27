---
title: "Real-time prediction of Bitcoin bubble crashes"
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
reference_key: "shu-2020-real-time-bubble"
---
# Real-time prediction of Bitcoin bubble crashes

This record registers and evaluates *Real-time prediction of Bitcoin bubble crashes* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Shu, M., & Zhu, W. (2020). *Real-time prediction of Bitcoin bubble crashes*. Physica A: Statistical Mechanics and its Applications, *548*, 124477. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1016/j.physa.2020.124477).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "shu-2020-real-time-bubble",
  "type": "article-journal",
  "title": "Real-time prediction of Bitcoin bubble crashes",
  "author": [
    {
      "given": "Min",
      "family": "Shu"
    },
    {
      "given": "Wei",
      "family": "Zhu"
    }
  ],
  "container-title": "Physica A: Statistical Mechanics and its Applications",
  "volume": "548",
  "page": "124477",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1016/j.physa.2020.124477",
  "DOI": "10.1016/j.physa.2020.124477"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref, OpenAlex, and arXiv` (DOI `10.1016/j.physa.2020.124477`, arXiv `1905.09647`, OpenAlex `W3011772139`; inspected verbatim arXiv abstract; `89` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated crash-detection citation-verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `21/25`, coupled-model relevance `24/25`, citation authority `20/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Bitcoin Storm-Network Discussion (`#sec-storm`) across **M3, M5**.

Evaluates the log-periodic power-law singularity (`LPPLS`) confidence indicator on Bitcoin price series, finding that daily-data LPPLS fails to provide effective warnings during rapid short-lived price fluctuations whereas higher-frequency 1-hour and 30-minute intraday LPPLS variants effectively detect bubbles and forecast crashes. Specific anchor note: Supports the distinction in the Bitcoin price-only crash discussion (`paper/paper.qmd`) between daily-frequency failure on abrupt drops and intraday LPPLS detection. Source-specific methodological boundary: Intraday LPPLS performance depends on high-frequency sampling windows and retrospective parameter bands tested on 2017-2019 Bitcoin episodes.
