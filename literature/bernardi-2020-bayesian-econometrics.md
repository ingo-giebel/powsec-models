---
title: "Bayesian Econometrics"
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
reference_key: "bernardi-2020-bayesian-econometrics"
---
# Bayesian Econometrics

This record registers and evaluates *Bayesian Econometrics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bernardi, M., Grassi, S., & Ravazzolo, F. (2020). *Bayesian Econometrics*. MDPI. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/books978-3-03943-786-3).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bernardi-2020-bayesian-econometrics",
  "type": "book",
  "title": "Bayesian Econometrics",
  "author": [
    {
      "given": "Mauro",
      "family": "Bernardi"
    },
    {
      "given": "Stefano",
      "family": "Grassi"
    },
    {
      "given": "Francesco",
      "family": "Ravazzolo"
    }
  ],
  "publisher": "MDPI",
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
  "URL": "https://doi.org/10.3390/books978-3-03943-786-3",
  "DOI": "10.3390/books978-3-03943-786-3"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/books978-3-03943-786-3`, OpenAlex `W4211209003`). Inspected abstract and bibliographic scope (1062 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c2803e27c7fd70a0cb1bee31d80db766cb05e2f2adcf18fc6e3c8440403bb874`) are staged outside version control under gitignored `literature/downloads/metadata/bernardi-2020-bayesian-econometrics.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
