---
title: "SoK: Decentralized Sequencers for Rollups"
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
reference_key: "motepalli-2023-sok-decentralized-rollups"
---
# SoK: Decentralized Sequencers for Rollups

This record registers and evaluates *SoK: Decentralized Sequencers for Rollups* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Motepalli, S., de Souza, L. F., & Livshits, B. (2023). *SoK: Decentralized Sequencers for Rollups*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2310.03616).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "motepalli-2023-sok-decentralized-rollups",
  "type": "report",
  "title": "SoK: Decentralized Sequencers for Rollups",
  "author": [
    {
      "given": "Shashank",
      "family": "Motepalli"
    },
    {
      "given": "Luciano Freitas",
      "family": "de Souza"
    },
    {
      "given": "Benjamin",
      "family": "Livshits"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.48550/arxiv.2310.03616",
  "DOI": "10.48550/arxiv.2310.03616"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2310.03616`, arXiv `2310.03616`, OpenAlex `W4387427800`). Inspected abstract and bibliographic scope (833 characters of registry abstract text; `48` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `480866` bytes, SHA-256 `674e029eb6b4b70bbfd722418a344315a5edfdd6a2cc9930aa1d6039740926d4`) and full registry metadata snapshot (SHA-256 `8dcd783063d25a5cb42b44bd8a8b4c201e663794673a393026bf9591ebe13827`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
