---
title: "Convertible bonds and bank risk-taking"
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
reference_key: "martynova-2018-convertible-bonds-bank"
---
# Convertible bonds and bank risk-taking

This record registers and evaluates *Convertible bonds and bank risk-taking* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Martynova, N., & Perotti, E. C. (2018). *Convertible bonds and bank risk-taking*. Journal of Financial Intermediation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jfi.2018.01.002).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "martynova-2018-convertible-bonds-bank",
  "type": "article-journal",
  "title": "Convertible bonds and bank risk-taking",
  "author": [
    {
      "given": "Natalya",
      "family": "Martynova"
    },
    {
      "given": "Enrico C.",
      "family": "Perotti"
    }
  ],
  "container-title": "Journal of Financial Intermediation",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1016/j.jfi.2018.01.002",
  "DOI": "10.1016/j.jfi.2018.01.002"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jfi.2018.01.002`, OpenAlex `W3121241022`). Inspected registry bibliographic record, venue classification, and citation metadata (`88` recorded citations at verification). A verified local artifact (`application/pdf`, `700300` bytes, SHA-256 `6a7d044dc214d8000c4ca6e02b6ea5d7744d33363ddf568a1b13c0c7603eb44b`) and full registry metadata snapshot (SHA-256 `f6f6a4db497f16b182e1d98fca40836df175405f362bf069017143defa0b5250`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
