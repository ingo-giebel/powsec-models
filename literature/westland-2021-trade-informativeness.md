---
title: "Trade informativeness and liquidity in Bitcoin markets"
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
reference_key: "westland-2021-trade-informativeness"
---
# Trade informativeness and liquidity in Bitcoin markets

This record registers and evaluates *Trade informativeness and liquidity in Bitcoin markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Westland, J. C. (2021). *Trade informativeness and liquidity in Bitcoin markets*. PLoS ONE. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1371/journal.pone.0255515).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "westland-2021-trade-informativeness",
  "type": "article-journal",
  "title": "Trade informativeness and liquidity in Bitcoin markets",
  "author": [
    {
      "given": "James Christopher",
      "family": "Westland"
    }
  ],
  "container-title": "PLoS ONE",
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
  "URL": "https://doi.org/10.1371/journal.pone.0255515",
  "DOI": "10.1371/journal.pone.0255515"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1371/journal.pone.0255515`, OpenAlex `W3187128132`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `8` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `44d302288c1e7d8d57addb4c24dfefcc6e6818b6cf13ea376175153e12e3b748`) are staged outside version control under gitignored `literature/downloads/metadata/westland-2021-trade-informativeness.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
