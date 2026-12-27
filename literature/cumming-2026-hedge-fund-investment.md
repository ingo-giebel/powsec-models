---
title: "Hedge Fund Investment in Exchange Traded Funds"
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
reference_key: "cumming-2026-hedge-fund-investment"
---
# Hedge Fund Investment in Exchange Traded Funds

This record registers and evaluates *Hedge Fund Investment in Exchange Traded Funds* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Cumming, D. J., & Monteiro, P. (2026). *Hedge Fund Investment in Exchange Traded Funds*. European Financial Management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/eufm.70065).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "cumming-2026-hedge-fund-investment",
  "type": "article-journal",
  "title": "Hedge Fund Investment in Exchange Traded Funds",
  "author": [
    {
      "given": "Douglas J.",
      "family": "Cumming"
    },
    {
      "given": "Pedro",
      "family": "Monteiro"
    }
  ],
  "container-title": "European Financial Management",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1111/eufm.70065",
  "DOI": "10.1111/eufm.70065"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/eufm.70065`, OpenAlex `W7154453543`). Inspected abstract and bibliographic scope (625 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2919534` bytes, SHA-256 `51684a0c9a26c606659ee319919fe232b9a958cebef99acd42d5374279160729`) and full registry metadata snapshot (SHA-256 `6d148fa64743119ec1713c717029df6645390be2ac04ba274007de7fdab2e18b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
