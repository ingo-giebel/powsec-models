---
title: "Explaining credit ratings through a perpetual-debt structural model"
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
reference_key: "barone-2021-explaining-credit-ratings"
---
# Explaining credit ratings through a perpetual-debt structural model

This record registers and evaluates *Explaining credit ratings through a perpetual-debt structural model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Barone, G. (2021). *Explaining credit ratings through a perpetual-debt structural model*. The Journal of Credit Risk. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21314/jcr.2021.003).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "barone-2021-explaining-credit-ratings",
  "type": "article-journal",
  "title": "Explaining credit ratings through a perpetual-debt structural model",
  "author": [
    {
      "given": "Gaia",
      "family": "Barone"
    }
  ],
  "container-title": "The Journal of Credit Risk",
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
  "URL": "https://doi.org/10.21314/jcr.2021.003",
  "DOI": "10.21314/jcr.2021.003"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21314/jcr.2021.003`, OpenAlex `W3183870335`). Inspected abstract and bibliographic scope (791 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `449019` bytes, SHA-256 `38fad8378f37319072a7001cda5ff549733bc2859477e5cdaeaf8d764289d5ba`) and full registry metadata snapshot (SHA-256 `890dc6166573af46e0de4ae16670b5eb94ae03290a073694c8345518b61de0be`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
