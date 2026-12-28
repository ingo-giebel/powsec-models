---
title: "ETF Arbitrage Under Liquidity Mismatch"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "pan-2017-etf-arbitrage-liquidity"
---
# ETF Arbitrage Under Liquidity Mismatch

This record registers and evaluates *ETF Arbitrage Under Liquidity Mismatch* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pan, K., & Zeng, Y. (2017). *ETF Arbitrage Under Liquidity Mismatch*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.2895478).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pan-2017-etf-arbitrage-liquidity",
  "type": "report",
  "title": "ETF Arbitrage Under Liquidity Mismatch",
  "author": [
    {
      "given": "Kevin",
      "family": "Pan"
    },
    {
      "given": "Yao",
      "family": "Zeng"
    }
  ],
  "publisher": "SSRN",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.2139/ssrn.2895478",
  "DOI": "10.2139/ssrn.2895478"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.2895478`, OpenAlex `W2573253601`). Inspected registry bibliographic record, venue classification, and citation metadata (`83` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e9a22a1814ae72d42edce98c6ab72067867747399c637600e49e630c63a84935`) are staged outside version control under gitignored `literature/downloads/metadata/pan-2017-etf-arbitrage-liquidity.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Specific anchor note: Pan & Zeng ETF arbitrage under authorized-participant balance-sheet and underlying-asset liquidity mismatch (structural mechanism analogy, not a direct BTC flow elasticity). Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
