---
title: "Interpretation of Rank Histograms for Verifying Ensemble Forecasts"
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
reference_key: "hamill-2001-interpretation-rank-histograms"
---
# Interpretation of Rank Histograms for Verifying Ensemble Forecasts

This record registers and evaluates *Interpretation of Rank Histograms for Verifying Ensemble Forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hamill, T. M. (2001). *Interpretation of Rank Histograms for Verifying Ensemble Forecasts*. Monthly Weather Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1175/1520-0493(2001)129<0550:iorhfv>2.0.co;2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hamill-2001-interpretation-rank-histograms",
  "type": "article-journal",
  "title": "Interpretation of Rank Histograms for Verifying Ensemble Forecasts",
  "author": [
    {
      "given": "Thomas M.",
      "family": "Hamill"
    }
  ],
  "container-title": "Monthly Weather Review",
  "issued": {
    "date-parts": [
      [
        2001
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
  "URL": "https://doi.org/10.1175/1520-0493(2001)129<0550:iorhfv>2.0.co;2",
  "DOI": "10.1175/1520-0493(2001)129<0550:iorhfv>2.0.co;2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1175/1520-0493(2001)129<0550:iorhfv>2.0.co;2`, OpenAlex `W2069821006`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1007` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e3a91d1e3302dfc9b2f6d977fe03d125070f93f4808956d8b0353e7ef27c71eb`) are staged outside version control under gitignored `literature/downloads/metadata/hamill-2001-interpretation-rank-histograms.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
