---
title: "Price Discovery and Efficiency in Uniswap Liquidity Pools"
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
reference_key: "alexander-2025-price-discovery-efficiency"
---
# Price Discovery and Efficiency in Uniswap Liquidity Pools

This record registers and evaluates *Price Discovery and Efficiency in Uniswap Liquidity Pools* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alexander, C., Chen, X., Deng, J., & Fu, Q. (2025). *Price Discovery and Efficiency in Uniswap Liquidity Pools*. Journal of Futures Markets. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/fut.22593).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alexander-2025-price-discovery-efficiency",
  "type": "article-journal",
  "title": "Price Discovery and Efficiency in Uniswap Liquidity Pools",
  "author": [
    {
      "given": "Carol",
      "family": "Alexander"
    },
    {
      "given": "Xi",
      "family": "Chen"
    },
    {
      "given": "Jun",
      "family": "Deng"
    },
    {
      "given": "Qi",
      "family": "Fu"
    }
  ],
  "container-title": "Journal of Futures Markets",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1002/fut.22593",
  "DOI": "10.1002/fut.22593"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/fut.22593`, OpenAlex `W4410756677`). Inspected abstract and bibliographic scope (939 characters of registry abstract text; `10` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f83ba0105f1ffbd7651f900afc59c8b933cb7cb09a8a7f1d2531864afdcfb2d4`) are staged outside version control under gitignored `literature/downloads/metadata/alexander-2025-price-discovery-efficiency.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
