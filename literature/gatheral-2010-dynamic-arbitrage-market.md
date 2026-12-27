---
title: "No-dynamic-arbitrage and market impact"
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
reference_key: "gatheral-2010-dynamic-arbitrage-market"
---
# No-dynamic-arbitrage and market impact

This record registers and evaluates *No-dynamic-arbitrage and market impact* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gatheral, J. (2010). *No-dynamic-arbitrage and market impact*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697680903373692).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gatheral-2010-dynamic-arbitrage-market",
  "type": "article-journal",
  "title": "No-dynamic-arbitrage and market impact",
  "author": [
    {
      "given": "Jim",
      "family": "Gatheral"
    }
  ],
  "container-title": "Quantitative Finance",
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
  "URL": "https://doi.org/10.1080/14697680903373692",
  "DOI": "10.1080/14697680903373692"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697680903373692`, OpenAlex `W2103620446`). Inspected abstract and bibliographic scope (718 characters of registry abstract text; `531` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `b17aca0eae53f3349c685759178ef20dff7aed3cbc820ed00452a46288abf0da`) are staged outside version control under gitignored `literature/downloads/metadata/gatheral-2010-dynamic-arbitrage-market.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Gatheral (2010) no-dynamic-arbitrage conditions linking nonlinear transient market-impact shape to resilience decay kernels and round-trip invariance. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
