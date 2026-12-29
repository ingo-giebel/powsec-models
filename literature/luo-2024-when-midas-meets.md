---
title: "When MIDAS Meets LASSO: The Power of Low-Frequency Variables in Forecasting Value-at-Risk and Expected Shortfall"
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
reference_key: "luo-2024-when-midas-meets"
---
# When MIDAS Meets LASSO: The Power of Low-Frequency Variables in Forecasting Value-at-Risk and Expected Shortfall

This record registers and evaluates *When MIDAS Meets LASSO: The Power of Low-Frequency Variables in Forecasting Value-at-Risk and Expected Shortfall* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Luo, Y., Xue, X., & Izzeldin, M. (2024). *When MIDAS Meets LASSO: The Power of Low-Frequency Variables in Forecasting Value-at-Risk and Expected Shortfall*. Journal of Financial Econometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/jjfinec/nbae016).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "luo-2024-when-midas-meets",
  "type": "article-journal",
  "title": "When MIDAS Meets LASSO: The Power of Low-Frequency Variables in Forecasting Value-at-Risk and Expected Shortfall",
  "author": [
    {
      "given": "Yi",
      "family": "Luo"
    },
    {
      "given": "Xiaohan",
      "family": "Xue"
    },
    {
      "given": "Marwan",
      "family": "Izzeldin"
    }
  ],
  "container-title": "Journal of Financial Econometrics",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1093/jjfinec/nbae016",
  "DOI": "10.1093/jjfinec/nbae016"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/jjfinec/nbae016`, OpenAlex `W4401976545`). Inspected abstract and bibliographic scope (688 characters of registry abstract text; `10` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3692731` bytes, SHA-256 `429384063977eb712ff6d00214d2447b3b5eb1767ebc1a368110de05f24e2cc3`) and full registry metadata snapshot (SHA-256 `698254453ad37bdc2a567c94716130c01c8c8d38f6819792a3df063793313ac3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
