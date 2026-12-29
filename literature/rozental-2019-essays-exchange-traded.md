---
title: "Essays on exchange-traded funds"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "rozental-2019-essays-exchange-traded"
---
# Essays on exchange-traded funds

This record registers and evaluates *Essays on exchange-traded funds* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Rozental, H. (2019). *Essays on exchange-traded funds* [Thesis, University of Warwick]. Retrieved December 7, 2026, from [primary source](https://doi.org/10.82444/warw.33815752).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "rozental-2019-essays-exchange-traded",
  "type": "thesis",
  "title": "Essays on exchange-traded funds",
  "author": [
    {
      "given": "Hari",
      "family": "Rozental"
    }
  ],
  "publisher": "University of Warwick",
  "genre": "Thesis",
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
  "URL": "https://doi.org/10.82444/warw.33815752",
  "DOI": "10.82444/warw.33815752"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.82444/warw.33815752`, OpenAlex `W3106833670`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `6e8941f220ab5cb1fe59004ad12a47b3dc54f6a74002b095c999e3af5970b0f9`) are staged outside version control under gitignored `literature/downloads/metadata/rozental-2026-essays-exchange-traded.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Thesis completion date (`September 2019`, Doctor of Philosophy, Warwick Business School, University of Warwick) was reconciled on `2026-12-29` against the thesis PDF title page; the Warwick WRAP repository registered DOI `10.82444/warw.33815752` in 2026 for the September 2019 thesis.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
