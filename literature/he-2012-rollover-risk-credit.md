---
title: "Rollover Risk and Credit Risk"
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
reference_key: "he-2012-rollover-risk-credit"
---
# Rollover Risk and Credit Risk

This record registers and evaluates *Rollover Risk and Credit Risk* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

He, Z., & Xiong, W. (2012). *Rollover Risk and Credit Risk*. The Journal of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1540-6261.2012.01721.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "he-2012-rollover-risk-credit",
  "type": "article-journal",
  "title": "Rollover Risk and Credit Risk",
  "author": [
    {
      "given": "Zhiguo",
      "family": "He"
    },
    {
      "given": "Wei",
      "family": "Xiong"
    }
  ],
  "container-title": "The Journal of Finance",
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
  "URL": "https://doi.org/10.1111/j.1540-6261.2012.01721.x",
  "DOI": "10.1111/j.1540-6261.2012.01721.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1540-6261.2012.01721.x`, OpenAlex `W3123115626`). Inspected abstract and bibliographic scope (630 characters of registry abstract text; `764` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `396921` bytes, SHA-256 `8866d05cbd2af48258bd62f2beaa436156f99929ed2d1b4e9ecf8bd2144a6c95`) and full registry metadata snapshot (SHA-256 `d462827611aa65a35ec48fd139317c15e5e84491fd7579c71cccc9e03083c471`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `23/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
