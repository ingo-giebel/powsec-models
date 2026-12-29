---
title: "Evaluating probabilistic forecasts of extremes using continuous ranked probability score distributions"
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
reference_key: "taillardat-2022-evaluating-probabilistic"
---
# Evaluating probabilistic forecasts of extremes using continuous ranked probability score distributions

This record registers and evaluates *Evaluating probabilistic forecasts of extremes using continuous ranked probability score distributions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Taillardat, M., Fougères, A.-L., Naveau, P., & de Fondeville, R. (2022). *Evaluating probabilistic forecasts of extremes using continuous ranked probability score distributions*. International Journal of Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ijforecast.2022.07.003).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "taillardat-2022-evaluating-probabilistic",
  "type": "article-journal",
  "title": "Evaluating probabilistic forecasts of extremes using continuous ranked probability score distributions",
  "author": [
    {
      "given": "Maxime",
      "family": "Taillardat"
    },
    {
      "given": "Anne\u2010Laure",
      "family": "Foug\u00e8res"
    },
    {
      "given": "Philippe",
      "family": "Naveau"
    },
    {
      "given": "Rapha\u00ebl",
      "family": "de Fondeville"
    }
  ],
  "container-title": "International Journal of Forecasting",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1016/j.ijforecast.2022.07.003",
  "DOI": "10.1016/j.ijforecast.2022.07.003"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ijforecast.2022.07.003`, arXiv `1905.04022`, OpenAlex `W4292541652`). Inspected abstract and bibliographic scope (1119 characters of registry abstract text; `57` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `bebf6d1e324a0f854ce2a6495bd6afd352f45a24c38ce770e28c7d151a41e24a`) are staged outside version control under gitignored `literature/downloads/metadata/taillardat-2022-evaluating-probabilistic.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
