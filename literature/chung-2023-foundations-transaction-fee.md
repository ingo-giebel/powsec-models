---
title: "Foundations of Transaction Fee Mechanism Design"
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
reference_key: "chung-2023-foundations-transaction-fee"
---
# Foundations of Transaction Fee Mechanism Design

This record registers and evaluates *Foundations of Transaction Fee Mechanism Design* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chung, H., & Shi, E. (2023). *Foundations of Transaction Fee Mechanism Design*. Proceedings of the 2023 Annual ACM-SIAM Symposium on Discrete Algorithms (SODA). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/1.9781611977554.ch150).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chung-2023-foundations-transaction-fee",
  "type": "paper-conference",
  "title": "Foundations of Transaction Fee Mechanism Design",
  "author": [
    {
      "given": "Hao",
      "family": "Chung"
    },
    {
      "given": "Elaine",
      "family": "Shi"
    }
  ],
  "container-title": "Proceedings of the 2023 Annual ACM-SIAM Symposium on Discrete Algorithms (SODA)",
  "publisher": "Society for Industrial and Applied Mathematics",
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
  "URL": "https://doi.org/10.1137/1.9781611977554.ch150",
  "DOI": "10.1137/1.9781611977554.ch150"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/1.9781611977554.ch150`, arXiv `2111.03151`, OpenAlex `W3211582955`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `139` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `614718` bytes, SHA-256 `0ce551b3524d1f4df4113cee28c3f6ce1f31a1694cc9048c291e24b67a5f294e`) and full registry metadata snapshot (SHA-256 `e9b5975270db5ccc092e5a872960050977ee5c129a95adbb17910604cb582a6d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Chung & Shi SODA'23 impossibility theorems for dream transaction-fee mechanisms. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
