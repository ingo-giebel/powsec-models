---
title: "Corporate Bond Default Risk: A 150-Year Perspective"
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
reference_key: "giesecke-2010-corporate-bond-default"
---
# Corporate Bond Default Risk: A 150-Year Perspective

This record registers and evaluates *Corporate Bond Default Risk: A 150-Year Perspective* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Giesecke, K., Longstaff, F. A., Schaefer, S. M., & Strebulaev, I. A. (2010). *Corporate Bond Default Risk: A 150-Year Perspective*. National Bureau of Economic Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3386/w15848).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "giesecke-2010-corporate-bond-default",
  "type": "report",
  "title": "Corporate Bond Default Risk: A 150-Year Perspective",
  "author": [
    {
      "given": "Kay",
      "family": "Giesecke"
    },
    {
      "given": "Francis A.",
      "family": "Longstaff"
    },
    {
      "given": "Stephen M.",
      "family": "Schaefer"
    },
    {
      "given": "Ilya A.",
      "family": "Strebulaev"
    }
  ],
  "container-title": "National Bureau of Economic Research",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.3386/w15848",
  "DOI": "10.3386/w15848"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3386/w15848`, OpenAlex `W3124020533`). Inspected abstract and bibliographic scope (913 characters of registry abstract text; `48` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3f382044b0c9c98dc0a016c1d260c59a3d28865a6b101d6bb3104f4683bdbe0d`) are staged outside version control under gitignored `literature/downloads/metadata/giesecke-2010-corporate-bond-default.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
