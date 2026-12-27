---
title: "Liquidity provision in ETF markets: The basket and beyond"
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
reference_key: "calamia-2019-liquidity-provision-etf"
---
# Liquidity provision in ETF markets: The basket and beyond

This record registers and evaluates *Liquidity provision in ETF markets: The basket and beyond* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Calamia, A., Deville, L., & Riva, F. (2019). *Liquidity provision in ETF markets: The basket and beyond*. Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3917/e.fina.401.0053).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "calamia-2019-liquidity-provision-etf",
  "type": "article-journal",
  "title": "Liquidity provision in ETF markets: The basket and beyond",
  "author": [
    {
      "given": "Anna",
      "family": "Calamia"
    },
    {
      "given": "Laurent",
      "family": "Deville"
    },
    {
      "given": "Fabrice",
      "family": "Riva"
    }
  ],
  "container-title": "Finance",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.3917/e.fina.401.0053",
  "DOI": "10.3917/e.fina.401.0053"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3917/e.fina.401.0053`, OpenAlex `W2955365875`). Inspected abstract and bibliographic scope (1183 characters of registry abstract text; `6` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `91ca014152a6f4c788c964f95142ab9ef784e8e1277d7ec50bc4b7ce84cf5de4`) are staged outside version control under gitignored `literature/downloads/metadata/calamia-2019-liquidity-provision-etf.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
