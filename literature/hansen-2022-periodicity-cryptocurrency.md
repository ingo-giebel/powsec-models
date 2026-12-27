---
title: "Periodicity in Cryptocurrency Volatility and Liquidity"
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
reference_key: "hansen-2022-periodicity-cryptocurrency"
---
# Periodicity in Cryptocurrency Volatility and Liquidity

This record registers and evaluates *Periodicity in Cryptocurrency Volatility and Liquidity* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hansen, P. R., Kim, C., & Kimbrough, W. (2024). *Periodicity in Cryptocurrency Volatility and Liquidity*. Journal of Financial Econometrics, *22*(1), 224-251. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/jjfinec/nbac034).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hansen-2022-periodicity-cryptocurrency",
  "type": "article-journal",
  "title": "Periodicity in Cryptocurrency Volatility and Liquidity",
  "author": [
    {
      "given": "Peter Reinhard",
      "family": "Hansen"
    },
    {
      "given": "Chan",
      "family": "Kim"
    },
    {
      "given": "Wade",
      "family": "Kimbrough"
    }
  ],
  "container-title": "Journal of Financial Econometrics",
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
  "URL": "https://doi.org/10.1093/jjfinec/nbac034",
  "DOI": "10.1093/jjfinec/nbac034",
  "volume": "22",
  "issue": "1",
  "page": "224-251"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/jjfinec/nbac034`, arXiv `2109.12142`, OpenAlex `W3203188784`). Inspected abstract and bibliographic scope (602 characters of registry abstract text; `60` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4257910` bytes, SHA-256 `9822df8c3344a950a2b003222d0190c9953ebd5fe7e79c172ca5c74945840d60`) and full registry metadata snapshot (SHA-256 `8bf5826f77f1af0dbc96e66624cd162dcf3555410717c92ebf8bf4ea75740cbb`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
