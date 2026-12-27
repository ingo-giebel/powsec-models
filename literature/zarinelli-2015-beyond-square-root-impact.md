---
title: "Beyond the Square Root: Evidence for Logarithmic Dependence of Market Impact on Size and Participation Rate"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "zarinelli-2015-beyond-square-root-impact"
---
# Beyond the Square Root: Evidence for Logarithmic Dependence of Market Impact on Size and Participation Rate

This record registers and evaluates *Beyond the Square Root: Evidence for Logarithmic Dependence of Market Impact on Size and Participation Rate* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zarinelli, E., Treccani, M., Farmer, J. D., & Lillo, F. (2015). *Beyond the Square Root: Evidence for Logarithmic Dependence of Market Impact on Size and Participation Rate*. Market Microstructure and Liquidity. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1142/S2382626615500045).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zarinelli-2015-beyond-square-root-impact",
  "type": "article-journal",
  "title": "Beyond the Square Root: Evidence for Logarithmic Dependence of Market Impact on Size and Participation Rate",
  "author": [
    {
      "given": "Elia",
      "family": "Zarinelli"
    },
    {
      "given": "Michele",
      "family": "Treccani"
    },
    {
      "given": "J. Doyne",
      "family": "Farmer"
    },
    {
      "given": "Fabrizio",
      "family": "Lillo"
    }
  ],
  "container-title": "Market Microstructure and Liquidity",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.1142/S2382626615500045",
  "DOI": "10.1142/s2382626615500045"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1142/s2382626615500045`, arXiv `1412.2152`, OpenAlex `W1827313970`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by OpenAlex; `126` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `4723364` bytes, SHA-256 `b3b140e726298ae693e286bb4e08364298cf3a9c3f99dc1fd636d25ee7a740d1`) and full registry metadata snapshot (SHA-256 `a89047dd245afcb9262cb6de23d91e7181fc787db8788dc529ec41f0a6a4464f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Empirical challenge to strict square-root metaorder impact laws, documenting logarithmic dependence on size and participation rate across extreme tail order sizes. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
