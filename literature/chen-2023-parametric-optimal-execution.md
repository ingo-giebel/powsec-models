---
title: "On parametric optimal execution and machine learning surrogates"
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
reference_key: "chen-2023-parametric-optimal-execution"
---
# On parametric optimal execution and machine learning surrogates

This record registers and evaluates *On parametric optimal execution and machine learning surrogates* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, T., Ludkovski, M., & Voß, M. (2023). *On parametric optimal execution and machine learning surrogates*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697688.2023.2282657).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2023-parametric-optimal-execution",
  "type": "article-journal",
  "title": "On parametric optimal execution and machine learning surrogates",
  "author": [
    {
      "given": "Tao",
      "family": "Chen"
    },
    {
      "given": "Michael",
      "family": "Ludkovski"
    },
    {
      "given": "Moritz",
      "family": "Vo\u00df"
    }
  ],
  "container-title": "Quantitative Finance",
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
  "URL": "https://doi.org/10.1080/14697688.2023.2282657",
  "DOI": "10.1080/14697688.2023.2282657"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697688.2023.2282657`, arXiv `2204.08581`, OpenAlex `W4389952130`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `883606` bytes, SHA-256 `95e51885362a758de5afb5e3743025e206ff1084786fffbc711e42f96f306822`) and full registry metadata snapshot (SHA-256 `8c1280c9cd1c35633c7203a921fea9681b115da3dd27b152dd9a6e6c9e0791e3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
