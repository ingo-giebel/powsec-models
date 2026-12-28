---
title: "Extracting Godl (sic) from the Salt Mines: Ethereum Miners Extracting Value"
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
reference_key: "piet-2022-extracting-godl-sic"
---
# Extracting Godl (sic) from the Salt Mines: Ethereum Miners Extracting Value

This record registers and evaluates *Extracting Godl (sic) from the Salt Mines: Ethereum Miners Extracting Value* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Piet, J., Fairoze, J., & Weaver, N. C. (2022). *Extracting Godl (sic) from the Salt Mines: Ethereum Miners Extracting Value*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2203.15930).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "piet-2022-extracting-godl-sic",
  "type": "report",
  "title": "Extracting Godl (sic) from the Salt Mines: Ethereum Miners Extracting Value",
  "author": [
    {
      "given": "Julien",
      "family": "Piet"
    },
    {
      "given": "Jaiden",
      "family": "Fairoze"
    },
    {
      "given": "Nicholas C.",
      "family": "Weaver"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2203.15930",
  "DOI": "10.48550/arxiv.2203.15930"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2203.15930`, arXiv `2203.15930`, OpenAlex `W4221148602`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `70` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `5720374` bytes, SHA-256 `7ae58652c802105d7540e897fcb27b8108a790afe284d4b85faedfeb0830fd51`) and full registry metadata snapshot (SHA-256 `9c4df583d3841885d67b22000936d809e1211263c3df6dc53423ee9483c8481e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
