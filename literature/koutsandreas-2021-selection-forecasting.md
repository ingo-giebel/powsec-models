---
title: "On the selection of forecasting accuracy measures"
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
reference_key: "koutsandreas-2021-selection-forecasting"
---
# On the selection of forecasting accuracy measures

This record registers and evaluates *On the selection of forecasting accuracy measures* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Koutsandreas, D., Spiliotis, E., Petropoulos, F., & Assimakopoulos, V. (2021). *On the selection of forecasting accuracy measures*. Journal of the Operational Research Society. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/01605682.2021.1892464).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "koutsandreas-2021-selection-forecasting",
  "type": "article-journal",
  "title": "On the selection of forecasting accuracy measures",
  "author": [
    {
      "given": "Diamantis",
      "family": "Koutsandreas"
    },
    {
      "given": "Evangelos",
      "family": "Spiliotis"
    },
    {
      "given": "Fotios",
      "family": "Petropoulos"
    },
    {
      "given": "Vassilios",
      "family": "Assimakopoulos"
    }
  ],
  "container-title": "Journal of the Operational Research Society",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1080/01605682.2021.1892464",
  "DOI": "10.1080/01605682.2021.1892464"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/01605682.2021.1892464`, OpenAlex `W3130453397`). Inspected abstract and bibliographic scope (1143 characters of registry abstract text; `201` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1733024` bytes, SHA-256 `c2284f713a50e41c355c6f0468bba152fcb3806ab2d701ff1212a5ef2f9f2822`) and full registry metadata snapshot (SHA-256 `10e82f9fb11ad93d3dd3afa9fdecaa7842f3281ee6cce2f2ac2f9ca483e701f6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
