---
title: "The dynamics of the aggressive order during a crisis"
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
reference_key: "lee-2020-dynamics-aggressive-order"
---
# The dynamics of the aggressive order during a crisis

This record registers and evaluates *The dynamics of the aggressive order during a crisis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lee, M., Jung, W., & Oh, G. (2020). *The dynamics of the aggressive order during a crisis*. PLoS ONE. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1371/journal.pone.0232820).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lee-2020-dynamics-aggressive-order",
  "type": "article-journal",
  "title": "The dynamics of the aggressive order during a crisis",
  "author": [
    {
      "given": "Min-Young",
      "family": "Lee"
    },
    {
      "given": "Woo\u2010Sung",
      "family": "Jung"
    },
    {
      "given": "Gabjin",
      "family": "Oh"
    }
  ],
  "container-title": "PLoS ONE",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1371/journal.pone.0232820",
  "DOI": "10.1371/journal.pone.0232820"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1371/journal.pone.0232820`, OpenAlex `W3027113446`). Inspected abstract and bibliographic scope (1101 characters of registry abstract text; `4` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d28ff132ea3ecbdbd2080735b527148c4e834094bedb381705cb81441214a332`) are staged outside version control under gitignored `literature/downloads/metadata/lee-2020-dynamics-aggressive-order.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
