---
title: "Contingent Convertible Debt: The Impact on Equity Holders"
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
reference_key: "boursicot-2019-contingent-convertible-debt"
---
# Contingent Convertible Debt: The Impact on Equity Holders

This record registers and evaluates *Contingent Convertible Debt: The Impact on Equity Holders* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Boursicot, D., Gauthier, G., & Pourkalbassi, F. (2019). *Contingent Convertible Debt: The Impact on Equity Holders*. Risks. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/risks7020047).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "boursicot-2019-contingent-convertible-debt",
  "type": "article-journal",
  "title": "Contingent Convertible Debt: The Impact on Equity Holders",
  "author": [
    {
      "given": "Delphine",
      "family": "Boursicot"
    },
    {
      "given": "Genevi\u00e8ve",
      "family": "Gauthier"
    },
    {
      "given": "Farhad",
      "family": "Pourkalbassi"
    }
  ],
  "container-title": "Risks",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.3390/risks7020047",
  "DOI": "10.3390/risks7020047"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/risks7020047`, OpenAlex `W2941766477`). Inspected abstract and bibliographic scope (718 characters of registry abstract text; `3` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a10809a4d288ed0c3f104503d978c29e0b02c7906c4224475389108b03c75eb1`) are staged outside version control under gitignored `literature/downloads/metadata/boursicot-2019-contingent-convertible-debt.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
