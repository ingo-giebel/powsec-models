---
title: "The Comparison and Analysis of Exchange Traded Funds (ETFs) Return Rates"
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
reference_key: "yuan-2023-comparison-analysis-exchange"
---
# The Comparison and Analysis of Exchange Traded Funds (ETFs) Return Rates

This record registers and evaluates *The Comparison and Analysis of Exchange Traded Funds (ETFs) Return Rates* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yuan, L., & Zeng, S. (2023). *The Comparison and Analysis of Exchange Traded Funds (ETFs) Return Rates*. Journal of Applied Finance & Banking. Retrieved December 7, 2026, from [primary source](https://doi.org/10.47260/jafb/1324).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "yuan-2023-comparison-analysis-exchange",
  "type": "article-journal",
  "title": "The Comparison and Analysis of Exchange Traded Funds (ETFs) Return Rates",
  "author": [
    {
      "given": "Luqi",
      "family": "Yuan"
    },
    {
      "given": "Shihong",
      "family": "Zeng"
    }
  ],
  "container-title": "Journal of Applied Finance & Banking",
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
  "URL": "https://doi.org/10.47260/jafb/1324",
  "DOI": "10.47260/jafb/1324"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.47260/jafb/1324`, OpenAlex `W4318938781`). Inspected abstract and bibliographic scope (1133 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ad5fdcdf050ccedf53a782cbc9eb37e440fea63aff3a55e0ae7b1c7d38467c13`) are staged outside version control under gitignored `literature/downloads/metadata/yuan-2023-comparison-analysis-exchange.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
