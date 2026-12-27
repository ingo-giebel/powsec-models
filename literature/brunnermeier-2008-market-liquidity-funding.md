---
title: "Market Liquidity and Funding Liquidity"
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
reference_key: "brunnermeier-2008-market-liquidity-funding"
---
# Market Liquidity and Funding Liquidity

This record registers and evaluates *Market Liquidity and Funding Liquidity* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brunnermeier, M. K., & Pedersen, L. H. (2008). *Market Liquidity and Funding Liquidity*. Review of Financial Studies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rfs/hhn098).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brunnermeier-2008-market-liquidity-funding",
  "type": "article-journal",
  "title": "Market Liquidity and Funding Liquidity",
  "author": [
    {
      "given": "Markus Konrad",
      "family": "Brunnermeier"
    },
    {
      "given": "Lasse Heje",
      "family": "Pedersen"
    }
  ],
  "container-title": "Review of Financial Studies",
  "issued": {
    "date-parts": [
      [
        2008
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
  "URL": "https://doi.org/10.1093/rfs/hhn098",
  "DOI": "10.1093/rfs/hhn098"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rfs/hhn098`, OpenAlex `W3121630491`). Inspected abstract and bibliographic scope (946 characters of registry abstract text; `6217` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `b3c07faae1aad1dc1417023b166357d7f0196f451819f3fdbfca046eb1ff5b0d`) are staged outside version control under gitignored `literature/downloads/metadata/brunnermeier-2008-market-liquidity-funding.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Brunnermeier & Pedersen (2009) RFS coupled funding-liquidity and market-liquidity loss spirals. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
