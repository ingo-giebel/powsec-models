---
title: "Exchange market share, market makers, and murky behavior: The impact of no-fee trading on cryptocurrency market quality"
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
reference_key: "galati-2024-exchange-market-share"
---
# Exchange market share, market makers, and murky behavior: The impact of no-fee trading on cryptocurrency market quality

This record registers and evaluates *Exchange market share, market makers, and murky behavior: The impact of no-fee trading on cryptocurrency market quality* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Galati, L. (2024). *Exchange market share, market makers, and murky behavior: The impact of no-fee trading on cryptocurrency market quality*. Journal of Banking & Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jbankfin.2024.107222).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "galati-2024-exchange-market-share",
  "type": "article-journal",
  "title": "Exchange market share, market makers, and murky behavior: The impact of no-fee trading on cryptocurrency market quality",
  "author": [
    {
      "given": "Luca",
      "family": "Galati"
    }
  ],
  "container-title": "Journal of Banking & Finance",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1016/j.jbankfin.2024.107222",
  "DOI": "10.1016/j.jbankfin.2024.107222"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jbankfin.2024.107222`, OpenAlex `W4398775869`). Inspected abstract and bibliographic scope (1004 characters of registry abstract text; `29` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `43057dae65f429a6b6fa1abf408613bec48e648f1f66c0d85db493af2aa8f7f8`) are staged outside version control under gitignored `literature/downloads/metadata/galati-2024-exchange-market-share.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
