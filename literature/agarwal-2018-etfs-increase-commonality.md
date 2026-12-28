---
title: "Do ETFs Increase the Commonality in Liquidity of Underlying Stocks?"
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
reference_key: "agarwal-2018-etfs-increase-commonality"
---
# Do ETFs Increase the Commonality in Liquidity of Underlying Stocks?

This record registers and evaluates *Do ETFs Increase the Commonality in Liquidity of Underlying Stocks?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Agarwal, V., Hanouna, P. E., Moussawi, R., & Stahel, C. W. (2018). *Do ETFs Increase the Commonality in Liquidity of Underlying Stocks?*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.3001524).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "agarwal-2018-etfs-increase-commonality",
  "type": "report",
  "title": "Do ETFs Increase the Commonality in Liquidity of Underlying Stocks?",
  "author": [
    {
      "given": "Vikas",
      "family": "Agarwal"
    },
    {
      "given": "Paul E.",
      "family": "Hanouna"
    },
    {
      "given": "Rabih",
      "family": "Moussawi"
    },
    {
      "given": "Christof W.",
      "family": "Stahel"
    }
  ],
  "publisher": "SSRN",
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
  "URL": "https://doi.org/10.2139/ssrn.3001524",
  "DOI": "10.2139/ssrn.3001524"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.3001524`, OpenAlex `W2808202768`). Inspected registry bibliographic record, venue classification, and citation metadata (`73` recorded citations at verification). A verified local artifact (`application/pdf`, `941131` bytes, SHA-256 `8b95a1dd7ecf8a848695207db07988d30dacad839c0e8d12e5a5ba0ef3279805`) and full registry metadata snapshot (SHA-256 `ce98420c0fd9b6493ab8b85599fb5780b4f1f2fc17653bd2fc1c25a157bf4863`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
