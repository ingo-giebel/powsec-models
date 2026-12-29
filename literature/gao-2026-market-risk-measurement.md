---
title: "Market Risk Measurement and Backtesting of Stock Portfolios (China A-Shares) Based on VaR and ES"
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
reference_key: "gao-2026-market-risk-measurement"
---
# Market Risk Measurement and Backtesting of Stock Portfolios (China A-Shares) Based on VaR and ES

This record registers and evaluates *Market Risk Measurement and Backtesting of Stock Portfolios (China A-Shares) Based on VaR and ES* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gao, Y. (2026). *Market Risk Measurement and Backtesting of Stock Portfolios (China A-Shares) Based on VaR and ES*. Advances in Economics Management and Political Sciences. Retrieved December 7, 2026, from [primary source](https://doi.org/10.54254/2754-1169/2026.35464).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gao-2026-market-risk-measurement",
  "type": "article-journal",
  "title": "Market Risk Measurement and Backtesting of Stock Portfolios (China A-Shares) Based on VaR and ES",
  "author": [
    {
      "given": "Yuhui",
      "family": "Gao"
    }
  ],
  "container-title": "Advances in Economics Management and Political Sciences",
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
  "URL": "https://doi.org/10.54254/2754-1169/2026.35464",
  "DOI": "10.54254/2754-1169/2026.35464"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.54254/2754-1169/2026.35464`, OpenAlex `W7203791544`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1118881` bytes, SHA-256 `2cdef2fdd54483e8be08a266a88098d1db0902bd2980bc8b13bb78278f4235bc`) and full registry metadata snapshot (SHA-256 `c69ab4b2f674249620b5cb1926e6163cce67a6970150ada5f23da420217e521f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
