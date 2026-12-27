---
title: "Inflation Risk in Corporate Bonds"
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
reference_key: "kang-2015-inflation-risk-corporate"
---
# Inflation Risk in Corporate Bonds

This record registers and evaluates *Inflation Risk in Corporate Bonds* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kang, J., & Pflueger, C. E. (2015). *Inflation Risk in Corporate Bonds*. The Journal of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/jofi.12195).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kang-2015-inflation-risk-corporate",
  "type": "article-journal",
  "title": "Inflation Risk in Corporate Bonds",
  "author": [
    {
      "given": "Johnny",
      "family": "Kang"
    },
    {
      "given": "Carolin E.",
      "family": "Pflueger"
    }
  ],
  "container-title": "The Journal of Finance",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.1111/jofi.12195",
  "DOI": "10.1111/jofi.12195"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/jofi.12195`, OpenAlex `W2333462489`). Inspected abstract and bibliographic scope (601 characters of registry abstract text; `148` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `994d36c1d06861729da065ea30fce6304fe1a1b38d0db77ea9aa950bd13b58e6`) are staged outside version control under gitignored `literature/downloads/metadata/kang-2015-inflation-risk-corporate.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
