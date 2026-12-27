---
title: "Price Discovery in Bitcoin ETF Market"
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
reference_key: "kia-2025-price-discovery-bitcoin"
---
# Price Discovery in Bitcoin ETF Market

This record registers and evaluates *Price Discovery in Bitcoin ETF Market* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kia, K., Liu, B., Li, Q., Song, V., & Xu, K. (2025). *Price Discovery in Bitcoin ETF Market*. Financial Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/fire.70026).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kia-2025-price-discovery-bitcoin",
  "type": "article-journal",
  "title": "Price Discovery in Bitcoin ETF Market",
  "author": [
    {
      "given": "Kiana",
      "family": "Kia"
    },
    {
      "given": "Bo",
      "family": "Liu"
    },
    {
      "given": "Qian",
      "family": "Li"
    },
    {
      "given": "Victor",
      "family": "Song"
    },
    {
      "given": "Ke",
      "family": "Xu"
    }
  ],
  "container-title": "Financial Review",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1111/fire.70026",
  "DOI": "10.1111/fire.70026"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/fire.70026`, OpenAlex `W4414188807`). Inspected abstract and bibliographic scope (1019 characters of registry abstract text; `15` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `635625ca85bc6c412d52fcb1df5e857ea9dbb2850ba99e5a2f77af4f1238623a`) are staged outside version control under gitignored `literature/downloads/metadata/kia-2025-price-discovery-bitcoin.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
