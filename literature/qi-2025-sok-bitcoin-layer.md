---
title: "SoK: Bitcoin Layer Two (L2)"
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
reference_key: "qi-2025-sok-bitcoin-layer"
---
# SoK: Bitcoin Layer Two (L2)

This record registers and evaluates *SoK: Bitcoin Layer Two (L2)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Qi, M., Wang, Q., Wang, Z., Schneider, M., Zhu, T., Chen, S., Knottenbelt, W. J., & Hardjono, T. (2025). *SoK: Bitcoin Layer Two (L2)*. ACM Computing Surveys. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3763232).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "qi-2025-sok-bitcoin-layer",
  "type": "article-journal",
  "title": "SoK: Bitcoin Layer Two (L2)",
  "author": [
    {
      "given": "Minfeng",
      "family": "Qi"
    },
    {
      "given": "Qin",
      "family": "Wang"
    },
    {
      "given": "Zhipeng",
      "family": "Wang"
    },
    {
      "given": "Manvir",
      "family": "Schneider"
    },
    {
      "given": "Tianqing",
      "family": "Zhu"
    },
    {
      "given": "Shiping",
      "family": "Chen"
    },
    {
      "given": "William J.",
      "family": "Knottenbelt"
    },
    {
      "given": "Thomas",
      "family": "Hardjono"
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
  "URL": "https://doi.org/10.1145/3763232",
  "DOI": "10.1145/3763232"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3763232`, arXiv `2409.02650`, OpenAlex `W4413877603`). Inspected abstract and bibliographic scope (1193 characters of registry abstract text; `21` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e6fcc59e61003f9dc5114b9e5b320c49966e895232695c9b5778d713bdf202fc`) are staged outside version control under gitignored `literature/downloads/metadata/qi-2025-sok-bitcoin-layer.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
