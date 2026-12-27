---
title: "Price discovery in Bitcoin: The impact of unregulated markets"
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
reference_key: "alexander-2020-price-discovery-bitcoin"
---
# Price discovery in Bitcoin: The impact of unregulated markets

This record registers and evaluates *Price discovery in Bitcoin: The impact of unregulated markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alexander, C., & Heck, D. F. (2020). *Price discovery in Bitcoin: The impact of unregulated markets*. Journal of Financial Stability. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jfs.2020.100776).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alexander-2020-price-discovery-bitcoin",
  "type": "article-journal",
  "title": "Price discovery in Bitcoin: The impact of unregulated markets",
  "author": [
    {
      "given": "Carol",
      "family": "Alexander"
    },
    {
      "given": "Daniel F.",
      "family": "Heck"
    }
  ],
  "container-title": "Journal of Financial Stability",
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
  "URL": "https://doi.org/10.1016/j.jfs.2020.100776",
  "DOI": "10.1016/j.jfs.2020.100776"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jfs.2020.100776`, OpenAlex `W3041395050`). Inspected registry bibliographic record, venue classification, and citation metadata (`127` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `1d9668be2f878623d0a1ee1d736036db83fefac84ecc755eb5276c739ad2b528`) are staged outside version control under gitignored `literature/downloads/metadata/alexander-2020-price-discovery-bitcoin.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `19/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
