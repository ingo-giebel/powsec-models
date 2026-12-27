---
title: "Convertible Bonds: Valuation and Optimal Strategies for Call and Conversion"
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
reference_key: "brennan-1977-convertible-bonds-valuation"
---
# Convertible Bonds: Valuation and Optimal Strategies for Call and Conversion

This record registers and evaluates *Convertible Bonds: Valuation and Optimal Strategies for Call and Conversion* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brennan, M. J., & Schwartz, E. S. (1977). *Convertible Bonds: Valuation and Optimal Strategies for Call and Conversion*. The Journal of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1540-6261.1977.tb03364.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brennan-1977-convertible-bonds-valuation",
  "type": "article-journal",
  "title": "Convertible Bonds: Valuation and Optimal Strategies for Call and Conversion",
  "author": [
    {
      "given": "Michael John",
      "family": "Brennan"
    },
    {
      "given": "Eduardo S.",
      "family": "Schwartz"
    }
  ],
  "container-title": "The Journal of Finance",
  "issued": {
    "date-parts": [
      [
        1977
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
  "URL": "https://doi.org/10.1111/j.1540-6261.1977.tb03364.x",
  "DOI": "10.1111/j.1540-6261.1977.tb03364.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1540-6261.1977.tb03364.x`, OpenAlex `W2119987604`). Inspected registry bibliographic record, venue classification, and citation metadata (`514` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a479db1db80e187df8b00332d9b02b228a0efd7ffc7c4fdddb1e0bb41bc224db`) are staged outside version control under gitignored `literature/downloads/metadata/brennan-1977-convertible-bonds-valuation.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Specific anchor note: Brennan & Schwartz (1977) contingent-claims valuation and optimal call/conversion boundaries of corporate convertible bonds (unsecured converts are not BTC margin loans). Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
