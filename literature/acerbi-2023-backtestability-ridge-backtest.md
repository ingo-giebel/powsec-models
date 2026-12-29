---
title: "Backtestability and the ridge backtest"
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
reference_key: "acerbi-2023-backtestability-ridge-backtest"
---
# Backtestability and the ridge backtest

This record registers and evaluates *Backtestability and the ridge backtest* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Acerbi, C., & Székely, B. (2023). *Backtestability and the ridge backtest*. Frontiers of Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3934/fmf.2023019).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "acerbi-2023-backtestability-ridge-backtest",
  "type": "article-journal",
  "title": "Backtestability and the ridge backtest",
  "author": [
    {
      "given": "Carlo",
      "family": "Acerbi"
    },
    {
      "given": "Bal\u00e1zs",
      "family": "Sz\u00e9kely"
    }
  ],
  "container-title": "Frontiers of Mathematical Finance",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.3934/fmf.2023019",
  "DOI": "10.3934/fmf.2023019"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3934/fmf.2023019`, OpenAlex `W4387757079`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `7` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `09febcb886debc1e7bd5bf5e9bb5a2d6cb2330c0a0056545a483d3b99ed06a9d`) are staged outside version control under gitignored `literature/downloads/metadata/acerbi-2023-backtestability-ridge-backtest.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
