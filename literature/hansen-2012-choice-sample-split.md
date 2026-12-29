---
title: "Choice of Sample Split in Out-of-Sample Forecast Evaluation"
document_type: "reference-record"
status: "current"
version: "0.1.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "hansen-2012-choice-sample-split"
---
# Choice of Sample Split in Out-of-Sample Forecast Evaluation

This record registers and evaluates *Choice of Sample Split in Out-of-Sample Forecast Evaluation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hansen, P. R., & Timmermann, A. (2012). *Choice of Sample Split in Out-of-Sample Forecast Evaluation* (CREATES Research Paper 2012-43). Aarhus University. Retrieved December 7, 2026, from [primary source](https://repec.econ.au.dk/repec/creates/rp/12/rp12_43.pdf).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hansen-2012-choice-sample-split",
  "type": "report",
  "title": "Choice of Sample Split in Out-of-Sample Forecast Evaluation",
  "author": [
    {
      "given": "Peter Reinhard",
      "family": "Hansen"
    },
    {
      "given": "Allan",
      "family": "Timmermann"
    }
  ],
  "collection-title": "CREATES Research Paper",
  "number": "2012-43",
  "publisher": "Aarhus University",
  "genre": "Working paper",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://repec.econ.au.dk/repec/creates/rp/12/rp12_43.pdf"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W1526398682`). Inspected abstract and bibliographic scope (1164 characters of registry abstract text; `170` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `670675` bytes, SHA-256 `96fd747f20555416dcc236292110e0d024f85a389e15115644656c17d7066509`) and full registry metadata snapshot (SHA-256 `830796ce4d424a6e887df6f946cd67a9adc8e2d6903da3d890f2edf3662c9966`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `18/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
