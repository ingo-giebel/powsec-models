---
title: "Performance Modeling of Public Permissionless Blockchains: A Survey"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "esmaili-2025-performance-modeling-public"
---
# Performance Modeling of Public Permissionless Blockchains: A Survey

This record registers and evaluates *Performance Modeling of Public Permissionless Blockchains: A Survey* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Esmaili, M., & Christensen, K. J. (2025). *Performance Modeling of Public Permissionless Blockchains: A Survey*. ACM Computing Surveys. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3715094).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "esmaili-2025-performance-modeling-public",
  "type": "article-journal",
  "title": "Performance Modeling of Public Permissionless Blockchains: A Survey",
  "author": [
    {
      "given": "Molud",
      "family": "Esmaili"
    },
    {
      "given": "Kenneth J.",
      "family": "Christensen"
    }
  ],
  "container-title": "ACM Computing Surveys",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1145/3715094",
  "DOI": "10.1145/3715094"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3715094`, arXiv `2402.18049`, OpenAlex `W4406803256`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `33` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2092051` bytes, SHA-256 `bfa06438259d5e01e5b60b0aff9527919b248703cf298b877f31428e262cb712`) and full registry metadata snapshot (SHA-256 `dcec2548ae3081460b2bbe3fb95b26340aa33ace8149aa3e37ee2660293b8131`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
