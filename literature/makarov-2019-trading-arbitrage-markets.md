---
title: "Trading and arbitrage in cryptocurrency markets"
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
reference_key: "makarov-2019-trading-arbitrage-markets"
---
# Trading and arbitrage in cryptocurrency markets

This record registers and evaluates *Trading and arbitrage in cryptocurrency markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Makarov, I., & Schoar, A. (2019). *Trading and arbitrage in cryptocurrency markets*. Journal of Financial Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jfineco.2019.07.001).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "makarov-2019-trading-arbitrage-markets",
  "type": "article-journal",
  "title": "Trading and arbitrage in cryptocurrency markets",
  "author": [
    {
      "given": "Igor",
      "family": "Makarov"
    },
    {
      "given": "Antoinette",
      "family": "Schoar"
    }
  ],
  "container-title": "Journal of Financial Economics",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1016/j.jfineco.2019.07.001",
  "DOI": "10.1016/j.jfineco.2019.07.001"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jfineco.2019.07.001`, OpenAlex `W2809373714`). Inspected registry bibliographic record, venue classification, and citation metadata (`1176` recorded citations at verification). A verified local artifact (`application/pdf`, `1299766` bytes, SHA-256 `c697e236f50b01724174e6ad2235222f323dbc243302e88a8fac81092a491c8a`) and full registry metadata snapshot (SHA-256 `f8710eddf4d358164202a624b860cba67cec7d062847805715fe3308b8b4f77f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Makarov & Schoar (2020) JFE cross-exchange cryptocurrency arbitrage frictions and segmentation. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
