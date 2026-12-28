---
title: "Option Market Making with Hedging-Induced Market Impact"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "aubert-2026-option-market-making"
---
# Option Market Making with Hedging-Induced Market Impact

This record registers and evaluates *Option Market Making with Hedging-Induced Market Impact* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Aubert, P., Chevalier, E., & Ly Vath, V. (2026). *Option Market Making with Hedging-Induced Market Impact*. Applied Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/1350486x.2026.2671725).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "aubert-2026-option-market-making",
  "type": "article-journal",
  "title": "Option Market Making with Hedging-Induced Market Impact",
  "author": [
    {
      "given": "Paulin",
      "family": "Aubert"
    },
    {
      "given": "Etienne",
      "family": "Chevalier"
    },
    {
      "given": "Vathana",
      "family": "Ly Vath"
    }
  ],
  "container-title": "Applied Mathematical Finance",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1080/1350486x.2026.2671725",
  "DOI": "10.1080/1350486x.2026.2671725"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/1350486x.2026.2671725`, arXiv `2511.02518`, OpenAlex `W4416008773`). Inspected abstract and bibliographic scope (956 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3428989` bytes, SHA-256 `d32139e7d78fce704e0865e4863a8afff80054833dc9d094f8288c1835b6945a`) and full registry metadata snapshot (SHA-256 `154f29a0f5c970a6387931c5a22fba6f250c5da0ebfebb434ac304c6b3bac0bc`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
