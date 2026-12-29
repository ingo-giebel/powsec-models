---
title: "Stablecoins 2.0: Economic Foundations and Risk-based Models"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "klages-2020-stablecoins-economic-risk"
---
# Stablecoins 2.0: Economic Foundations and Risk-based Models

This record registers and evaluates *Stablecoins 2.0: Economic Foundations and Risk-based Models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Klages‐Mundt, A., Harz, D., Gudgeon, L., Liu, J., & Minca, A. (2020). *Stablecoins 2.0: Economic Foundations and Risk-based Models*. ACM Conference on Advances in Financial Technologies (AFT). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3419614.3423261).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "klages-2020-stablecoins-economic-risk",
  "type": "paper-conference",
  "title": "Stablecoins 2.0: Economic Foundations and Risk-based Models",
  "author": [
    {
      "given": "Ariah",
      "family": "Klages\u2010Mundt"
    },
    {
      "given": "Dominik",
      "family": "Harz"
    },
    {
      "given": "Lewis",
      "family": "Gudgeon"
    },
    {
      "given": "Jun-You",
      "family": "Liu"
    },
    {
      "given": "Andreea",
      "family": "Minca"
    }
  ],
  "container-title": "ACM Conference on Advances in Financial Technologies (AFT)",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1145/3419614.3423261",
  "DOI": "10.1145/3419614.3423261"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3419614.3423261`, arXiv `2006.12388`, OpenAlex `W4288079492`). Inspected abstract and bibliographic scope (903 characters of registry abstract text; `144` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1120175` bytes, SHA-256 `efbeefff4af0e042880faff8d9de45a04fed01bf980363211640096b22ade1b4`) and full registry metadata snapshot (SHA-256 `3cdd9c08ca87dddba1b60b969ad4b7c74bfda54e150d56815f2ef977cad58f40`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
