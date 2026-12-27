---
title: "OPTIMAL CONSUMPTION AND INVESTMENT FOR A LARGE INVESTOR: AN INTENSITY‐BASED CONTROL FRAMEWORK"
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
reference_key: "busch-2012-optimal-consumption-investment"
---
# OPTIMAL CONSUMPTION AND INVESTMENT FOR A LARGE INVESTOR: AN INTENSITY‐BASED CONTROL FRAMEWORK

This record registers and evaluates *OPTIMAL CONSUMPTION AND INVESTMENT FOR A LARGE INVESTOR: AN INTENSITY‐BASED CONTROL FRAMEWORK* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Busch, M., Korn, R., & Seifried, F. T. (2012). *OPTIMAL CONSUMPTION AND INVESTMENT FOR A LARGE INVESTOR: AN INTENSITY‐BASED CONTROL FRAMEWORK*. Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1467-9965.2012.00528.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "busch-2012-optimal-consumption-investment",
  "type": "article-journal",
  "title": "OPTIMAL CONSUMPTION AND INVESTMENT FOR A LARGE INVESTOR: AN INTENSITY\u2010BASED CONTROL FRAMEWORK",
  "author": [
    {
      "given": "Michael",
      "family": "Busch"
    },
    {
      "given": "Ralf",
      "family": "Korn"
    },
    {
      "given": "Frank Thomas",
      "family": "Seifried"
    }
  ],
  "container-title": "Mathematical Finance",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://doi.org/10.1111/j.1467-9965.2012.00528.x",
  "DOI": "10.1111/j.1467-9965.2012.00528.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1467-9965.2012.00528.x`, OpenAlex `W1575744783`). Inspected abstract and bibliographic scope (419 characters of registry abstract text; `18` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `99edc060fe0778077edaa4b3661aed750c23443b4f7f2b9b364ada77132c2bd7`) are staged outside version control under gitignored `literature/downloads/metadata/busch-2012-optimal-consumption-investment.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Cont & Wagalath (2013) distressed fire-sale liquidation and endogenous tail correlation. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
