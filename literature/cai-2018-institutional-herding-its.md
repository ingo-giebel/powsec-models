---
title: "Institutional herding and its price impact: Evidence from the corporate bond market"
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
reference_key: "cai-2018-institutional-herding-its"
---
# Institutional herding and its price impact: Evidence from the corporate bond market

This record registers and evaluates *Institutional herding and its price impact: Evidence from the corporate bond market* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Cai, F., Han, S., Li, D., & Li, Y. (2018). *Institutional herding and its price impact: Evidence from the corporate bond market*. Journal of Financial Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jfineco.2018.07.012).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "cai-2018-institutional-herding-its",
  "type": "article-journal",
  "title": "Institutional herding and its price impact: Evidence from the corporate bond market",
  "author": [
    {
      "given": "Fang",
      "family": "Cai"
    },
    {
      "given": "Song",
      "family": "Han"
    },
    {
      "given": "Dan",
      "family": "Li"
    },
    {
      "given": "Yi",
      "family": "Li"
    }
  ],
  "container-title": "Journal of Financial Economics",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1016/j.jfineco.2018.07.012",
  "DOI": "10.1016/j.jfineco.2018.07.012"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jfineco.2018.07.012`, OpenAlex `W2339258799`). Inspected registry bibliographic record, venue classification, and citation metadata (`265` recorded citations at verification). A verified local artifact (`application/pdf`, `783687` bytes, SHA-256 `7fe24966058ee5348e05fa1cc41fa5a8a7e663264fc48c8d218666a6a307f18c`) and full registry metadata snapshot (SHA-256 `6bc13028a7d78f9a9cf17755b45f12586ee7f337fb207e96e1adadf1099a483e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `21/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
