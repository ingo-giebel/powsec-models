---
title: "Unaligned Incentives: Pricing Attacks Against Blockchain Rollups"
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
reference_key: "chaliasos-2025-unaligned-incentives"
---
# Unaligned Incentives: Pricing Attacks Against Blockchain Rollups

This record registers and evaluates *Unaligned Incentives: Pricing Attacks Against Blockchain Rollups* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chaliasos, S., Swann, C., Pilehchiha, S., Mohnblatt, N., Livshits, B., & Kattis, A. (2025). *Unaligned Incentives: Pricing Attacks Against Blockchain Rollups*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2509.17126).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chaliasos-2025-unaligned-incentives",
  "type": "report",
  "title": "Unaligned Incentives: Pricing Attacks Against Blockchain Rollups",
  "author": [
    {
      "given": "Stefanos",
      "family": "Chaliasos"
    },
    {
      "given": "Conner",
      "family": "Swann"
    },
    {
      "given": "Sina",
      "family": "Pilehchiha"
    },
    {
      "given": "Nicolas",
      "family": "Mohnblatt"
    },
    {
      "given": "Benjamin",
      "family": "Livshits"
    },
    {
      "given": "Assimakis",
      "family": "Kattis"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2509.17126",
  "DOI": "10.48550/arxiv.2509.17126"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2509.17126`, arXiv `2509.17126`, OpenAlex `W4414746080`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `538019` bytes, SHA-256 `7826ffe957c2491c9fa1ce9c03b67dad6711fed838cc14c03cdaf97f2dca7fc3`) and full registry metadata snapshot (SHA-256 `b4c46617069091cb396a5030dcd2d3995149003798b2d0d084e8afd4b745ea04`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
