---
title: "Market Making with Stochastic Liquidity Demand: Simultaneous Order Arrival and Price Change Forecasts"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "capponi-2021-market-making-stochastic"
---
# Market Making with Stochastic Liquidity Demand: Simultaneous Order Arrival and Price Change Forecasts

This record registers and evaluates *Market Making with Stochastic Liquidity Demand: Simultaneous Order Arrival and Price Change Forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Capponi, A., Figueroa-López, J. E., & Yu, C. (2021). *Market Making with Stochastic Liquidity Demand: Simultaneous Order Arrival and Price Change Forecasts*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2101.03086), DOI [10.48550/arxiv.2101.03086](https://doi.org/10.48550/arxiv.2101.03086).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "capponi-2021-market-making-stochastic",
  "type": "report",
  "title": "Market Making with Stochastic Liquidity Demand: Simultaneous Order Arrival and Price Change Forecasts",
  "author": [
    {
      "given": "Agostino",
      "family": "Capponi"
    },
    {
      "given": "Jos\u00e9 E.",
      "family": "Figueroa-L\u00f3pez"
    },
    {
      "given": "Chuyi",
      "family": "Yu"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2101.03086",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://arxiv.org/abs/2101.03086",
  "DOI": "10.48550/arxiv.2101.03086"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2101.03086`, arXiv `2101.03086`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `7` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `1483851` bytes, SHA-256 `ab0503cf451b0f88c52a9ca206fb1463dfb6299e56c2883a78bdee2487a70bac`) and full registry metadata snapshot (SHA-256 `cbc8844da33beb70bd37afea31469c5d10ca9f45b9170a9241b628bc435b60c6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
