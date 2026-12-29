---
title: "Tests of equal forecast accuracy and encompassing for nested models"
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
reference_key: "clark-2001-tests-equal-forecast"
---
# Tests of equal forecast accuracy and encompassing for nested models

This record registers and evaluates *Tests of equal forecast accuracy and encompassing for nested models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Clark, T. E., & McCracken, M. W. (2001). *Tests of equal forecast accuracy and encompassing for nested models*. Journal of Econometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/s0304-4076(01)00071-9).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "clark-2001-tests-equal-forecast",
  "type": "article-journal",
  "title": "Tests of equal forecast accuracy and encompassing for nested models",
  "author": [
    {
      "given": "Todd E.",
      "family": "Clark"
    },
    {
      "given": "Michael W.",
      "family": "McCracken"
    }
  ],
  "container-title": "Journal of Econometrics",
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
  "URL": "https://doi.org/10.1016/s0304-4076(01)00071-9",
  "DOI": "10.1016/s0304-4076(01)00071-9"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/s0304-4076(01)00071-9`, OpenAlex `W3020869666`). Inspected registry bibliographic record, venue classification, and citation metadata (`1288` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `794fff4e0c8fab1878d01eb58192d4557fd6bbbd7ec4168651d2bb0517b52dce`) are staged outside version control under gitignored `literature/downloads/metadata/clark-2001-tests-equal-forecast.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `23/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
