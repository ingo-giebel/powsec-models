---
title: "Understanding Cryptocurrencies"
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
reference_key: "h-2020-understanding-cryptocurrencies"
---
# Understanding Cryptocurrencies

This record registers and evaluates *Understanding Cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Härdle, W. K., Harvey, C. R., & Reule, R. C. G. (2020). *Understanding Cryptocurrencies*. Journal of Financial Econometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/jjfinec/nbz033).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "h-2020-understanding-cryptocurrencies",
  "type": "article-journal",
  "title": "Understanding Cryptocurrencies",
  "author": [
    {
      "given": "Wolfgang Karl",
      "family": "H\u00e4rdle"
    },
    {
      "given": "Campbell R.",
      "family": "Harvey"
    },
    {
      "given": "Raphael Constantin Georg",
      "family": "Reule"
    }
  ],
  "container-title": "Journal of Financial Econometrics",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1093/jjfinec/nbz033",
  "DOI": "10.1093/jjfinec/nbz033"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/jjfinec/nbz033`, arXiv `2007.14702`, OpenAlex `W4214762486`). Inspected abstract and bibliographic scope (714 characters of registry abstract text; `299` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `574937` bytes, SHA-256 `ee314438cea5bf1c44d1697dbd5a3656e0dc2cb0f604c9a5f83902f87155594e`) and full registry metadata snapshot (SHA-256 `be3a0e91ece2709e69f0937c2d6462e997fa15707df0719dab5809b791b0529b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
