---
title: "Blockchains, MEV and the knapsack problem: a primer"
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
reference_key: "mohan-2024-blockchains-mev-knapsack"
---
# Blockchains, MEV and the knapsack problem: a primer

This record registers and evaluates *Blockchains, MEV and the knapsack problem: a primer* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mohan, V., & Khezr, P. (2024). *Blockchains, MEV and the knapsack problem: a primer*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2403.19077).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mohan-2024-blockchains-mev-knapsack",
  "type": "report",
  "title": "Blockchains, MEV and the knapsack problem: a primer",
  "author": [
    {
      "given": "Vijay",
      "family": "Mohan"
    },
    {
      "given": "Peyman",
      "family": "Khezr"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.48550/arxiv.2403.19077",
  "DOI": "10.48550/arxiv.2403.19077"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2403.19077`, arXiv `2403.19077`, OpenAlex `W4393335301`). Inspected abstract and bibliographic scope (894 characters of registry abstract text; `7` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1112309` bytes, SHA-256 `2fd4ace514b74670f3a44e7171744b4fe0698a6f4666d9cc1e0405598d99669c`) and full registry metadata snapshot (SHA-256 `60b617465e9533b178c2ca2d4443c04ea732e7d7eb0824d8ac674a7a6aaab6c8`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
