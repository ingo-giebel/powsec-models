---
title: "Optimal trade execution in cryptocurrency markets"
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
reference_key: "bundi-2024-optimal-trade-execution"
---
# Optimal trade execution in cryptocurrency markets

This record registers and evaluates *Optimal trade execution in cryptocurrency markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bundi, N., Wei, C., & Khashanah, K. (2024). *Optimal trade execution in cryptocurrency markets*. Digital Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s42521-023-00103-y).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bundi-2024-optimal-trade-execution",
  "type": "article-journal",
  "title": "Optimal trade execution in cryptocurrency markets",
  "author": [
    {
      "given": "Nils",
      "family": "Bundi"
    },
    {
      "given": "Ching-Lin",
      "family": "Wei"
    },
    {
      "given": "Khaldoun",
      "family": "Khashanah"
    }
  ],
  "container-title": "Digital Finance",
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
  "URL": "https://doi.org/10.1007/s42521-023-00103-y",
  "DOI": "10.1007/s42521-023-00103-y"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s42521-023-00103-y`, OpenAlex `W4391211193`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4487517` bytes, SHA-256 `b204ed79b2a118f2ff08c602a469d2620d3bb648e373e23a9db0d3c5e70cc603`) and full registry metadata snapshot (SHA-256 `c938c7dedc508f9c5f665f7d07309dd17e74ada44a29e2914fdf5d68d7617a65`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
