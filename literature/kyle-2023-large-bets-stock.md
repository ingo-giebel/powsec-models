---
title: "Large Bets and Stock Market Crashes"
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
reference_key: "kyle-2023-large-bets-stock"
---
# Large Bets and Stock Market Crashes

This record registers and evaluates *Large Bets and Stock Market Crashes* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kyle, A. S., & Obizhaeva, A. A. (2023). *Large Bets and Stock Market Crashes*. European Finance Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rof/rfad008).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kyle-2023-large-bets-stock",
  "type": "article-journal",
  "title": "Large Bets and Stock Market Crashes",
  "author": [
    {
      "given": "Albert S.",
      "family": "Kyle"
    },
    {
      "given": "Anna A.",
      "family": "Obizhaeva"
    }
  ],
  "container-title": "European Finance Review",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1093/rof/rfad008",
  "DOI": "10.1093/rof/rfad008"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rof/rfad008`, OpenAlex `W3125366647`). Inspected abstract and bibliographic scope (809 characters of registry abstract text; `44` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `dd227e9b0d7d222834bc22ce5c90b613dfb639e94ea64c833bc59a38d0cb86b2`) are staged outside version control under gitignored `literature/downloads/metadata/kyle-2023-large-bets-stock.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
