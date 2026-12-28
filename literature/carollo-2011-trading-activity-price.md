---
title: "Trading activity and price impact in parallel markets: SETS vs. off-book market at the London Stock Exchange"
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
reference_key: "carollo-2011-trading-activity-price"
---
# Trading activity and price impact in parallel markets: SETS vs. off-book market at the London Stock Exchange

This record registers and evaluates *Trading activity and price impact in parallel markets: SETS vs. off-book market at the London Stock Exchange* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Carollo, A., Vaglica, G., Lillo, F., & Mantegna, R. N. (2011). *Trading activity and price impact in parallel markets: SETS vs. off-book market at the London Stock Exchange*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1102.0687), DOI [10.48550/arxiv.1102.0687](https://doi.org/10.48550/arxiv.1102.0687).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "carollo-2011-trading-activity-price",
  "type": "report",
  "title": "Trading activity and price impact in parallel markets: SETS vs. off-book market at the London Stock Exchange",
  "author": [
    {
      "given": "Angelo",
      "family": "Carollo"
    },
    {
      "given": "Gabriella",
      "family": "Vaglica"
    },
    {
      "given": "Fabrizio",
      "family": "Lillo"
    },
    {
      "given": "Rosario N.",
      "family": "Mantegna"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1102.0687",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://arxiv.org/abs/1102.0687",
  "DOI": "10.48550/arxiv.1102.0687"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1102.0687`, arXiv `1102.0687`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `3876747` bytes, SHA-256 `a03dc27b4e70fb050a8c29a80e6439eeb91d13d560200aac1d7517504cb6eea3`) and full registry metadata snapshot (SHA-256 `88f247bcabc6f2d1b1bdb293b2e31ab2cf6f251503c0074f5db808f13e60636f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `61/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
