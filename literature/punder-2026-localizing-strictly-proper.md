---
title: "Localizing Strictly Proper Scoring Rules"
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
reference_key: "punder-2026-localizing-strictly-proper"
---
# Localizing Strictly Proper Scoring Rules

This record registers and evaluates *Localizing Strictly Proper Scoring Rules* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

de Punder, R. F. A., Diks, C. G. H., Laeven, R. J. A., & van Dijk, D. J. C. (2026). *Localizing Strictly Proper Scoring Rules*. Journal of the American Statistical Association. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/01621459.2025.2576189).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "punder-2026-localizing-strictly-proper",
  "type": "article-journal",
  "title": "Localizing Strictly Proper Scoring Rules",
  "author": [
    {
      "given": "Ramon F. A.",
      "family": "de Punder"
    },
    {
      "given": "Cees G. H.",
      "family": "Diks"
    },
    {
      "given": "Roger J. A.",
      "family": "Laeven"
    },
    {
      "given": "Dick J. C.",
      "family": "van Dijk"
    }
  ],
  "container-title": "Journal of the American Statistical Association",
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
  "URL": "https://doi.org/10.1080/01621459.2025.2576189",
  "DOI": "10.1080/01621459.2025.2576189"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/01621459.2025.2576189`, OpenAlex `W4414756947`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `6` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `655de273d11370d516a5e0d2a05689e4fe2c8d56911367e622290b817dd7f958`) are staged outside version control under gitignored `literature/downloads/metadata/punder-2026-localizing-strictly-proper.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
