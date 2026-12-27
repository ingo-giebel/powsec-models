---
title: "Exchange-traded funds and transparency in over-the-counter markets"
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
reference_key: "doan-2025-exchange-traded-funds"
---
# Exchange-traded funds and transparency in over-the-counter markets

This record registers and evaluates *Exchange-traded funds and transparency in over-the-counter markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Doan, V. (2025). *Exchange-traded funds and transparency in over-the-counter markets*. Review of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rof/rfaf019).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "doan-2025-exchange-traded-funds",
  "type": "article-journal",
  "title": "Exchange-traded funds and transparency in over-the-counter markets",
  "author": [
    {
      "given": "Viet-Dung",
      "family": "Doan"
    }
  ],
  "container-title": "Review of Finance",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1093/rof/rfaf019",
  "DOI": "10.1093/rof/rfaf019"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rof/rfaf019`, OpenAlex `W4408764547`). Inspected abstract and bibliographic scope (585 characters of registry abstract text; `6` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `30a6d44c883901da7b560a2bba68a9021b9d46e0c11dab319e4bedd6508a710a`) are staged outside version control under gitignored `literature/downloads/metadata/doan-2025-exchange-traded-funds.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
