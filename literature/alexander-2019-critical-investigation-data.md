---
title: "A critical investigation of cryptocurrency data and analysis"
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
reference_key: "alexander-2019-critical-investigation-data"
---
# A critical investigation of cryptocurrency data and analysis

This record registers and evaluates *A critical investigation of cryptocurrency data and analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alexander, C., & Dakos, M. (2019). *A critical investigation of cryptocurrency data and analysis*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697688.2019.1641347).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alexander-2019-critical-investigation-data",
  "type": "article-journal",
  "title": "A critical investigation of cryptocurrency data and analysis",
  "author": [
    {
      "given": "Carol",
      "family": "Alexander"
    },
    {
      "given": "Michael",
      "family": "Dakos"
    }
  ],
  "container-title": "Quantitative Finance",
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
  "URL": "https://doi.org/10.1080/14697688.2019.1641347",
  "DOI": "10.1080/14697688.2019.1641347"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697688.2019.1641347`, OpenAlex `W2945425436`). Inspected abstract and bibliographic scope (88 characters of registry abstract text; `237` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `4dfdaa5311b2275235250cac19d8f187627e6688063687b6e74aa690bfa94530`) are staged outside version control under gitignored `literature/downloads/metadata/alexander-2019-critical-investigation-data.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
