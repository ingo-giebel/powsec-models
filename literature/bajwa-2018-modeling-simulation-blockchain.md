---
title: "Modeling and Simulation of Blockchain based Education system"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bajwa-2018-modeling-simulation-blockchain"
---
# Modeling and Simulation of Blockchain based Education system

This record registers and evaluates *Modeling and Simulation of Blockchain based Education system* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bajwa, N. K. (2018). *Modeling and Simulation of Blockchain based Education system*. Spectrum Research Repository (Concordia University). Retrieved December 7, 2026, from [primary source](https://spectrum.library.concordia.ca/984170/1/Bajwa_MASc_S2018.pdf).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bajwa-2018-modeling-simulation-blockchain",
  "type": "article-journal",
  "title": "Modeling and Simulation of Blockchain based Education system",
  "author": [
    {
      "given": "Navneet Kaur",
      "family": "Bajwa"
    }
  ],
  "container-title": "Spectrum Research Repository (Concordia University)",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://spectrum.library.concordia.ca/984170/1/Bajwa_MASc_S2018.pdf"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W2920424321`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `11` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1826006` bytes, SHA-256 `c0c52ae291d5622f319831aa7aa11a7a7e1c52a757e8e99ddf0ee12ac3e78451`) and full registry metadata snapshot (SHA-256 `5c9c4b9e570c430ff42e3ad77f5d951f4391b9659a051857a1b30e616e96c728`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `11/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
