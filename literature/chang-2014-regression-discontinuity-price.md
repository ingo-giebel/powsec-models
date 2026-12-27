---
title: "Regression Discontinuity and the Price Effects of Stock Market Indexing"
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
reference_key: "chang-2014-regression-discontinuity-price"
---
# Regression Discontinuity and the Price Effects of Stock Market Indexing

This record registers and evaluates *Regression Discontinuity and the Price Effects of Stock Market Indexing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chang, Y., Hong, H. G., & Liskovich, I. (2014). *Regression Discontinuity and the Price Effects of Stock Market Indexing*. Review of Financial Studies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rfs/hhu041).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chang-2014-regression-discontinuity-price",
  "type": "article-journal",
  "title": "Regression Discontinuity and the Price Effects of Stock Market Indexing",
  "author": [
    {
      "given": "Yen\u2010Cheng",
      "family": "Chang"
    },
    {
      "given": "Harrison G.",
      "family": "Hong"
    },
    {
      "given": "Inessa",
      "family": "Liskovich"
    }
  ],
  "container-title": "Review of Financial Studies",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.1093/rfs/hhu041",
  "DOI": "10.1093/rfs/hhu041"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rfs/hhu041`, OpenAlex `W3125012689`). Inspected abstract and bibliographic scope (599 characters of registry abstract text; `409` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `6795bdc1e73afba3bb067d12c9e49f52b47ff1af7e0582f36b17319493185a97`) are staged outside version control under gitignored `literature/downloads/metadata/chang-2014-regression-discontinuity-price.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Specific anchor note: Chang, Hong, & Liskovich (2015) regression-discontinuity identification of equity-index addition/deletion price pressure (index deletion sells corporate shares, not underlying treasury BTC directly). Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
