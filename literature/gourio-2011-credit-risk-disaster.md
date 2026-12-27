---
title: "Credit Risk and Disaster Risk"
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
reference_key: "gourio-2011-credit-risk-disaster"
---
# Credit Risk and Disaster Risk

This record registers and evaluates *Credit Risk and Disaster Risk* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gourio, F. (2013). *Credit Risk and Disaster Risk*. American Economic Journal: Macroeconomics, *5*(3), 1-34. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1257/mac.5.3.1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gourio-2011-credit-risk-disaster",
  "type": "article-journal",
  "title": "Credit Risk and Disaster Risk",
  "author": [
    {
      "given": "François",
      "family": "Gourio"
    }
  ],
  "container-title": "American Economic Journal: Macroeconomics",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1257/mac.5.3.1",
  "DOI": "10.1257/mac.5.3.1",
  "volume": "5",
  "issue": "3",
  "page": "1-34"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1257/mac.5.3.1`, OpenAlex `W3023145917`). Inspected abstract and bibliographic scope (765 characters of registry abstract text; `204` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f4d73d4e294dcec5db26ed7f17bbeae2fe1f298f159abaf254dc3263e4c75a52`) are staged outside version control under gitignored `literature/downloads/metadata/gourio-2011-credit-risk-disaster.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
