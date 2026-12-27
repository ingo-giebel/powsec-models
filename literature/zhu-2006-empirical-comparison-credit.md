---
title: "An Empirical Comparison of Credit Spreads between the Bond Market and the Credit Default Swap Market"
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
reference_key: "zhu-2006-empirical-comparison-credit"
---
# An Empirical Comparison of Credit Spreads between the Bond Market and the Credit Default Swap Market

This record registers and evaluates *An Empirical Comparison of Credit Spreads between the Bond Market and the Credit Default Swap Market* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhu, H. (2006). *An Empirical Comparison of Credit Spreads between the Bond Market and the Credit Default Swap Market*. Journal of Financial Services Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10693-006-7626-x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhu-2006-empirical-comparison-credit",
  "type": "article-journal",
  "title": "An Empirical Comparison of Credit Spreads between the Bond Market and the Credit Default Swap Market",
  "author": [
    {
      "given": "Haibin",
      "family": "Zhu"
    }
  ],
  "container-title": "Journal of Financial Services Research",
  "issued": {
    "date-parts": [
      [
        2006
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
  "URL": "https://doi.org/10.1007/s10693-006-7626-x",
  "DOI": "10.1007/s10693-006-7626-x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10693-006-7626-x`, OpenAlex `W3121328583`). Inspected registry bibliographic record, venue classification, and citation metadata (`579` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `62f11ecb1afa9bd6fa0da59a3181363038cbec573ec910bd077809f27bcb75a9`) are staged outside version control under gitignored `literature/downloads/metadata/zhu-2006-empirical-comparison-credit.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `21/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
