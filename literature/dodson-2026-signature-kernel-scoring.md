---
title: "Signature Kernel Scoring Rule: A Spatio-Temporal Diagnostic for Probabilistic Weather Forecasting"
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
reference_key: "dodson-2026-signature-kernel-scoring"
---
# Signature Kernel Scoring Rule: A Spatio-Temporal Diagnostic for Probabilistic Weather Forecasting

This record registers and evaluates *Signature Kernel Scoring Rule: A Spatio-Temporal Diagnostic for Probabilistic Weather Forecasting* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dodson, A., & Dutta, R. (2026). *Signature Kernel Scoring Rule: A Spatio-Temporal Diagnostic for Probabilistic Weather Forecasting*. Transactions on machine learning research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2510.19110).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "dodson-2026-signature-kernel-scoring",
  "type": "article-journal",
  "title": "Signature Kernel Scoring Rule: A Spatio-Temporal Diagnostic for Probabilistic Weather Forecasting",
  "author": [
    {
      "given": "Archer",
      "family": "Dodson"
    },
    {
      "given": "Ritabrata",
      "family": "Dutta"
    }
  ],
  "container-title": "Transactions on machine learning research",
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
  "URL": "https://doi.org/10.48550/arxiv.2510.19110",
  "DOI": "10.48550/arxiv.2510.19110"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2510.19110`, arXiv `2510.19110`, OpenAlex `W7220922673`). Inspected abstract and bibliographic scope (1199 characters of registry abstract text; `4` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d82ab896ff092e02fcee5843f93618efa0d6623eb81d78739b50f4a17fa2409a`) are staged outside version control under gitignored `literature/downloads/metadata/dodson-2026-signature-kernel-scoring.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Peer-reviewed archival venue verified: Transactions on Machine Learning Research (TMLR); the registry DOI `10.48550/arxiv.2510.19110` identifies the open arXiv edition of the same peer-reviewed paper, so the `usable-verified` gate rests on the archival venue rather than on the preprint server.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
