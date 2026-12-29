---
title: "scores: A Python package for verifying and evaluating models and predictions with xarray"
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
reference_key: "leeuwenburg-2024-scores-python-package"
---
# scores: A Python package for verifying and evaluating models and predictions with xarray

This record registers and evaluates *scores: A Python package for verifying and evaluating models and predictions with xarray* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Leeuwenburg, T., Loveday, N., Ebert, E. E., Cook, H., Khanarmuei, M., Taggart, R. J., Ramanathan, N., Carroll, M., Chong, S., Griffiths, A., & Sharples, J. (2024). *scores: A Python package for verifying and evaluating models and predictions with xarray*. The Journal of Open Source Software. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21105/joss.06889).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "leeuwenburg-2024-scores-python-package",
  "type": "article-journal",
  "title": "scores: A Python package for verifying and evaluating models and predictions with xarray",
  "author": [
    {
      "given": "Tennessee",
      "family": "Leeuwenburg"
    },
    {
      "given": "Nicholas",
      "family": "Loveday"
    },
    {
      "given": "Elizabeth E.",
      "family": "Ebert"
    },
    {
      "given": "Harrison",
      "family": "Cook"
    },
    {
      "given": "Mohammadreza",
      "family": "Khanarmuei"
    },
    {
      "given": "Robert J.",
      "family": "Taggart"
    },
    {
      "given": "Nikeeth",
      "family": "Ramanathan"
    },
    {
      "given": "Maree",
      "family": "Carroll"
    },
    {
      "given": "Stephanie",
      "family": "Chong"
    },
    {
      "given": "Aidan",
      "family": "Griffiths"
    },
    {
      "given": "John",
      "family": "Sharples"
    }
  ],
  "container-title": "The Journal of Open Source Software",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.21105/joss.06889",
  "DOI": "10.21105/joss.06889"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21105/joss.06889`, arXiv `2406.07817`, OpenAlex `W4399694268`). Inspected abstract and bibliographic scope (418 characters of registry abstract text; `34` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `249302` bytes, SHA-256 `3860c3d1bb4d171023bce4b7cdbadd61614712127a4c7bbd5e44eae9fc2bb58b`) and full registry metadata snapshot (SHA-256 `dd655f34146330f2bb0f9d4df7997c4e2b43341c74db8de217e50ed19456aff0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
