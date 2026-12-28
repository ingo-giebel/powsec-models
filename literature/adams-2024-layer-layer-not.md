---
title: "Layer 2 be or Layer not 2 be: Scaling on Uniswap v3"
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
reference_key: "adams-2024-layer-layer-not"
---
# Layer 2 be or Layer not 2 be: Scaling on Uniswap v3

This record registers and evaluates *Layer 2 be or Layer not 2 be: Scaling on Uniswap v3* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Adams, A. (2024). *Layer 2 be or Layer not 2 be: Scaling on Uniswap v3*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2403.09494).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "adams-2024-layer-layer-not",
  "type": "report",
  "title": "Layer 2 be or Layer not 2 be: Scaling on Uniswap v3",
  "author": [
    {
      "given": "Austin",
      "family": "Adams"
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
  "URL": "https://doi.org/10.48550/arxiv.2403.09494",
  "DOI": "10.48550/arxiv.2403.09494"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2403.09494`, arXiv `2403.09494`, OpenAlex `W4392873895`). Inspected abstract and bibliographic scope (1026 characters of registry abstract text; `7` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1710073` bytes, SHA-256 `e1b1d6e4519263f14b2474ee958b1ec6ea501284c5299bf7fef829cd2b586620`) and full registry metadata snapshot (SHA-256 `ec06c7279eeacaaa23575f751c5fafa79ccfdd0e02dba5c6804c1ed61976f997`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `66/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
