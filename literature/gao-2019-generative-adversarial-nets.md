---
title: "Generative Adversarial Nets for Robust Scatter Estimation: A Proper Scoring Rule Perspective"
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
reference_key: "gao-2019-generative-adversarial-nets"
---
# Generative Adversarial Nets for Robust Scatter Estimation: A Proper Scoring Rule Perspective

This record registers and evaluates *Generative Adversarial Nets for Robust Scatter Estimation: A Proper Scoring Rule Perspective* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gao, C., Yao, Y., & Zhu, W. (2019). *Generative Adversarial Nets for Robust Scatter Estimation: A Proper Scoring Rule Perspective*. Journal of Machine Learning Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1903.01944).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gao-2019-generative-adversarial-nets",
  "type": "article-journal",
  "title": "Generative Adversarial Nets for Robust Scatter Estimation: A Proper Scoring Rule Perspective",
  "author": [
    {
      "given": "Chao",
      "family": "Gao"
    },
    {
      "given": "Yuan",
      "family": "Yao"
    },
    {
      "given": "Weizhi",
      "family": "Zhu"
    }
  ],
  "container-title": "Journal of Machine Learning Research",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.48550/arxiv.1903.01944",
  "DOI": "10.48550/arxiv.1903.01944"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1903.01944`, arXiv `1903.01944`, OpenAlex `W3085860822`). Inspected abstract and bibliographic scope (994 characters of registry abstract text; `27` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1388843` bytes, SHA-256 `265348035a8439d05ba1f837be30f0ee5142b525f695dac86a8c4f9be508b6cf`) and full registry metadata snapshot (SHA-256 `507a70b933ad01fb77b600add1f04cd796375082bc04e5d1f665519c07868d35`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Peer-reviewed archival venue verified: Journal of Machine Learning Research (JMLR); the registry DOI `10.48550/arxiv.1903.01944` identifies the open arXiv edition of the same peer-reviewed paper, so the `usable-verified` gate rests on the archival venue rather than on the preprint server.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
