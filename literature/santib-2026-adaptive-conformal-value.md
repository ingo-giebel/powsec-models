---
title: "Adaptive conformal recalibration of value at risk in market stress windows: hit rates move towards the target on ten models, and the back-tests accept the wrapped runs too easily"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "santib-2026-adaptive-conformal-value"
---
# Adaptive conformal recalibration of value at risk in market stress windows: hit rates move towards the target on ten models, and the back-tests accept the wrapped runs too easily

This record registers and evaluates *Adaptive conformal recalibration of value at risk in market stress windows: hit rates move towards the target on ten models, and the back-tests accept the wrapped runs too easily* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Santibáñez-Leal, F. A. (2026). *Adaptive conformal recalibration of value at risk in market stress windows: hit rates move towards the target on ten models, and the back-tests accept the wrapped runs too easily*. Zenodo (CERN European Organization for Nuclear Research). Retrieved December 7, 2026, from [primary source](https://doi.org/10.5281/zenodo.24053155).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "santib-2026-adaptive-conformal-value",
  "type": "report",
  "title": "Adaptive conformal recalibration of value at risk in market stress windows: hit rates move towards the target on ten models, and the back-tests accept the wrapped runs too easily",
  "author": [
    {
      "given": "Felipe A.",
      "family": "Santib\u00e1\u00f1ez-Leal"
    }
  ],
  "container-title": "Zenodo (CERN European Organization for Nuclear Research)",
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
  "URL": "https://doi.org/10.5281/zenodo.24053155",
  "DOI": "10.5281/zenodo.24053155"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5281/zenodo.24053155`, OpenAlex `W7225615904`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `16` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0024a634444d53087757cd13354ab8baee5c65b4e561124d1078bfb099b7fb83`) are staged outside version control under gitignored `literature/downloads/metadata/santib-2026-adaptive-conformal-value.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
