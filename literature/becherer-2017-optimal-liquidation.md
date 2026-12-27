---
title: "Optimal liquidation under stochastic liquidity"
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
reference_key: "becherer-2017-optimal-liquidation"
---
# Optimal liquidation under stochastic liquidity

This record registers and evaluates *Optimal liquidation under stochastic liquidity* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Becherer, D., Bilarev, T., & Frentrup, P. (2017). *Optimal liquidation under stochastic liquidity*. Finance and Stochastics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s00780-017-0346-2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "becherer-2017-optimal-liquidation",
  "type": "article-journal",
  "title": "Optimal liquidation under stochastic liquidity",
  "author": [
    {
      "given": "Dirk",
      "family": "Becherer"
    },
    {
      "given": "Todor",
      "family": "Bilarev"
    },
    {
      "given": "Peter",
      "family": "Frentrup"
    }
  ],
  "container-title": "Finance and Stochastics",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1007/s00780-017-0346-2",
  "DOI": "10.1007/s00780-017-0346-2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s00780-017-0346-2`, arXiv `1603.06498`, OpenAlex `W2608850366`). Inspected registry bibliographic record, venue classification, and citation metadata (`49` recorded citations at verification). A verified local artifact (`application/pdf`, `554843` bytes, SHA-256 `bd5ddd592c3953f5a68704d4556843bbd0e4eda70ff9b1d47d62eef5d3849594`) and full registry metadata snapshot (SHA-256 `28576ab2e72476e559e418cfbe8c2a56c85754626f1969b6ff814350d210952e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
