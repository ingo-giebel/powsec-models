---
title: "Price Efficiency of Cryptocurrencies"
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
reference_key: "miller-2026-price-efficiency"
---
# Price Efficiency of Cryptocurrencies

This record registers and evaluates *Price Efficiency of Cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Miller, J. L. (2026). *Price Efficiency of Cryptocurrencies*. Journal of risk and financial management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/jrfm19020143).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "miller-2026-price-efficiency",
  "type": "article-journal",
  "title": "Price Efficiency of Cryptocurrencies",
  "author": [
    {
      "given": "Jonathan Lee",
      "family": "Miller"
    }
  ],
  "container-title": "Journal of risk and financial management",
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
  "URL": "https://doi.org/10.3390/jrfm19020143",
  "DOI": "10.3390/jrfm19020143"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/jrfm19020143`, OpenAlex `W7128813540`). Inspected abstract and bibliographic scope (605 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `4bee4f5a3d91f180a428f2f388e2bb2cb3bd07475929d08cd625cc1cd70b3544`) are staged outside version control under gitignored `literature/downloads/metadata/miller-2026-price-efficiency.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
