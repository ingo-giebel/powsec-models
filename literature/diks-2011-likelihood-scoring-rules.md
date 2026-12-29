---
title: "Likelihood-based scoring rules for comparing density forecasts in tails"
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
reference_key: "diks-2011-likelihood-scoring-rules"
---
# Likelihood-based scoring rules for comparing density forecasts in tails

This record registers and evaluates *Likelihood-based scoring rules for comparing density forecasts in tails* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Diks, C. G. H., Panchenko, V., & van Dijk, D. J. C. (2011). *Likelihood-based scoring rules for comparing density forecasts in tails*. Journal of Econometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jeconom.2011.04.001).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "diks-2011-likelihood-scoring-rules",
  "type": "article-journal",
  "title": "Likelihood-based scoring rules for comparing density forecasts in tails",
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
  "container-title": "Journal of Econometrics",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://doi.org/10.1016/j.jeconom.2011.04.001",
  "DOI": "10.1016/j.jeconom.2011.04.001"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jeconom.2011.04.001`, OpenAlex `W2166572063`). Inspected registry bibliographic record, venue classification, and citation metadata (`187` recorded citations at verification). A verified local artifact (`application/pdf`, `563430` bytes, SHA-256 `784a675ea0fa8092760a18e5eb4d863b476252266b0fdc712a4d08b9a50ba9a3`) and full registry metadata snapshot (SHA-256 `1c9e7983d25f998039113103f318e65e089cbedc6297ed8cc32b47e1b80a06bb`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `18/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
