---
title: "The Structural Impact of Bitcoin Spot ETFs on Liquidity and Risk Spillovers in the Cryptocurrency Market"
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
reference_key: "tang-2026-structural-impact-bitcoin"
---
# The Structural Impact of Bitcoin Spot ETFs on Liquidity and Risk Spillovers in the Cryptocurrency Market

This record registers and evaluates *The Structural Impact of Bitcoin Spot ETFs on Liquidity and Risk Spillovers in the Cryptocurrency Market* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tang, S. (2026). *The Structural Impact of Bitcoin Spot ETFs on Liquidity and Risk Spillovers in the Cryptocurrency Market*. Science and Technology of Engineering Chemistry and Environmental Protection. Retrieved December 7, 2026, from [primary source](https://doi.org/10.61173/mpgy2h45).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tang-2026-structural-impact-bitcoin",
  "type": "article-journal",
  "title": "The Structural Impact of Bitcoin Spot ETFs on Liquidity and Risk Spillovers in the Cryptocurrency Market",
  "author": [
    {
      "given": "Shiyu",
      "family": "Tang"
    }
  ],
  "container-title": "Science and Technology of Engineering Chemistry and Environmental Protection",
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
  "URL": "https://doi.org/10.61173/mpgy2h45",
  "DOI": "10.61173/mpgy2h45"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.61173/mpgy2h45`, OpenAlex `W7132829192`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8a99944d1078604c413f83b263b4590d4cebe491ee71f7bcd1c793bcb5fb367a`) are staged outside version control under gitignored `literature/downloads/metadata/tang-2026-structural-impact-bitcoin.json`; unauthenticated publisher HTTP retrieval returned a landing, redirect, or anti-bot challenge shell rather than verifiable primary full text, so no local full-text artifact is claimed.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
