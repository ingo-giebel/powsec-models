---
title: "On the Quality of Cryptocurrency Markets: Centralized vs. Decentralized Exchanges"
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
reference_key: "barbon-2026-quality-cryptocurrency-markets"
---
# On the Quality of Cryptocurrency Markets: Centralized vs. Decentralized Exchanges

This record registers and evaluates *On the Quality of Cryptocurrency Markets: Centralized vs. Decentralized Exchanges* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Barbon, A., & Ranaldo, A. (2026). *On the Quality of Cryptocurrency Markets: Centralized vs. Decentralized Exchanges*. Management Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/mnsc.2024.07703).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "barbon-2026-quality-cryptocurrency-markets",
  "type": "article-journal",
  "title": "On the Quality of Cryptocurrency Markets: Centralized vs. Decentralized Exchanges",
  "author": [
    {
      "given": "Andrea",
      "family": "Barbon"
    },
    {
      "given": "Angelo",
      "family": "Ranaldo"
    }
  ],
  "container-title": "Management Science",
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
  "URL": "https://doi.org/10.1287/mnsc.2024.07703",
  "DOI": "10.1287/mnsc.2024.07703"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/mnsc.2024.07703`, arXiv `2112.07386`, OpenAlex `W7140109141`). Inspected abstract and bibliographic scope (1071 characters of registry abstract text; `98` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1564604` bytes, SHA-256 `ebf1a2920b86ec2796ddc6ecb352ddfac21cbdb3c21d8561a314a160335b62b0`) and full registry metadata snapshot (SHA-256 `5becfbb3eab175c13a6efc46bff77325cfad61df9cc9888adf6b64360b98da16`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `87/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
