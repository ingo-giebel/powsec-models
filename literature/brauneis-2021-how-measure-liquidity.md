---
title: "How to measure the liquidity of cryptocurrency markets?"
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
reference_key: "brauneis-2021-how-measure-liquidity"
---
# How to measure the liquidity of cryptocurrency markets?

This record registers and evaluates *How to measure the liquidity of cryptocurrency markets?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brauneis, A., Mestel, R., Riordan, R., & Theissen, E. (2021). *How to measure the liquidity of cryptocurrency markets?*. Journal of Banking & Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jbankfin.2020.106041).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brauneis-2021-how-measure-liquidity",
  "type": "article-journal",
  "title": "How to measure the liquidity of cryptocurrency markets?",
  "author": [
    {
      "given": "Alexander",
      "family": "Brauneis"
    },
    {
      "given": "Roland",
      "family": "Mestel"
    },
    {
      "given": "Ryan",
      "family": "Riordan"
    },
    {
      "given": "Erik",
      "family": "Theissen"
    }
  ],
  "container-title": "Journal of Banking & Finance",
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
  "URL": "https://doi.org/10.1016/j.jbankfin.2020.106041",
  "DOI": "10.1016/j.jbankfin.2020.106041"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jbankfin.2020.106041`, OpenAlex `W3118426285`). Inspected abstract and bibliographic scope (830 characters of registry abstract text; `176` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `455415e908b2073f019eb2312a0dff7a1a27d51d2caab2b766f160c7568adc6c`) are staged outside version control under gitignored `literature/downloads/metadata/brauneis-2021-how-measure-liquidity.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
