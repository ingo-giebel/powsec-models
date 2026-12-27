---
title: "On Regularized Optimal Execution Problems and Their Singular Limits"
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
reference_key: "souza-2022-regularized-optimal-execution"
---
# On Regularized Optimal Execution Problems and Their Singular Limits

This record registers and evaluates *On Regularized Optimal Execution Problems and Their Singular Limits* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Souza, M. O., & Thamsten, Y. (2022). *On Regularized Optimal Execution Problems and Their Singular Limits*. Applied Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/1350486x.2022.2148115).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "souza-2022-regularized-optimal-execution",
  "type": "article-journal",
  "title": "On Regularized Optimal Execution Problems and Their Singular Limits",
  "author": [
    {
      "given": "Max O.",
      "family": "Souza"
    },
    {
      "given": "Yuri",
      "family": "Thamsten"
    }
  ],
  "container-title": "Applied Mathematical Finance",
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
  "URL": "https://doi.org/10.1080/1350486x.2022.2148115",
  "DOI": "10.1080/1350486x.2022.2148115"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/1350486x.2022.2148115`, arXiv `2101.02731`, OpenAlex `W3119655480`). Inspected abstract and bibliographic scope (993 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `836874` bytes, SHA-256 `06d29afce897753844beab188b227a92ee0924edde4c93d294d5d5a00df0918e`) and full registry metadata snapshot (SHA-256 `de58346d2ae321bec9b3a042f98baad61fea96421ce9278c2437606cb83f3cf9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
