---
title: "Arbitrage in the market for cryptocurrencies"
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
reference_key: "cr-2023-arbitrage-market-cryptocurrencies"
---
# Arbitrage in the market for cryptocurrencies

This record registers and evaluates *Arbitrage in the market for cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Crépellière, T., Pelster, M., & Zeisberger, S. (2023). *Arbitrage in the market for cryptocurrencies*. Journal of Financial Markets. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.finmar.2023.100817).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "cr-2023-arbitrage-market-cryptocurrencies",
  "type": "article-journal",
  "title": "Arbitrage in the market for cryptocurrencies",
  "author": [
    {
      "given": "Tommy",
      "family": "Cr\u00e9pelli\u00e8re"
    },
    {
      "given": "Matthias",
      "family": "Pelster"
    },
    {
      "given": "Stefan",
      "family": "Zeisberger"
    }
  ],
  "container-title": "Journal of Financial Markets",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1016/j.finmar.2023.100817",
  "DOI": "10.1016/j.finmar.2023.100817"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.finmar.2023.100817`, OpenAlex `W4319990272`). Inspected abstract and bibliographic scope (498 characters of registry abstract text; `55` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ae870b17cf72b2cf3e9931c6b66138e414a720afa3cc8b339e3c22a1eb235ad1`) are staged outside version control under gitignored `literature/downloads/metadata/cr-2023-arbitrage-market-cryptocurrencies.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
