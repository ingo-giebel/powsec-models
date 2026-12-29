---
title: "Dynamic posted-price mechanisms for the blockchain transaction-fee market"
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
reference_key: "ferreira-2021-dynamic-posted-price"
---
# Dynamic posted-price mechanisms for the blockchain transaction-fee market

This record registers and evaluates *Dynamic posted-price mechanisms for the blockchain transaction-fee market* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ferreira, M. V. X., Moroz, D. J., Parkes, D. C., & Stern, M. (2021). *Dynamic posted-price mechanisms for the blockchain transaction-fee market*. ACM Conference on Advances in Financial Technologies (AFT). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3479722.3480991).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ferreira-2021-dynamic-posted-price",
  "type": "paper-conference",
  "title": "Dynamic posted-price mechanisms for the blockchain transaction-fee market",
  "author": [
    {
      "given": "Matheus V. X.",
      "family": "Ferreira"
    },
    {
      "given": "Daniel J.",
      "family": "Moroz"
    },
    {
      "given": "David C.",
      "family": "Parkes"
    },
    {
      "given": "Mitchell",
      "family": "Stern"
    }
  ],
  "container-title": "ACM Conference on Advances in Financial Technologies (AFT)",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1145/3479722.3480991",
  "DOI": "10.1145/3479722.3480991"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3479722.3480991`, arXiv `2103.14144`, OpenAlex `W3151460710`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `75` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `5123707` bytes, SHA-256 `df417b756cf24802c2d04f472512d7a0527b09a1bb762f56415fb03cf6b5a56f`) and full registry metadata snapshot (SHA-256 `ef2e674b43e983d986a95a2aa139496b12bc599802ce22cec3ccf9f0e933f282`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Ferreira-Moroz-Parkes-Stern AFT'21 dynamic posted-price transaction-fee mechanism design. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
