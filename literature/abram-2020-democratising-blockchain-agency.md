---
title: "Democratising blockchain: A minimal agency consensus model"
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
reference_key: "abram-2020-democratising-blockchain-agency"
---
# Democratising blockchain: A minimal agency consensus model

This record registers and evaluates *Democratising blockchain: A minimal agency consensus model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Abram, M., Galindo, D., Honerkamp, D., Ward, J., & Wong, J. (2020). *Democratising blockchain: A minimal agency consensus model*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2006.05390).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "abram-2020-democratising-blockchain-agency",
  "type": "report",
  "title": "Democratising blockchain: A minimal agency consensus model",
  "author": [
    {
      "given": "Marcin",
      "family": "Abram"
    },
    {
      "given": "David",
      "family": "Galindo"
    },
    {
      "given": "Daniel",
      "family": "Honerkamp"
    },
    {
      "given": "Jonathan",
      "family": "Ward"
    },
    {
      "given": "Jin\u2010Mann",
      "family": "Wong"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.48550/arxiv.2006.05390",
  "DOI": "10.48550/arxiv.2006.05390"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2006.05390`, arXiv `2006.05390`, OpenAlex `W3035402929`). Inspected abstract and bibliographic scope (693 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `179819` bytes, SHA-256 `c2a376304a54dbc01421c2a099068973b1f565629f006ece793c9081a86c216d`) and full registry metadata snapshot (SHA-256 `cc27f69999182000ad27fdcdd6024a80cf2efa8531930ec605ab67c960241457`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `63/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
