---
title: "Crypto Carry"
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
reference_key: "schmeling-2026-crypto-carry"
---
# Crypto Carry

This record registers and evaluates *Crypto Carry* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Schmeling, M., Schrimpf, A., & Todorov, K. (2026). *Crypto Carry*. Management Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/mnsc.2024.05069).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "schmeling-2026-crypto-carry",
  "type": "article-journal",
  "title": "Crypto Carry",
  "author": [
    {
      "given": "Maik",
      "family": "Schmeling"
    },
    {
      "given": "Andreas",
      "family": "Schrimpf"
    },
    {
      "given": "Karamfil",
      "family": "Todorov"
    }
  ],
  "container-title": "Management Science",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1287/mnsc.2024.05069",
  "DOI": "10.1287/mnsc.2024.05069"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/mnsc.2024.05069`, OpenAlex `W7160426931`). Inspected abstract and bibliographic scope (1146 characters of registry abstract text; `10` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `574892` bytes, SHA-256 `cd7d395e06a2edc3ac1da196f15603a44ed487ed8723b16e2cf1094fadd20639`) and full registry metadata snapshot (SHA-256 `b244fdb8727ffee9f823e924449aa9227ce25213e923a23ff5d291760e9ca3e5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Specific anchor note: Schmeling, Schrimpf, & Todorov (BIS WP 1087 / Management Science) Crypto Carry: cash-and-carry unwinds sell spot while buying back short futures, requiring separate futures margin vs. spot MTM accounting. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
