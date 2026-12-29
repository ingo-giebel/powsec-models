---
title: "Combining value-at-risk and expected-shortfall forecasts via the model confidence set"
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
reference_key: "amendola-2026-combining-value-risk"
---
# Combining value-at-risk and expected-shortfall forecasts via the model confidence set

This record registers and evaluates *Combining value-at-risk and expected-shortfall forecasts via the model confidence set* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Amendola, A., Candila, V., Naimoli, A., & Storti, G. (2026). *Combining value-at-risk and expected-shortfall forecasts via the model confidence set*. International Journal of Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ijforecast.2026.09.011).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "amendola-2026-combining-value-risk",
  "type": "article-journal",
  "title": "Combining value-at-risk and expected-shortfall forecasts via the model confidence set",
  "author": [
    {
      "given": "Alessandra",
      "family": "Amendola"
    },
    {
      "given": "Vincenzo",
      "family": "Candila"
    },
    {
      "given": "Antonio",
      "family": "Naimoli"
    },
    {
      "given": "Giuseppe",
      "family": "Storti"
    }
  ],
  "container-title": "International Journal of Forecasting",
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
  "URL": "https://doi.org/10.1016/j.ijforecast.2026.09.011",
  "DOI": "10.1016/j.ijforecast.2026.09.011"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ijforecast.2026.09.011`, arXiv `2406.06235`, OpenAlex `W4399554193`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `b3dcc7f6b6ce0ffeb22f7cb14309f1af9dc657f168f8725eb6fa25857b052702`) are staged outside version control under gitignored `literature/downloads/metadata/amendola-2026-combining-value-risk.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
