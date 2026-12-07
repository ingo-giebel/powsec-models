---
title: "Systematic Risk, Debt Maturity, and the Term Structure of Credit Spreads"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "chen-2012-systematic-risk-debt"
---
# Systematic Risk, Debt Maturity, and the Term Structure of Credit Spreads

This record registers and evaluates *Systematic Risk, Debt Maturity, and the Term Structure of Credit Spreads* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, H., Xu, Y., & Yang, J. (2012). *Systematic Risk, Debt Maturity, and the Term Structure of Credit Spreads*. National Bureau of Economic Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3386/w18367).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2012-systematic-risk-debt",
  "type": "report",
  "title": "Systematic Risk, Debt Maturity, and the Term Structure of Credit Spreads",
  "author": [
    {
      "given": "Hui",
      "family": "Chen"
    },
    {
      "given": "Yu",
      "family": "Xu"
    },
    {
      "given": "Jun",
      "family": "Yang"
    }
  ],
  "container-title": "National Bureau of Economic Research",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://doi.org/10.3386/w18367",
  "DOI": "10.3386/w18367"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3386/w18367`, OpenAlex `W3125348235`). Inspected abstract and bibliographic scope (943 characters of registry abstract text; `81` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `5b1487ee5251a9030e6d0a9aa401eb69b6ef1560987ebe0d8d1966470406d07c`) are staged outside version control under gitignored `literature/downloads/metadata/chen-2012-systematic-risk-debt.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
