---
title: "Technical Trading and Cryptocurrencies"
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
reference_key: "hudson-2021-technical-trading-cryptocurrencies"
---
# Technical Trading and Cryptocurrencies

This record registers and evaluates *Technical Trading and Cryptocurrencies* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hudson, R., & Urquhart, A. (2021). *Technical Trading and Cryptocurrencies*. Annals of Operations Research, *297*(1-2), 191-220. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1007/s10479-019-03357-1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hudson-2021-technical-trading-cryptocurrencies",
  "type": "article-journal",
  "title": "Technical Trading and Cryptocurrencies",
  "author": [
    {
      "given": "Robert",
      "family": "Hudson"
    },
    {
      "given": "Andrew",
      "family": "Urquhart"
    }
  ],
  "container-title": "Annals of Operations Research",
  "volume": "297",
  "issue": "1-2",
  "page": "191-220",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1007/s10479-019-03357-1",
  "DOI": "10.1007/s10479-019-03357-1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1007/s10479-019-03357-1`, OpenAlex `W2970972678`; inspected verbatim OpenAlex abstract; `131` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated simple-rule benchmark prior-art record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `87/100`: methodological rigor `23/25`, coupled-model relevance `23/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Related Work Cryptocurrency Simple-Rule Benchmark Prior Art (`#sec-prior`) across **M3, M5**.

Evaluates almost 15,000 technical trading rules across five major rule classes on two Bitcoin markets and three additional cryptocurrencies using multiple-hypothesis data-snooping corrections and breakeven transaction-cost bounds. Specific anchor note: Documents large-scale cryptocurrency technical-rule testing cited in Related Work (`#sec-prior`), bounding the novelty claim of our fixed 20-round simple-rule battery. Source-specific methodological boundary: Benchmarks standalone technical rules against cryptocurrency buy-and-hold rather than comparing iterative learned forecasts and policies against fixed simple-rule baselines across published failure rounds.
