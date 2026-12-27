---
title: "Contingent convertible lease modeling and credit risk management"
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
reference_key: "triki-2022-contingent-convertible-lease"
---
# Contingent convertible lease modeling and credit risk management

This record registers and evaluates *Contingent convertible lease modeling and credit risk management* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Triki, O., & Abid, F. (2022). *Contingent convertible lease modeling and credit risk management*. Financial Innovation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1186/s40854-022-00393-y).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "triki-2022-contingent-convertible-lease",
  "type": "article-journal",
  "title": "Contingent convertible lease modeling and credit risk management",
  "author": [
    {
      "given": "Ons",
      "family": "Triki"
    },
    {
      "given": "Fathi",
      "family": "Abid"
    }
  ],
  "container-title": "Financial Innovation",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1186/s40854-022-00393-y",
  "DOI": "10.1186/s40854-022-00393-y"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1186/s40854-022-00393-y`, OpenAlex `W4298005240`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `13` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `dccaef1dd6dfa6f30d185aff8e6d98163831b6e16c9fb42d51dff0b78db11b9c`) are staged outside version control under gitignored `literature/downloads/metadata/triki-2022-contingent-convertible-lease.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
