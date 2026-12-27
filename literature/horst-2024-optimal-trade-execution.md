---
title: "Optimal trade execution under small market impact and portfolio liquidation with semimartingale strategies"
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
reference_key: "horst-2024-optimal-trade-execution"
---
# Optimal trade execution under small market impact and portfolio liquidation with semimartingale strategies

This record registers and evaluates *Optimal trade execution under small market impact and portfolio liquidation with semimartingale strategies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Horst, U., & Kivman, E. (2024). *Optimal trade execution under small market impact and portfolio liquidation with semimartingale strategies*. Finance and Stochastics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s00780-024-00536-2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "horst-2024-optimal-trade-execution",
  "type": "article-journal",
  "title": "Optimal trade execution under small market impact and portfolio liquidation with semimartingale strategies",
  "author": [
    {
      "given": "Ulrich",
      "family": "Horst"
    },
    {
      "given": "Evgueni",
      "family": "Kivman"
    }
  ],
  "container-title": "Finance and Stochastics",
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
  "URL": "https://doi.org/10.1007/s00780-024-00536-2",
  "DOI": "10.1007/s00780-024-00536-2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s00780-024-00536-2`, arXiv `2103.05957`, OpenAlex `W4399671435`). Inspected abstract and bibliographic scope (844 characters of registry abstract text; `13` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1533914` bytes, SHA-256 `382e35e0ddb4dfd3fa6c318cf83c4045c090930e762805785139e5f579f01d6d`) and full registry metadata snapshot (SHA-256 `8a5e55ebfbdd87148e28abcc2592f0c1d58d48257e440b4e0b40d0c022737aec`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
