---
title: "Out-of-sample comparison of copula specifications in multivariate density forecasts"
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
reference_key: "diks-2010-out-sample-comparison"
---
# Out-of-sample comparison of copula specifications in multivariate density forecasts

This record registers and evaluates *Out-of-sample comparison of copula specifications in multivariate density forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Diks, C. G. H., Panchenko, V., & van Dijk, D. J. C. (2010). *Out-of-sample comparison of copula specifications in multivariate density forecasts*. Journal of Economic Dynamics and Control. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jedc.2010.06.021).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "diks-2010-out-sample-comparison",
  "type": "article-journal",
  "title": "Out-of-sample comparison of copula specifications in multivariate density forecasts",
  "author": [
    {
      "given": "Cees G. H.",
      "family": "Diks"
    },
    {
      "given": "Valentyn",
      "family": "Panchenko"
    },
    {
      "given": "Dick J. C.",
      "family": "van Dijk"
    }
  ],
  "container-title": "Journal of Economic Dynamics and Control",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.1016/j.jedc.2010.06.021",
  "DOI": "10.1016/j.jedc.2010.06.021"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jedc.2010.06.021`, OpenAlex `W2132874634`). Inspected registry bibliographic record, venue classification, and citation metadata (`66` recorded citations at verification). A verified local artifact (`application/pdf`, `433065` bytes, SHA-256 `ec79e0f98fbc94a16419db729e1be2b14c9f1e74ba7c3e30b8e6e804cb2b43f5`) and full registry metadata snapshot (SHA-256 `e8818e305b70af124d1e3ac0e44d1a404c5b6024d0db90fec401f9ed91b073ee`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
