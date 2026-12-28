---
title: "Modeling approaches for optimal liquidation under a limit-order book structure"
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
reference_key: "blair-2016-modeling-approaches-optimal"
---
# Modeling approaches for optimal liquidation under a limit-order book structure

This record registers and evaluates *Modeling approaches for optimal liquidation under a limit-order book structure* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Blair, J. W. (2016). *Modeling approaches for optimal liquidation under a limit-order book structure* [Doctoral dissertation, University of Manchester]. Retrieved December 7, 2026, from [primary source](https://research.manchester.ac.uk/en/studentTheses/a7c23b2a-e2f8-4b4a-9865-8783d9837198).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "blair-2016-modeling-approaches-optimal",
  "type": "thesis",
  "title": "Modeling approaches for optimal liquidation under a limit-order book structure",
  "author": [
    {
      "given": "James W.",
      "family": "Blair"
    }
  ],
  "publisher": "University of Manchester",
  "genre": "Doctoral dissertation",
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
  "URL": "https://research.manchester.ac.uk/en/studentTheses/a7c23b2a-e2f8-4b4a-9865-8783d9837198"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W2518330031`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4493902` bytes, SHA-256 `cdd7fe2ddeec64964a0c8ce9c0fc9601d0e8b84f800b4eaa46e7073cb4c09775`) and full registry metadata snapshot (SHA-256 `40a11899ea77679000faff73f8441690a5e5cde8d09a808f08f3ad423d31d49e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `63/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
