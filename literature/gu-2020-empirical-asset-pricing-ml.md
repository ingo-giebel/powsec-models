---
title: "Empirical Asset Pricing via Machine Learning"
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
reference_key: "gu-2020-empirical-asset-pricing-ml"
---
# Empirical Asset Pricing via Machine Learning

This record registers and evaluates *Empirical Asset Pricing via Machine Learning* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gu, S., Kelly, B., & Xiu, D. (2020). *Empirical Asset Pricing via Machine Learning*. The Review of Financial Studies, *33*(5), 2223-2273. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1093/rfs/hhaa009).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gu-2020-empirical-asset-pricing-ml",
  "type": "article-journal",
  "title": "Empirical Asset Pricing via Machine Learning",
  "author": [
    {
      "given": "Shihao",
      "family": "Gu"
    },
    {
      "given": "Bryan",
      "family": "Kelly"
    },
    {
      "given": "Dacheng",
      "family": "Xiu"
    }
  ],
  "container-title": "The Review of Financial Studies",
  "volume": "33",
  "issue": "5",
  "page": "2223-2273",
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
        27
      ]
    ]
  },
  "URL": "https://doi.org/10.1093/rfs/hhaa009",
  "DOI": "10.1093/rfs/hhaa009"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1093/rfs/hhaa009`, OpenAlex `W4205539948`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`794` characters of verbatim OpenAlex abstract text; `4130` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `25/25`, coupled-model relevance `23/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Cross-Sectional vs Time-Series Return Forecasting Synthesis (Section 2 & Appendix E `#sec-nn-foundations`) across **M3, M5**.

Benchmarks penalized regressions, boosted trees, and shallow-to-medium feedforward neural networks across `30,000` US equities over `60` years (`94` characteristics), showing that shallow `1-3` layer MLPs and trees capture nonlinear factor interactions in large cross-sections. Specific anchor note: Provides the canonical positive asset-pricing ML benchmark contrasted in Appendix E (`#sec-nn-foundations`) to explain why shallow cross-sectional pooling succeeds across `30,000` stocks while single-asset daily time-series MLPs fail on Bitcoin and aggregate indices. Source-specific methodological boundary: Cross-sectional return predictability relies on pooling millions of stock-month observations and harvesting illiquidity or factor premia across thousands of securities; those statistical degrees of freedom vanish when timing a single macro asset (`BTC` vs `MSCI` vs `BIL`) net of trading friction.
