---
title: "A New Wolf in Town? Pump-and-Dump Manipulation in Cryptocurrency Markets"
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
reference_key: "dhawan-2022-new-wolf-town"
---
# A New Wolf in Town? Pump-and-Dump Manipulation in Cryptocurrency Markets

This record registers and evaluates *A New Wolf in Town? Pump-and-Dump Manipulation in Cryptocurrency Markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dhawan, A., & Putniņš, T. J. (2022). *A New Wolf in Town? Pump-and-Dump Manipulation in Cryptocurrency Markets*. European Finance Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rof/rfac051).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "dhawan-2022-new-wolf-town",
  "type": "article-journal",
  "title": "A New Wolf in Town? Pump-and-Dump Manipulation in Cryptocurrency Markets",
  "author": [
    {
      "given": "Anirudh",
      "family": "Dhawan"
    },
    {
      "given": "T\u0101lis J.",
      "family": "Putni\u0146\u0161"
    }
  ],
  "container-title": "European Finance Review",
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
  "URL": "https://doi.org/10.1093/rof/rfac051",
  "DOI": "10.1093/rof/rfac051"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rof/rfac051`, OpenAlex `W4289835608`). Inspected abstract and bibliographic scope (715 characters of registry abstract text; `155` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `966009` bytes, SHA-256 `748bc81be184ff9493ca4bf747c9b327ff88e7336acd117b7ed36c5a46a38e79`) and full registry metadata snapshot (SHA-256 `3d149da506bf1ecff0ab8361e7e700cc52b06e2ee900c2925b7b9052af40e7d9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
