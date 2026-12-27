---
title: "Bitcoin unchained: Determinants of cryptocurrency exchange liquidity"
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
reference_key: "brauneis-2022-bitcoin-unchained-exchange"
---
# Bitcoin unchained: Determinants of cryptocurrency exchange liquidity

This record registers and evaluates *Bitcoin unchained: Determinants of cryptocurrency exchange liquidity* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brauneis, A., Mestel, R., Riordan, R., & Theissen, E. (2022). *Bitcoin unchained: Determinants of cryptocurrency exchange liquidity*. Journal of Empirical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jempfin.2022.08.004).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brauneis-2022-bitcoin-unchained-exchange",
  "type": "article-journal",
  "title": "Bitcoin unchained: Determinants of cryptocurrency exchange liquidity",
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
  "container-title": "Journal of Empirical Finance",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1016/j.jempfin.2022.08.004",
  "DOI": "10.1016/j.jempfin.2022.08.004"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jempfin.2022.08.004`, OpenAlex `W4294862448`). Inspected abstract and bibliographic scope (562 characters of registry abstract text; `64` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0c330ee616d619ce0a7028a2aa52a599d89980f1fb0babc65b4c9127d8557aa7`) are staged outside version control under gitignored `literature/downloads/metadata/brauneis-2022-bitcoin-unchained-exchange.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
