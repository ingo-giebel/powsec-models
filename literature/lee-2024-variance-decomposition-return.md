---
title: "Variance Decomposition and Cryptocurrency Return Prediction"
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
reference_key: "lee-2024-variance-decomposition-return"
---
# Variance Decomposition and Cryptocurrency Return Prediction

This record registers and evaluates *Variance Decomposition and Cryptocurrency Return Prediction* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lee, S. S., & Wang, M. (2024). *Variance Decomposition and Cryptocurrency Return Prediction*. Journal of Financial and Quantitative Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1017/s002210902400022x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lee-2024-variance-decomposition-return",
  "type": "article-journal",
  "title": "Variance Decomposition and Cryptocurrency Return Prediction",
  "author": [
    {
      "given": "Suzanne S.",
      "family": "Lee"
    },
    {
      "given": "Minho",
      "family": "Wang"
    }
  ],
  "container-title": "Journal of Financial and Quantitative Analysis",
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
  "URL": "https://doi.org/10.1017/s002210902400022x",
  "DOI": "10.1017/s002210902400022x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1017/s002210902400022x`, OpenAlex `W4394819417`). Inspected abstract and bibliographic scope (735 characters of registry abstract text; `18` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `541277` bytes, SHA-256 `fddeb210815bf4c73899858216a43267d03100591bba2d71fbe8788abd1ac3a1`) and full registry metadata snapshot (SHA-256 `f9fba9c03c059698301fa4c96603c817aeb4b00a08cabc396ee068b3fe0fceef`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
