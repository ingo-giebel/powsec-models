---
title: "Price of MEV: Towards a Game Theoretical Approach to MEV"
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
reference_key: "mazorra-2022-price-mev-towards"
---
# Price of MEV: Towards a Game Theoretical Approach to MEV

This record registers and evaluates *Price of MEV: Towards a Game Theoretical Approach to MEV* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mazorra, B., Reynolds, M., & Daza, V. (2022). *Price of MEV: Towards a Game Theoretical Approach to MEV*. Proceedings of the 2022 ACM CCS Workshop on Decentralized Finance and Security. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3560832.3563433).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mazorra-2022-price-mev-towards",
  "type": "paper-conference",
  "title": "Price of MEV: Towards a Game Theoretical Approach to MEV",
  "author": [
    {
      "given": "Bruno",
      "family": "Mazorra"
    },
    {
      "given": "Michael",
      "family": "Reynolds"
    },
    {
      "given": "Vanesa",
      "family": "Daza"
    }
  ],
  "container-title": "Proceedings of the 2022 ACM CCS Workshop on Decentralized Finance and Security",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1145/3560832.3563433",
  "DOI": "10.1145/3560832.3563433"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3560832.3563433`, arXiv `2208.13464`, OpenAlex `W4308219223`). Inspected abstract and bibliographic scope (1199 characters of registry abstract text; `37` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `581276` bytes, SHA-256 `4c755d811eff147227a9d3bfab30894b1ab4d31811ebb474a6a3680b226ba763`) and full registry metadata snapshot (SHA-256 `98b410982daeecf3cadd70e9e5bdd86f1466e4fd85e1ccee71793b2feeafe044`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
