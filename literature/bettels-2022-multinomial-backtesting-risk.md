---
title: "Multinomial Backtesting of Distortion Risk Measures"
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
reference_key: "bettels-2022-multinomial-backtesting-risk"
---
# Multinomial Backtesting of Distortion Risk Measures

This record registers and evaluates *Multinomial Backtesting of Distortion Risk Measures* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bettels, S., Kim, S., & Weber, S. (2022). *Multinomial Backtesting of Distortion Risk Measures*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2201.06319).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bettels-2022-multinomial-backtesting-risk",
  "type": "report",
  "title": "Multinomial Backtesting of Distortion Risk Measures",
  "author": [
    {
      "given": "S\u00f6ren",
      "family": "Bettels"
    },
    {
      "given": "So-Jung",
      "family": "Kim"
    },
    {
      "given": "Stefan",
      "family": "Weber"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2201.06319",
  "DOI": "10.48550/arxiv.2201.06319"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2201.06319`, arXiv `2201.06319`, OpenAlex `W4221155489`). Inspected abstract and bibliographic scope (307 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1368744` bytes, SHA-256 `c35eea7dc8fbf5095d734f5287a58538fe29dbc97749c3a4c7e372fb2158f4b4`) and full registry metadata snapshot (SHA-256 `336a8f466645b40e0db3b957d86489377639dad3c974b78f2d8acde892adaba5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `62/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
