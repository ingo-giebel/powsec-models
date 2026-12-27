---
title: "An evaluation of cryptocurrency payment channel networks and their privacy implications"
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
reference_key: "akkaya-2021-evaluation-cryptocurrency"
---
# An evaluation of cryptocurrency payment channel networks and their privacy implications

This record registers and evaluates *An evaluation of cryptocurrency payment channel networks and their privacy implications* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Akkaya, K., Mercan, S., & Erdin, E. (2021). *An evaluation of cryptocurrency payment channel networks and their privacy implications*. ITU Journal on Future and Evolving Technologies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.52953/clbl7402).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "akkaya-2021-evaluation-cryptocurrency",
  "type": "article-journal",
  "title": "An evaluation of cryptocurrency payment channel networks and their privacy implications",
  "author": [
    {
      "given": "Kemal",
      "family": "Akkaya"
    },
    {
      "given": "Suat",
      "family": "Mercan"
    },
    {
      "given": "Enes",
      "family": "Erdin"
    }
  ],
  "container-title": "ITU Journal on Future and Evolving Technologies",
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
  "URL": "https://doi.org/10.52953/clbl7402",
  "DOI": "10.52953/clbl7402"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.52953/clbl7402`, arXiv `2102.02659`, OpenAlex `W3204779980`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `31` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1452026` bytes, SHA-256 `04974cfce2bb7e7aca8543ca621ed7eb81d82c7db4c16c7255556ce5fb2377ec`) and full registry metadata snapshot (SHA-256 `5093c9dd3244b4c8881f06b9d59ddc6f2c2f63ad5392d037f8ad7e03b4f3ada0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
