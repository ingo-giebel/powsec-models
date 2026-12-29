---
title: "Revisiting the Primitives of Transaction Fee Mechanism Design"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "ganesh-2024-revisiting-primitives-fee"
---
# Revisiting the Primitives of Transaction Fee Mechanism Design

This record registers and evaluates *Revisiting the Primitives of Transaction Fee Mechanism Design* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ganesh, A., Thomas, C., & Weinberg, S. M. (2024). *Revisiting the Primitives of Transaction Fee Mechanism Design*. ACM Conference on Economics and Computation (EC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3670865.3673621).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ganesh-2024-revisiting-primitives-fee",
  "type": "paper-conference",
  "title": "Revisiting the Primitives of Transaction Fee Mechanism Design",
  "author": [
    {
      "given": "Aadityan",
      "family": "Ganesh"
    },
    {
      "given": "Clayton",
      "family": "Thomas"
    },
    {
      "given": "Seth Matthew",
      "family": "Weinberg"
    }
  ],
  "container-title": "ACM Conference on Economics and Computation (EC)",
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
  "URL": "https://doi.org/10.1145/3670865.3673621",
  "DOI": "10.1145/3670865.3673621"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3670865.3673621`, arXiv `2410.07566`, OpenAlex `W4403364499`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `20` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1005499` bytes, SHA-256 `d1711b9484b0a9c48fdb63d2a0704b963db36492b58b374175f2e16d5b6615d8`) and full registry metadata snapshot (SHA-256 `b6ff87c77c7d9b93cd4fcdbd988eb249d9683fe1515d66f94cfe8c8aa28e8172`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
