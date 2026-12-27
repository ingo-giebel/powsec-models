---
title: "Systematic equity-based credit risk: A CEV model with jump to default"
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
reference_key: "campi-2008-systematic-equity-credit"
---
# Systematic equity-based credit risk: A CEV model with jump to default

This record registers and evaluates *Systematic equity-based credit risk: A CEV model with jump to default* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Campi, L., Polbennikov, S., & Sbuelz, A. (2008). *Systematic equity-based credit risk: A CEV model with jump to default*. Journal of Economic Dynamics and Control. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jedc.2008.03.011).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "campi-2008-systematic-equity-credit",
  "type": "article-journal",
  "title": "Systematic equity-based credit risk: A CEV model with jump to default",
  "author": [
    {
      "given": "Luciano",
      "family": "Campi"
    },
    {
      "given": "Simon",
      "family": "Polbennikov"
    },
    {
      "given": "Alessandro",
      "family": "Sbuelz"
    }
  ],
  "container-title": "Journal of Economic Dynamics and Control",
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
  "URL": "https://doi.org/10.1016/j.jedc.2008.03.011",
  "DOI": "10.1016/j.jedc.2008.03.011"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jedc.2008.03.011`, OpenAlex `W2094379389`). Inspected registry bibliographic record, venue classification, and citation metadata (`40` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ad06a567f3fa4320d97449a527225572b0699ca094749c0fd488061351af9f8b`) are staged outside version control under gitignored `literature/downloads/metadata/campi-2008-systematic-equity-credit.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `12/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
