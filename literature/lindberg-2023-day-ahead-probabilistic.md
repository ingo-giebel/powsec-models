---
title: "Day-ahead probabilistic forecasting at a co-located wind and solar power park in Sweden: Trading and forecast verification"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "lindberg-2023-day-ahead-probabilistic"
---
# Day-ahead probabilistic forecasting at a co-located wind and solar power park in Sweden: Trading and forecast verification

This record registers and evaluates *Day-ahead probabilistic forecasting at a co-located wind and solar power park in Sweden: Trading and forecast verification* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lindberg, O., Lingfors, D., Arnqvist, J., van der Meer, D., & Munkhammar, J. (2023). *Day-ahead probabilistic forecasting at a co-located wind and solar power park in Sweden: Trading and forecast verification*. Advances in Applied Energy. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.adapen.2022.100120).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lindberg-2023-day-ahead-probabilistic",
  "type": "article-journal",
  "title": "Day-ahead probabilistic forecasting at a co-located wind and solar power park in Sweden: Trading and forecast verification",
  "author": [
    {
      "given": "Oskar",
      "family": "Lindberg"
    },
    {
      "given": "David",
      "family": "Lingfors"
    },
    {
      "given": "Johan",
      "family": "Arnqvist"
    },
    {
      "given": "D.",
      "family": "van der Meer"
    },
    {
      "given": "Joakim",
      "family": "Munkhammar"
    }
  ],
  "container-title": "Advances in Applied Energy",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1016/j.adapen.2022.100120",
  "DOI": "10.1016/j.adapen.2022.100120"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.adapen.2022.100120`, OpenAlex `W4313531838`). Inspected abstract and bibliographic scope (1199 characters of registry abstract text; `71` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c9ca91fd1ec09aeecb96bd736c0d00cb29eed15aa84ae9c4e684e9de10243595`) are staged outside version control under gitignored `literature/downloads/metadata/lindberg-2023-day-ahead-probabilistic.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
