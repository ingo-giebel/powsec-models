---
title: "A Mean-Field Game of Market Entry: Portfolio Liquidation with Trading Constraints"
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
reference_key: "fu-2026-mean-field-game"
---
# A Mean-Field Game of Market Entry: Portfolio Liquidation with Trading Constraints

This record registers and evaluates *A Mean-Field Game of Market Entry: Portfolio Liquidation with Trading Constraints* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fu, G., Hager, P. P., & Horst, U. (2026). *A Mean-Field Game of Market Entry: Portfolio Liquidation with Trading Constraints*. Mathematics of Operations Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/moor.2024.0820).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fu-2026-mean-field-game",
  "type": "article-journal",
  "title": "A Mean-Field Game of Market Entry: Portfolio Liquidation with Trading Constraints",
  "author": [
    {
      "given": "Guanxing",
      "family": "Fu"
    },
    {
      "given": "Paul P.",
      "family": "Hager"
    },
    {
      "given": "Ulrich",
      "family": "Horst"
    }
  ],
  "container-title": "Mathematics of Operations Research",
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
  "URL": "https://doi.org/10.1287/moor.2024.0820",
  "DOI": "10.1287/moor.2024.0820"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/moor.2024.0820`, arXiv `2403.10441`, OpenAlex `W4392933332`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `829022` bytes, SHA-256 `de6b0f3b668d6a31c56a8b7206beef9a3a6c87313f129dbef05fac7623403524`) and full registry metadata snapshot (SHA-256 `6db60899ef23e4819b0ff5adda37cde5e64b2072a8f37f58153403e472b7cd68`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
