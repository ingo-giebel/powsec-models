---
title: "Estimating Contingent Convertible credit spreadsin the Norwegian Bond Market using an option pricing approach"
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
reference_key: "lange-2019-estimating-contingent-credit"
---
# Estimating Contingent Convertible credit spreadsin the Norwegian Bond Market using an option pricing approach

This record registers and evaluates *Estimating Contingent Convertible credit spreadsin the Norwegian Bond Market using an option pricing approach* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

de Lange, P. E., Stiberg, K. A. H., & Aamo, P. E. (2019). *Estimating Contingent Convertible credit spreadsin the Norwegian Bond Market using an option pricing approach*. Beta. Retrieved December 7, 2026, from [primary source](https://doi.org/10.18261/issn.1504-3134-2019-02-06).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lange-2019-estimating-contingent-credit",
  "type": "article-journal",
  "title": "Estimating Contingent Convertible credit spreadsin the Norwegian Bond Market using an option pricing approach",
  "author": [
    {
      "given": "Petter Eilif",
      "family": "de Lange"
    },
    {
      "given": "Kim Andr\u00e9 Ha",
      "family": "Stiberg"
    },
    {
      "given": "Per Egil",
      "family": "Aamo"
    }
  ],
  "container-title": "Beta",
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
  "URL": "https://doi.org/10.18261/issn.1504-3134-2019-02-06",
  "DOI": "10.18261/issn.1504-3134-2019-02-06"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.18261/issn.1504-3134-2019-02-06`, OpenAlex `W2986642417`). Inspected abstract and bibliographic scope (900 characters of registry abstract text; `2` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c081686d88aa28f8f0376128690f2ded111f7b6f971c5f98659c8d2dd5fbfdad`) are staged outside version control under gitignored `literature/downloads/metadata/lange-2019-estimating-contingent-credit.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
