---
title: "Non-average price impact in order-driven markets"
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
reference_key: "bellani-2021-non-average-price"
---
# Non-average price impact in order-driven markets

This record registers and evaluates *Non-average price impact in order-driven markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bellani, C., Brigo, D., Pakkanen, M., & Sanchez-Betancourt, L. (2021). *Non-average price impact in order-driven markets*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2110.00771), DOI [10.48550/arxiv.2110.00771](https://doi.org/10.48550/arxiv.2110.00771).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bellani-2021-non-average-price",
  "type": "report",
  "title": "Non-average price impact in order-driven markets",
  "author": [
    {
      "given": "Claudio",
      "family": "Bellani"
    },
    {
      "given": "Damiano",
      "family": "Brigo"
    },
    {
      "given": "Mikko",
      "family": "Pakkanen"
    },
    {
      "given": "Leandro",
      "family": "Sanchez-Betancourt"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2110.00771",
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
  "URL": "https://arxiv.org/abs/2110.00771",
  "DOI": "10.48550/arxiv.2110.00771"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2110.00771`, arXiv `2110.00771`). Inspected abstract and bibliographic scope (642 characters of registry abstract text; `5` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `1293459` bytes, SHA-256 `ccd65807e1f08a55f395408b64da1eda54ca8fcbb4f7b5072bba041242a2549e`) and full registry metadata snapshot (SHA-256 `ed61948a33734b1a4efab55f151ae0b5d15e956f27f8b24acd4a6c5f87f28296`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `63/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
