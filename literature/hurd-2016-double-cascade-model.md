---
title: "DOUBLE CASCADE MODEL OF FINANCIAL CRISES"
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
reference_key: "hurd-2016-double-cascade-model"
---
# DOUBLE CASCADE MODEL OF FINANCIAL CRISES

This record registers and evaluates *DOUBLE CASCADE MODEL OF FINANCIAL CRISES* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hurd, T. R., Cellai, D., Melnik, S., & Shao, Q. (2016). *DOUBLE CASCADE MODEL OF FINANCIAL CRISES*. International Journal of Theoretical and Applied Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1142/s0219024916500412).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hurd-2016-double-cascade-model",
  "type": "article-journal",
  "title": "DOUBLE CASCADE MODEL OF FINANCIAL CRISES",
  "author": [
    {
      "given": "T. R.",
      "family": "Hurd"
    },
    {
      "given": "Davide",
      "family": "Cellai"
    },
    {
      "given": "Sergey",
      "family": "Melnik"
    },
    {
      "given": "Quentin",
      "family": "Shao"
    }
  ],
  "container-title": "International Journal of Theoretical and Applied Finance",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1142/s0219024916500412",
  "DOI": "10.1142/s0219024916500412"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1142/s0219024916500412`, arXiv `1310.6873`, OpenAlex `W2528420755`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `30` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `738116` bytes, SHA-256 `b4853645e8f6ac4979fd8e91e0aec3a1bb7a7377dba1fb840d04fb90fba6460f`) and full registry metadata snapshot (SHA-256 `8a185bb839f06d5fc2ab7389ec00cca61050220573cb53af6be1b3f36cc45410`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
