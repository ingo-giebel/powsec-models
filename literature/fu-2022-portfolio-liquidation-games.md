---
title: "Portfolio liquidation games with self‐exciting order flow"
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
reference_key: "fu-2022-portfolio-liquidation-games"
---
# Portfolio liquidation games with self‐exciting order flow

This record registers and evaluates *Portfolio liquidation games with self‐exciting order flow* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fu, G., Horst, U., & Xia, X. (2022). *Portfolio liquidation games with self‐exciting order flow*. Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/mafi.12359).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fu-2022-portfolio-liquidation-games",
  "type": "article-journal",
  "title": "Portfolio liquidation games with self\u2010exciting order flow",
  "author": [
    {
      "given": "Guanxing",
      "family": "Fu"
    },
    {
      "given": "Ulrich",
      "family": "Horst"
    },
    {
      "given": "Xiaonyu",
      "family": "Xia"
    }
  ],
  "container-title": "Mathematical Finance",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1111/mafi.12359",
  "DOI": "10.1111/mafi.12359"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/mafi.12359`, arXiv `2011.05589`, OpenAlex `W3105685355`). Inspected abstract and bibliographic scope (817 characters of registry abstract text; `31` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `58232afa9dcdddb4e085b6db469e1621d43fa236855656f86057edc1a419cf01`) are staged outside version control under gitignored `literature/downloads/metadata/fu-2022-portfolio-liquidation-games.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
