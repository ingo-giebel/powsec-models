---
title: "Centralized exchanges vs. decentralized exchanges in cryptocurrency markets: A systematic literature review"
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
reference_key: "h-2024-centralized-exchanges-decentralized"
---
# Centralized exchanges vs. decentralized exchanges in cryptocurrency markets: A systematic literature review

This record registers and evaluates *Centralized exchanges vs. decentralized exchanges in cryptocurrency markets: A systematic literature review* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hägele, S. (2024). *Centralized exchanges vs. decentralized exchanges in cryptocurrency markets: A systematic literature review*. Electronic Markets. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s12525-024-00714-2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "h-2024-centralized-exchanges-decentralized",
  "type": "article-journal",
  "title": "Centralized exchanges vs. decentralized exchanges in cryptocurrency markets: A systematic literature review",
  "author": [
    {
      "given": "Sascha",
      "family": "H\u00e4gele"
    }
  ],
  "container-title": "Electronic Markets",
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
  "URL": "https://doi.org/10.1007/s12525-024-00714-2",
  "DOI": "10.1007/s12525-024-00714-2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s12525-024-00714-2`, OpenAlex `W4397041888`). Inspected abstract and bibliographic scope (1150 characters of registry abstract text; `79` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1692696` bytes, SHA-256 `daeffe35e88b70c80ce262c30778ffc79ab4f92c425cdad9043f7e3e83148df7`) and full registry metadata snapshot (SHA-256 `8bfe24fb8c812252b51f32fed75d3e3a1d67c5df1759969ddcdccc9fc7c732cb`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
