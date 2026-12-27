---
title: "Drift dependence of optimal trade execution strategies under transient price impact"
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
reference_key: "lorenz-2013-drift-dependence-optimal"
---
# Drift dependence of optimal trade execution strategies under transient price impact

This record registers and evaluates *Drift dependence of optimal trade execution strategies under transient price impact* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lorenz, C., & Schied, A. (2013). *Drift dependence of optimal trade execution strategies under transient price impact*. Finance and Stochastics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s00780-013-0211-x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lorenz-2013-drift-dependence-optimal",
  "type": "article-journal",
  "title": "Drift dependence of optimal trade execution strategies under transient price impact",
  "author": [
    {
      "given": "Christopher",
      "family": "Lorenz"
    },
    {
      "given": "Alexander",
      "family": "Schied"
    }
  ],
  "container-title": "Finance and Stochastics",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1007/s00780-013-0211-x",
  "DOI": "10.1007/s00780-013-0211-x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s00780-013-0211-x`, arXiv `1204.2716`, OpenAlex `W2950442689`). Inspected registry bibliographic record, venue classification, and citation metadata (`51` recorded citations at verification). A verified local artifact (`application/pdf`, `486885` bytes, SHA-256 `2aa2e513d4fc80c5631c1f3ff717569c8d6234550a8ec5268addd86f6f76f7a6`) and full registry metadata snapshot (SHA-256 `4538c94d536350cb3b0698b1f01cb462a68162a547e5a0b50c4cfb19f85ee8bf`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
