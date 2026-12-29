---
title: "Evaluating Interval Forecasts"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "christoffersen-1998-evaluating-interval"
---
# Evaluating Interval Forecasts

This record registers and evaluates *Evaluating Interval Forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Christoffersen, P. (1998). *Evaluating Interval Forecasts*. International Economic Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2307/2527341).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "christoffersen-1998-evaluating-interval",
  "type": "article-journal",
  "title": "Evaluating Interval Forecasts",
  "author": [
    {
      "given": "Peter",
      "family": "Christoffersen"
    }
  ],
  "container-title": "International Economic Review",
  "issued": {
    "date-parts": [
      [
        1998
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
  "URL": "https://doi.org/10.2307/2527341",
  "DOI": "10.2307/2527341"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2307/2527341`, OpenAlex `W1977970167`). Inspected abstract and bibliographic scope (543 characters of registry abstract text; `3405` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `fde744ddee52a699f6353b9fc2a7c672885ec650554079978007db8869a9742a`) are staged outside version control under gitignored `literature/downloads/metadata/christoffersen-1998-evaluating-interval.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Specific anchor note: Christoffersen (1998) IER Markov conditional coverage and independence interval-forecast test. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
