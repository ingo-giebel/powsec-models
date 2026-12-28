---
title: "Optimal incentives in a limit order book: a SPDE control approach"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "baldacci-2021-optimal-incentives-limit"
---
# Optimal incentives in a limit order book: a SPDE control approach

This record registers and evaluates *Optimal incentives in a limit order book: a SPDE control approach* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Baldacci, B., & Bergault, P. (2021). *Optimal incentives in a limit order book: a SPDE control approach*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2112.00375), DOI [10.48550/arxiv.2112.00375](https://doi.org/10.48550/arxiv.2112.00375).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "baldacci-2021-optimal-incentives-limit",
  "type": "report",
  "title": "Optimal incentives in a limit order book: a SPDE control approach",
  "author": [
    {
      "given": "Bastien",
      "family": "Baldacci"
    },
    {
      "given": "Philippe",
      "family": "Bergault"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2112.00375",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://arxiv.org/abs/2112.00375",
  "DOI": "10.48550/arxiv.2112.00375"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2112.00375`, arXiv `2112.00375`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `658024` bytes, SHA-256 `ab62a06f45786a3882dd7deec6b91167ea83fd541ffacd7d708d9354310998dd`) and full registry metadata snapshot (SHA-256 `b8345035477618d0c65688d75d155d3974187b05358d02603e698462bc1bb716`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `63/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
