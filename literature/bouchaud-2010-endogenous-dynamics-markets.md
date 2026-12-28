---
title: "The endogenous dynamics of markets: price impact and feedback loops"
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
reference_key: "bouchaud-2010-endogenous-dynamics-markets"
---
# The endogenous dynamics of markets: price impact and feedback loops

This record registers and evaluates *The endogenous dynamics of markets: price impact and feedback loops* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bouchaud, J. (2010). *The endogenous dynamics of markets: price impact and feedback loops*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1009.2928).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bouchaud-2010-endogenous-dynamics-markets",
  "type": "report",
  "title": "The endogenous dynamics of markets: price impact and feedback loops",
  "author": [
    {
      "given": "Jean\u2010Philippe",
      "family": "Bouchaud"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.48550/arxiv.1009.2928",
  "DOI": "10.48550/arxiv.1009.2928"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1009.2928`, arXiv `1009.2928`, OpenAlex `W1549304019`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `37` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `406255` bytes, SHA-256 `5a1ea3d75421b33da921197b86c046c678fc38e27d0ae5eb99676f88994c81bf`) and full registry metadata snapshot (SHA-256 `543b90ca0088bc9eeea337962ea6ff8a83a16d03ca937cd08d573fee79ccade9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
