---
title: "Optimal Investment with Transient Price Impact"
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
reference_key: "bank-2019-optimal-investment-transient"
---
# Optimal Investment with Transient Price Impact

This record registers and evaluates *Optimal Investment with Transient Price Impact* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bank, P., & Voß, M. (2019). *Optimal Investment with Transient Price Impact*. SIAM Journal on Financial Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/18m1182267).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bank-2019-optimal-investment-transient",
  "type": "article-journal",
  "title": "Optimal Investment with Transient Price Impact",
  "author": [
    {
      "given": "Peter",
      "family": "Bank"
    },
    {
      "given": "Moritz",
      "family": "Vo\u00df"
    }
  ],
  "container-title": "SIAM Journal on Financial Mathematics",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1137/18m1182267",
  "DOI": "10.1137/18m1182267"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/18m1182267`, arXiv `1804.07392`, OpenAlex `W2798737647`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `20` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `883300` bytes, SHA-256 `7a7f7163e245de9c60535b11a4a7ca077b69e68d9af6bda77c664a2f63846697`) and full registry metadata snapshot (SHA-256 `214a1881ee1c8a6cb432c574dec2410885e16afce6eb2912cfed87c4d8bc3ed6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
