---
title: "Do Demand Curves for Stocks Slope Down?"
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
reference_key: "shleifer-1986-demand-curves-stocks"
---
# Do Demand Curves for Stocks Slope Down?

This record registers and evaluates *Do Demand Curves for Stocks Slope Down?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Shleifer, A. (1986). *Do Demand Curves for Stocks Slope Down?*. The Journal of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1540-6261.1986.tb04518.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "shleifer-1986-demand-curves-stocks",
  "type": "article-journal",
  "title": "Do Demand Curves for Stocks Slope Down?",
  "author": [
    {
      "given": "Andrei",
      "family": "Shleifer"
    }
  ],
  "container-title": "The Journal of Finance",
  "issued": {
    "date-parts": [
      [
        1986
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
  "URL": "https://doi.org/10.1111/j.1540-6261.1986.tb04518.x",
  "DOI": "10.1111/j.1540-6261.1986.tb04518.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1540-6261.1986.tb04518.x`, OpenAlex `W2062122835`). Inspected abstract and bibliographic scope (573 characters of registry abstract text; `1781` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d4af7d301b0515cfe14a3809a4732455e32d844bc96478132eb51f930b07bfb6`) are staged outside version control under gitignored `literature/downloads/metadata/shleifer-1986-demand-curves-stocks.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Specific anchor note: Shleifer (1986) downward-sloping demand curves under mechanical equity-index membership shifts. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
