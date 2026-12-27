---
title: "Speculation and lottery-like demand in cryptocurrency markets"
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
reference_key: "grobys-2021-speculation-lottery-like"
---
# Speculation and lottery-like demand in cryptocurrency markets

This record registers and evaluates *Speculation and lottery-like demand in cryptocurrency markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Grobys, K., & Junttila, J. (2021). *Speculation and lottery-like demand in cryptocurrency markets*. Journal of International Financial Markets Institutions and Money. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.intfin.2021.101289).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "grobys-2021-speculation-lottery-like",
  "type": "article-journal",
  "title": "Speculation and lottery-like demand in cryptocurrency markets",
  "author": [
    {
      "given": "Klaus",
      "family": "Grobys"
    },
    {
      "given": "Juha-Pekka",
      "family": "Junttila"
    }
  ],
  "container-title": "Journal of International Financial Markets Institutions and Money",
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
  "URL": "https://doi.org/10.1016/j.intfin.2021.101289",
  "DOI": "10.1016/j.intfin.2021.101289"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.intfin.2021.101289`, OpenAlex `W3121081402`). Inspected abstract and bibliographic scope (1064 characters of registry abstract text; `116` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `6da66b43745cf691c346163e575fe1ff6e1d707250834e261fe4552214e3d446`) are staged outside version control under gitignored `literature/downloads/metadata/grobys-2021-speculation-lottery-like.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
