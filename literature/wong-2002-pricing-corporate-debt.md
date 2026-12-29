---
title: "The pricing of corporate debt and related issues"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "wong-2002-pricing-corporate-debt"
---
# The pricing of corporate debt and related issues

This record registers and evaluates *The pricing of corporate debt and related issues* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wong, C. W. M. (2002). *The pricing of corporate debt and related issues* [Thesis, University of Warwick]. Retrieved December 7, 2026, from [primary source](https://doi.org/10.82444/warw.33489520).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wong-2002-pricing-corporate-debt",
  "type": "thesis",
  "title": "The pricing of corporate debt and related issues",
  "author": [
    {
      "given": "Chi Wing Mark",
      "family": "Wong"
    }
  ],
  "publisher": "University of Warwick",
  "genre": "Thesis",
  "issued": {
    "date-parts": [
      [
        2002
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
  "URL": "https://doi.org/10.82444/warw.33489520",
  "DOI": "10.82444/warw.33489520"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.82444/warw.33489520`, OpenAlex `W1854896204`). Inspected abstract and bibliographic scope (1199 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `28fbf86b1e6e8d0bf25111655d767396137bae43f7e537897d17860d29e648f5`) are staged outside version control under gitignored `literature/downloads/metadata/wong-2026-pricing-corporate-debt.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Thesis completion date (`March 2002`, submitted October 2001, Warwick Business School, University of Warwick) was reconciled on `2026-12-29` against the thesis PDF title page; the Warwick WRAP repository registered DOI `10.82444/warw.33489520` in 2026 for the March 2002 thesis.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
