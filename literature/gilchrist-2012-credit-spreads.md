---
title: "Credit Spreads and Business Cycle Fluctuations"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "gilchrist-2012-credit-spreads"
---
# Credit Spreads and Business Cycle Fluctuations

This record registers and evaluates *Credit Spreads and Business Cycle Fluctuations* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gilchrist, S., & Zakrajšek, E. (2012). *Credit Spreads and Business Cycle Fluctuations*. American Economic Review, *102*(4), 1692-1720. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1257/aer.102.4.1692).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gilchrist-2012-credit-spreads",
  "type": "article-journal",
  "title": "Credit Spreads and Business Cycle Fluctuations",
  "author": [
    {
      "given": "Simon",
      "family": "Gilchrist"
    },
    {
      "given": "Egon",
      "family": "Zakrajšek"
    }
  ],
  "container-title": "American Economic Review",
  "volume": "102",
  "issue": "4",
  "page": "1692-1720",
  "issued": {
    "date-parts": [
      [
        2012
      ]
    ]
  },
  "accessed": {
    "date-parts": [
      [
        2026,
        12,
        27
      ]
    ]
  },
  "URL": "https://doi.org/10.1257/aer.102.4.1692",
  "DOI": "10.1257/aer.102.4.1692"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1257/aer.102.4.1692`, OpenAlex `W2158366624`; inspected verbatim OpenAlex abstract; `2727` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated credit-spread citation-verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `25/25`, coupled-model relevance `22/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting Round 13 Macro-Equity Credit-Spread Motivation (`#sec-macro-shares`) across **M3, M5**.

Constructs a micro-level corporate credit spread index and decomposes it into expected-default risk and a residual excess bond premium, showing that increases in the excess bond premium reflect reductions in financial-sector risk-bearing capacity that contract credit supply and depress economic activity and asset prices. Specific anchor note: Cited in `#sec-macro-shares` specifically for the excess bond premium mechanism rather than raw aggregate corporate spread widening alone. Source-specific methodological boundary: Monthly US excess bond premium dynamics predict business-cycle contractions rather than weekly cross-country equity crash timing.
