---
title: "VERIFICATION OF FORECASTS EXPRESSED IN TERMS OF PROBABILITY"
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
reference_key: "brier-1950-verification-forecasts-terms"
---
# VERIFICATION OF FORECASTS EXPRESSED IN TERMS OF PROBABILITY

This record registers and evaluates *VERIFICATION OF FORECASTS EXPRESSED IN TERMS OF PROBABILITY* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brier, G. W. (1950). *VERIFICATION OF FORECASTS EXPRESSED IN TERMS OF PROBABILITY*. Monthly Weather Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1175/1520-0493(1950)078<0001:vofeit>2.0.co;2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brier-1950-verification-forecasts-terms",
  "type": "article-journal",
  "title": "VERIFICATION OF FORECASTS EXPRESSED IN TERMS OF PROBABILITY",
  "author": [
    {
      "given": "Glenn W.",
      "family": "Brier"
    }
  ],
  "container-title": "Monthly Weather Review",
  "issued": {
    "date-parts": [
      [
        1950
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
  "URL": "https://doi.org/10.1175/1520-0493(1950)078<0001:vofeit>2.0.co;2",
  "DOI": "10.1175/1520-0493(1950)078<0001:vofeit>2.0.co;2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1175/1520-0493(1950)078<0001:vofeit>2.0.co;2`, OpenAlex `W2073241381`). Inspected registry bibliographic record, venue classification, and citation metadata (`7896` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `61f380eb48306cfd6b1a42a2b90aeb1f5f7a09c914bae7e6cdbc8d12b4cdefcc`) are staged outside version control under gitignored `literature/downloads/metadata/brier-1950-verification-forecasts-terms.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Specific anchor note: Brier (1950) foundational quadratic probability-forecast verification score. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
