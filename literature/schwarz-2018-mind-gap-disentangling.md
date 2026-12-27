---
title: "Mind the Gap: Disentangling Credit and Liquidity in Risk Spreads"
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
reference_key: "schwarz-2018-mind-gap-disentangling"
---
# Mind the Gap: Disentangling Credit and Liquidity in Risk Spreads

This record registers and evaluates *Mind the Gap: Disentangling Credit and Liquidity in Risk Spreads* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Schwarz, K. B. (2018). *Mind the Gap: Disentangling Credit and Liquidity in Risk Spreads*. European Finance Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rof/rfy034).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "schwarz-2018-mind-gap-disentangling",
  "type": "article-journal",
  "title": "Mind the Gap: Disentangling Credit and Liquidity in Risk Spreads",
  "author": [
    {
      "given": "Krista B.",
      "family": "Schwarz"
    }
  ],
  "container-title": "European Finance Review",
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
  "URL": "https://doi.org/10.1093/rof/rfy034",
  "DOI": "10.1093/rof/rfy034"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rof/rfy034`, OpenAlex `W3122699700`). Inspected abstract and bibliographic scope (665 characters of registry abstract text; `221` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `369e280cd9ee68674b24836eb7da7567a3e7dd569c5861a7e3f462cfe35a00b0`) are staged outside version control under gitignored `literature/downloads/metadata/schwarz-2018-mind-gap-disentangling.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
