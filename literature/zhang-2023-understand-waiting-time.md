---
title: "Understand Waiting Time in Transaction Fee Mechanism: An Interdisciplinary Perspective"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "zhang-2023-understand-waiting-time"
---
# Understand Waiting Time in Transaction Fee Mechanism: An Interdisciplinary Perspective

This record registers and evaluates *Understand Waiting Time in Transaction Fee Mechanism: An Interdisciplinary Perspective* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, L., & Zhang, F. (2023). *Understand Waiting Time in Transaction Fee Mechanism: An Interdisciplinary Perspective*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2305.02552).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2023-understand-waiting-time",
  "type": "report",
  "title": "Understand Waiting Time in Transaction Fee Mechanism: An Interdisciplinary Perspective",
  "author": [
    {
      "given": "Luyao",
      "family": "Zhang"
    },
    {
      "given": "Fan",
      "family": "Zhang"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2023
      ]
    ]
  },
  "accessed": {
    "date-parts": [
      [
        2026,
        12,
        7
      ]
    ]
  },
  "URL": "https://doi.org/10.48550/arxiv.2305.02552",
  "DOI": "10.48550/arxiv.2305.02552"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2305.02552`, arXiv `2305.02552`, OpenAlex `W4372272941`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `33` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `11323298` bytes, SHA-256 `56a6df848d0eb85044c06e9545d731b9b5a71c253df269046c6b89b26d88cfbd`) and full registry metadata snapshot (SHA-256 `50d1dc5d3894af57e3d8df1bdcc62e582b0f3fe9794d2c1b72c34f1471d55e65`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
