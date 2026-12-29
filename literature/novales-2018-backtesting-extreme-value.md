---
title: "Backtesting extreme value theory models of expected shortfall"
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
reference_key: "novales-2018-backtesting-extreme-value"
---
# Backtesting extreme value theory models of expected shortfall

This record registers and evaluates *Backtesting extreme value theory models of expected shortfall* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Novales, A., & Garcia‐Jorcano, L. (2018). *Backtesting extreme value theory models of expected shortfall*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697688.2018.1535182).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "novales-2018-backtesting-extreme-value",
  "type": "article-journal",
  "title": "Backtesting extreme value theory models of expected shortfall",
  "author": [
    {
      "given": "Alfonso",
      "family": "Novales"
    },
    {
      "given": "Laura",
      "family": "Garcia\u2010Jorcano"
    }
  ],
  "container-title": "Quantitative Finance",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1080/14697688.2018.1535182",
  "DOI": "10.1080/14697688.2018.1535182"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697688.2018.1535182`, OpenAlex `W2751190034`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `37` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `eae5a1b1097cd3cf78cab28d0775d937b23dd52d68eede3c16625b2126db5c5a`) are staged outside version control under gitignored `literature/downloads/metadata/novales-2018-backtesting-extreme-value.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
