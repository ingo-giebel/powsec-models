---
title: "Limits to Arbitrage: The Case of Single Stock Futures and Spot Prices"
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
reference_key: "aggarwal-2015-limits-arbitrage-case"
---
# Limits to Arbitrage: The Case of Single Stock Futures and Spot Prices

This record registers and evaluates *Limits to Arbitrage: The Case of Single Stock Futures and Spot Prices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Aggarwal, N. (2015). *Limits to Arbitrage: The Case of Single Stock Futures and Spot Prices*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.2585876).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "aggarwal-2015-limits-arbitrage-case",
  "type": "report",
  "title": "Limits to Arbitrage: The Case of Single Stock Futures and Spot Prices",
  "author": [
    {
      "given": "Nidhi",
      "family": "Aggarwal"
    }
  ],
  "publisher": "SSRN",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.2139/ssrn.2585876",
  "DOI": "10.2139/ssrn.2585876"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.2585876`, OpenAlex `W2238899537`). Inspected registry bibliographic record, venue classification, and citation metadata (`3` recorded citations at verification). A verified local artifact (`application/pdf`, `397311` bytes, SHA-256 `2f98bbe80612503141ac2aec0a5ad54802a2abc66abd01ee68128ca57546d293`) and full registry metadata snapshot (SHA-256 `77bdb11ae0f35b944a09f1c2aa89ec67caaaafc61b231609758a1b99bb3d58ad`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `60/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `9/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
