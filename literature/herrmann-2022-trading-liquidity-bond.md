---
title: "Trading and liquidity in the catastrophe bond market"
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
reference_key: "herrmann-2022-trading-liquidity-bond"
---
# Trading and liquidity in the catastrophe bond market

This record registers and evaluates *Trading and liquidity in the catastrophe bond market* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Herrmann, M., & Hibbeln, M. T. (2022). *Trading and liquidity in the catastrophe bond market*. Journal of Risk & Insurance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/jori.12407).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "herrmann-2022-trading-liquidity-bond",
  "type": "article-journal",
  "title": "Trading and liquidity in the catastrophe bond market",
  "author": [
    {
      "given": "Markus",
      "family": "Herrmann"
    },
    {
      "given": "Martin Thomas",
      "family": "Hibbeln"
    }
  ],
  "container-title": "Journal of Risk & Insurance",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1111/jori.12407",
  "DOI": "10.1111/jori.12407"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/jori.12407`, OpenAlex `W4300817589`). Inspected abstract and bibliographic scope (845 characters of registry abstract text; `22` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `edf6653e35344557fbd2974f2a1927197664714f4f09c4019aa1221753605524`) are staged outside version control under gitignored `literature/downloads/metadata/herrmann-2022-trading-liquidity-bond.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
