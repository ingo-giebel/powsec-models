---
title: "SoK: The Evolution of Maximal Extractable Value, From Miners to Cross-Chain"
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
reference_key: "mancino-2026-sok-evolution-maximal"
---
# SoK: The Evolution of Maximal Extractable Value, From Miners to Cross-Chain

This record registers and evaluates *SoK: The Evolution of Maximal Extractable Value, From Miners to Cross-Chain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mancino, D., & Sevim, H. O. (2026). *SoK: The Evolution of Maximal Extractable Value, From Miners to Cross-Chain*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2603.07716).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mancino-2026-sok-evolution-maximal",
  "type": "report",
  "title": "SoK: The Evolution of Maximal Extractable Value, From Miners to Cross-Chain",
  "author": [
    {
      "given": "Davide",
      "family": "Mancino"
    },
    {
      "given": "Hasret Ozan",
      "family": "Sevim"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2603.07716",
  "DOI": "10.48550/arxiv.2603.07716"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2603.07716`, arXiv `2603.07716`, OpenAlex `W7134842562`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `4` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `379512` bytes, SHA-256 `af92b3e5303f91332f135eb28642ed8b722da3fdbe7adde2900043656a1b69ff`) and full registry metadata snapshot (SHA-256 `4b2de60ad92d04ca0f2a4bb821fad1640b426a525243c6e75abfd71df70b6347`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
