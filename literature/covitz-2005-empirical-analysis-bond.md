---
title: "An Empirical Analysis of Bond Recovery Rates: Exploring a Structural View of Default"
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
reference_key: "covitz-2005-empirical-analysis-bond"
---
# An Empirical Analysis of Bond Recovery Rates: Exploring a Structural View of Default

This record registers and evaluates *An Empirical Analysis of Bond Recovery Rates: Exploring a Structural View of Default* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Covitz, D. M., & Han, S. (2005). *An Empirical Analysis of Bond Recovery Rates: Exploring a Structural View of Default*. Finance and Economics Discussion Series. Retrieved December 7, 2026, from [primary source](https://doi.org/10.17016/feds.2005.10).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "covitz-2005-empirical-analysis-bond",
  "type": "article-journal",
  "title": "An Empirical Analysis of Bond Recovery Rates: Exploring a Structural View of Default",
  "author": [
    {
      "given": "Daniel M.",
      "family": "Covitz"
    },
    {
      "given": "Song",
      "family": "Han"
    }
  ],
  "container-title": "Finance and Economics Discussion Series",
  "issued": {
    "date-parts": [
      [
        2005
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
  "URL": "https://doi.org/10.17016/feds.2005.10",
  "DOI": "10.17016/feds.2005.10"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.17016/feds.2005.10`, OpenAlex `W1572901962`). Inspected abstract and bibliographic scope (915 characters of registry abstract text; `43` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `78228e467fb9a0ce5831f07ac729697f02c2b77af35283a2cded5eb4e614fcb2`) are staged outside version control under gitignored `literature/downloads/metadata/covitz-2005-empirical-analysis-bond.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
