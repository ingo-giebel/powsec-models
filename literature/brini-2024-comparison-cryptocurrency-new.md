---
title: "A comparison of cryptocurrency volatility-benchmarking new and mature asset classes"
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
reference_key: "brini-2024-comparison-cryptocurrency-new"
---
# A comparison of cryptocurrency volatility-benchmarking new and mature asset classes

This record registers and evaluates *A comparison of cryptocurrency volatility-benchmarking new and mature asset classes* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brini, A., & Lenz, J. (2024). *A comparison of cryptocurrency volatility-benchmarking new and mature asset classes*. Financial Innovation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1186/s40854-024-00646-y).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brini-2024-comparison-cryptocurrency-new",
  "type": "article-journal",
  "title": "A comparison of cryptocurrency volatility-benchmarking new and mature asset classes",
  "author": [
    {
      "given": "Alessio",
      "family": "Brini"
    },
    {
      "given": "Jimmie",
      "family": "Lenz"
    }
  ],
  "container-title": "Financial Innovation",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1186/s40854-024-00646-y",
  "DOI": "10.1186/s40854-024-00646-y"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1186/s40854-024-00646-y`, arXiv `2404.04962`, OpenAlex `W4400058997`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `51` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `73275247b7b935f7f400efa82d1b196241f8409b39cc480c63635e3378e2aab6`) are staged outside version control under gitignored `literature/downloads/metadata/brini-2024-comparison-cryptocurrency-new.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
