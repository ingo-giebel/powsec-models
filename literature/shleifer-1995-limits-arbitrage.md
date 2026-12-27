---
title: "The Limits of Arbitrage"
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
reference_key: "shleifer-1995-limits-arbitrage"
---
# The Limits of Arbitrage

This record registers and evaluates *The Limits of Arbitrage* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Shleifer, A., & Vishny, R. W. (1997). *The Limits of Arbitrage*. The Journal of Finance, *52*(1), 35-55. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1540-6261.1997.tb03807.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "shleifer-1995-limits-arbitrage",
  "type": "article-journal",
  "title": "The Limits of Arbitrage",
  "author": [
    {
      "given": "Andrei",
      "family": "Shleifer"
    },
    {
      "given": "Robert W.",
      "family": "Vishny"
    }
  ],
  "container-title": "The Journal of Finance",
  "issued": {
    "date-parts": [
      [
        1997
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
  "URL": "https://doi.org/10.1111/j.1540-6261.1997.tb03807.x",
  "DOI": "10.1111/j.1540-6261.1997.tb03807.x",
  "volume": "52",
  "issue": "1",
  "page": "35-55"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1540-6261.1997.tb03807.x`, OpenAlex `W2103679355`). Inspected abstract and bibliographic scope (645 characters of registry abstract text; `6163` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e9e487abd892ac64ed3c54490b112b6d46a2aa93d13fe46079c18cc94cc9c57f`) are staged outside version control under gitignored `literature/downloads/metadata/shleifer-1995-limits-arbitrage.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Shleifer & Vishny (1997) JF limits of arbitrage under capital redemptions during extreme dislocations. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
