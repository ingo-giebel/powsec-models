---
title: "SoK: Stablecoins in Retail Payments"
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
reference_key: "li-2026-sok-stablecoins-retail"
---
# SoK: Stablecoins in Retail Payments

This record registers and evaluates *SoK: Stablecoins in Retail Payments* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Li, Y., Xiang, Y., Wang, Q., Yuen, T. H., Deppeler, A., & Yu, J. (2026). *SoK: Stablecoins in Retail Payments*. IEEE International Conference on Blockchain and Cryptocurrency (ICBC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/icbc67748.2026.11575527).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "li-2026-sok-stablecoins-retail",
  "type": "paper-conference",
  "title": "SoK: Stablecoins in Retail Payments",
  "author": [
    {
      "given": "Yuquan",
      "family": "Li"
    },
    {
      "given": "Yuexin",
      "family": "Xiang"
    },
    {
      "given": "Qin",
      "family": "Wang"
    },
    {
      "given": "Tsz Hon",
      "family": "Yuen"
    },
    {
      "given": "Andreas",
      "family": "Deppeler"
    },
    {
      "given": "Jiangshan",
      "family": "Yu"
    }
  ],
  "container-title": "IEEE International Conference on Blockchain and Cryptocurrency (ICBC)",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1109/icbc67748.2026.11575527",
  "DOI": "10.1109/icbc67748.2026.11575527"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/icbc67748.2026.11575527`, arXiv `2601.00196`, OpenAlex `W7166814866`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `9` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `824869` bytes, SHA-256 `bb6abe3808b65c419fc7bd40aa72b2081cb8e2eda13b6d74084fd0f0ddec5722`) and full registry metadata snapshot (SHA-256 `9169a163a12d2fbdfea57871b30c1b56325a71b7a14f18ba6204c66a53c7e92c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
