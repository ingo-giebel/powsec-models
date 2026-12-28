---
title: "Explainable Patterns in Cryptocurrency Microstructure"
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
reference_key: "bieganowski-2026-explainable-patterns"
---
# Explainable Patterns in Cryptocurrency Microstructure

This record registers and evaluates *Explainable Patterns in Cryptocurrency Microstructure* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bieganowski, B., & Ślepaczuk, R. (2026). *Explainable Patterns in Cryptocurrency Microstructure*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2602.00776).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bieganowski-2026-explainable-patterns",
  "type": "report",
  "title": "Explainable Patterns in Cryptocurrency Microstructure",
  "author": [
    {
      "given": "Bartosz",
      "family": "Bieganowski"
    },
    {
      "given": "Robert",
      "family": "\u015alepaczuk"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2602.00776",
  "DOI": "10.48550/arxiv.2602.00776"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2602.00776`, arXiv `2602.00776`, OpenAlex `W7127360201`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4749569` bytes, SHA-256 `056b2cf07c61c0dd5a7ba041def498a3d971c07a0796bc87361942702aa541fd`) and full registry metadata snapshot (SHA-256 `871331b23e2bde00f73f04467b655544c0b19fbaa654eb64aad6ceea62ffa475`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
