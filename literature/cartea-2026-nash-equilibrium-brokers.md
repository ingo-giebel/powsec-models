---
title: "Nash equilibrium between brokers and traders"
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
reference_key: "cartea-2026-nash-equilibrium-brokers"
---
# Nash equilibrium between brokers and traders

This record registers and evaluates *Nash equilibrium between brokers and traders* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Cartea, Á., Jaimungal, S., & Sánchez-Betancourt, L. (2026). *Nash equilibrium between brokers and traders*. Finance and Stochastics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s00780-026-00595-7).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "cartea-2026-nash-equilibrium-brokers",
  "type": "article-journal",
  "title": "Nash equilibrium between brokers and traders",
  "author": [
    {
      "given": "\u00c1lvaro",
      "family": "Cartea"
    },
    {
      "given": "Sebastian",
      "family": "Jaimungal"
    },
    {
      "given": "Leandro",
      "family": "S\u00e1nchez-Betancourt"
    }
  ],
  "container-title": "Finance and Stochastics",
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
  "URL": "https://doi.org/10.1007/s00780-026-00595-7",
  "DOI": "10.1007/s00780-026-00595-7"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s00780-026-00595-7`, arXiv `2407.10561`, OpenAlex `W4400715441`). Inspected abstract and bibliographic scope (832 characters of registry abstract text; `13` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2138724` bytes, SHA-256 `646e6820708769334687dd4b16aa8a24f854fb27e6d8cbd4635a73835d7158cd`) and full registry metadata snapshot (SHA-256 `7ccf7407757aba42f84003516b0b7ec07ab154815ec260473dc7e200e444a7ed`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
