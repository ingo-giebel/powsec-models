---
title: "A Functional Limit Theorem for Limit Order Books with State Dependent Price Dynamics"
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
reference_key: "bayer-2014-functional-limit-theorem"
---
# A Functional Limit Theorem for Limit Order Books with State Dependent Price Dynamics

This record registers and evaluates *A Functional Limit Theorem for Limit Order Books with State Dependent Price Dynamics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bayer, C., Horst, U., & Qiu, J. (2014). *A Functional Limit Theorem for Limit Order Books with State Dependent Price Dynamics*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1405.5230), DOI [10.48550/arxiv.1405.5230](https://doi.org/10.48550/arxiv.1405.5230).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bayer-2014-functional-limit-theorem",
  "type": "report",
  "title": "A Functional Limit Theorem for Limit Order Books with State Dependent Price Dynamics",
  "author": [
    {
      "given": "Christian",
      "family": "Bayer"
    },
    {
      "given": "Ulrich",
      "family": "Horst"
    },
    {
      "given": "Jinniao",
      "family": "Qiu"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1405.5230",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://arxiv.org/abs/1405.5230",
  "DOI": "10.48550/arxiv.1405.5230"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1405.5230`, arXiv `1405.5230`). Inspected abstract and bibliographic scope (641 characters of registry abstract text; `32` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `502342` bytes, SHA-256 `ddd42e0264f1b88ad0a22d9230ced36074b82807e46956fa33b39c52a8369b8f`) and full registry metadata snapshot (SHA-256 `368a34e41507ed8b133ec39d061200e916d462c74cdefdf36c4f8ddc1e62e1a2`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `61/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
