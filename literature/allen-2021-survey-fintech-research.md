---
title: "A Survey of Fintech Research and Policy Discussion"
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
reference_key: "allen-2021-survey-fintech-research"
---
# A Survey of Fintech Research and Policy Discussion

This record registers and evaluates *A Survey of Fintech Research and Policy Discussion* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Allen, F., Gu, X., & Jagtiani, J. A. (2021). *A Survey of Fintech Research and Policy Discussion*. Review of Corporate Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1561/114.00000007).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "allen-2021-survey-fintech-research",
  "type": "article-journal",
  "title": "A Survey of Fintech Research and Policy Discussion",
  "author": [
    {
      "given": "Franklin",
      "family": "Allen"
    },
    {
      "given": "Xian",
      "family": "Gu"
    },
    {
      "given": "Julapa A.",
      "family": "Jagtiani"
    }
  ],
  "container-title": "Review of Corporate Finance",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1561/114.00000007",
  "DOI": "10.1561/114.00000007"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1561/114.00000007`, OpenAlex `W3180237089`). Inspected abstract and bibliographic scope (1134 characters of registry abstract text; `421` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `abd26b52431bc72d33bc26305ec29d39f48b82723d06d0d4362e0e387ed784dd`) are staged outside version control under gitignored `literature/downloads/metadata/allen-2021-survey-fintech-research.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
