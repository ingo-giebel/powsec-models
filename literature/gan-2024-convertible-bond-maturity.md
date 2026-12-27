---
title: "Convertible bond maturity and debt overhang"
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
reference_key: "gan-2024-convertible-bond-maturity"
---
# Convertible bond maturity and debt overhang

This record registers and evaluates *Convertible bond maturity and debt overhang* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gan, L., Xia, X. P., Xu, W., & Zhang, H. (2024). *Convertible bond maturity and debt overhang*. International Review of Financial Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.irfa.2024.103410).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gan-2024-convertible-bond-maturity",
  "type": "article-journal",
  "title": "Convertible bond maturity and debt overhang",
  "author": [
    {
      "given": "Liu",
      "family": "Gan"
    },
    {
      "given": "Xin Ping",
      "family": "Xia"
    },
    {
      "given": "Wenyang",
      "family": "Xu"
    },
    {
      "given": "Hai",
      "family": "Zhang"
    }
  ],
  "container-title": "International Review of Financial Analysis",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1016/j.irfa.2024.103410",
  "DOI": "10.1016/j.irfa.2024.103410"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.irfa.2024.103410`, OpenAlex `W4400146575`). Inspected registry bibliographic record, venue classification, and citation metadata (`6` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `7aafaeb56bb74c5514d4f83835e5f46a9edca46ecf970e8ceccfe67724cdffe2`) are staged outside version control under gitignored `literature/downloads/metadata/gan-2024-convertible-bond-maturity.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `12/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
