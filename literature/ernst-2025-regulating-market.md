---
title: "Regulating Market Microstructure"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "ernst-2025-regulating-market"
---
# Regulating Market Microstructure

This record registers and evaluates *Regulating Market Microstructure* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ernst, T. H., & Spatt, C. S. (2025). *Regulating Market Microstructure*. Annual Review of Financial Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1146/annurev-financial-112923-112656).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ernst-2025-regulating-market",
  "type": "article-journal",
  "title": "Regulating Market Microstructure",
  "author": [
    {
      "given": "Thomas H.",
      "family": "Ernst"
    },
    {
      "given": "Chester S.",
      "family": "Spatt"
    }
  ],
  "container-title": "Annual Review of Financial Economics",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1146/annurev-financial-112923-112656",
  "DOI": "10.1146/annurev-financial-112923-112656"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1146/annurev-financial-112923-112656`, OpenAlex `W4412106532`). Inspected abstract and bibliographic scope (849 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `cd6c7d8898103d5df43bd5ff96d15e46bc65c8234d8197f05df42282009c4657`) are staged outside version control under gitignored `literature/downloads/metadata/ernst-2025-regulating-market.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
