---
title: "Bitcoin Supply, Demand, and Price Dynamics"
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
reference_key: "rudd-2025-bitcoin-supply-demand"
---
# Bitcoin Supply, Demand, and Price Dynamics

This record registers and evaluates *Bitcoin Supply, Demand, and Price Dynamics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Rudd, M. A., & Porter, D. (2025). *Bitcoin Supply, Demand, and Price Dynamics*. Journal of risk and financial management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/jrfm18100570).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "rudd-2025-bitcoin-supply-demand",
  "type": "article-journal",
  "title": "Bitcoin Supply, Demand, and Price Dynamics",
  "author": [
    {
      "given": "Murray A.",
      "family": "Rudd"
    },
    {
      "given": "Dennis",
      "family": "Porter"
    }
  ],
  "container-title": "Journal of risk and financial management",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.3390/jrfm18100570",
  "DOI": "10.3390/jrfm18100570"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/jrfm18100570`, OpenAlex `W4414947857`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `8` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `10a44e7b440d82ddbf6c249aa688feb6f50584dc2134655fc9f306246b6ca36d`) are staged outside version control under gitignored `literature/downloads/metadata/rudd-2025-bitcoin-supply-demand.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
