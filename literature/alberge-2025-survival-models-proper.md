---
title: "Survival Models: Proper Scoring Rule and Stochastic Optimization with Competing Risks"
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
reference_key: "alberge-2025-survival-models-proper"
---
# Survival Models: Proper Scoring Rule and Stochastic Optimization with Competing Risks

This record registers and evaluates *Survival Models: Proper Scoring Rule and Stochastic Optimization with Competing Risks* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alberge, J., Maladière, V., Grisel, O., Abécassis, J., & Varoquaux, G. P. (2025). *Survival Models: Proper Scoring Rule and Stochastic Optimization with Competing Risks*. International Conference on Artificial Intelligence and Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2410.16765).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alberge-2025-survival-models-proper",
  "type": "paper-conference",
  "title": "Survival Models: Proper Scoring Rule and Stochastic Optimization with Competing Risks",
  "author": [
    {
      "given": "Julie",
      "family": "Alberge"
    },
    {
      "given": "Vincent",
      "family": "Maladi\u00e8re"
    },
    {
      "given": "Olivier",
      "family": "Grisel"
    },
    {
      "given": "J.",
      "family": "Ab\u00e9cassis"
    },
    {
      "given": "Gael P.",
      "family": "Varoquaux"
    }
  ],
  "container-title": "International Conference on Artificial Intelligence and Statistics",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.48550/arxiv.2410.16765",
  "DOI": "10.48550/arxiv.2410.16765"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2410.16765`, arXiv `2410.16765`, OpenAlex `W4403571787`). Inspected abstract and bibliographic scope (1090 characters of registry abstract text; `14` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1270293` bytes, SHA-256 `a20d8071ccd6ba2aec2ce38f05dc0d706653fdac069cd9bf5e824a0539224311`) and full registry metadata snapshot (SHA-256 `a7e3abdd98b698b1b54b7f41ac892f36a8342c58b803e914c4dd6c58d96caeb3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Peer-reviewed archival venue verified: International Conference on Artificial Intelligence and Statistics (AISTATS 2025, Proceedings of Machine Learning Research); the registry DOI `10.48550/arxiv.2410.16765` identifies the open arXiv edition of the same peer-reviewed paper, so the `usable-verified` gate rests on the archival venue rather than on the preprint server. Preprint provenance: the earlier arXiv edition *Teaching Models To Survive: Proper Scoring Rule and Stochastic Optimization with Competing Risks* (2024, arXiv `2406.14085`) by the same authors was screened as a duplicate preprint edition and merged into this peer-reviewed record, so the corpus counts the work once.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
