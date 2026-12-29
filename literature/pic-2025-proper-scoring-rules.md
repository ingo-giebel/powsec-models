---
title: "Proper scoring rules for multivariate probabilistic forecasts based on aggregation and transformation"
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
reference_key: "pic-2025-proper-scoring-rules"
---
# Proper scoring rules for multivariate probabilistic forecasts based on aggregation and transformation

This record registers and evaluates *Proper scoring rules for multivariate probabilistic forecasts based on aggregation and transformation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pic, R., Dombry, C., Naveau, P., & Taillardat, M. (2025). *Proper scoring rules for multivariate probabilistic forecasts based on aggregation and transformation*. Advances in statistical climatology, meteorology and oceanography. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5194/ascmo-11-23-2025).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pic-2025-proper-scoring-rules",
  "type": "article-journal",
  "title": "Proper scoring rules for multivariate probabilistic forecasts based on aggregation and transformation",
  "author": [
    {
      "given": "Romain",
      "family": "Pic"
    },
    {
      "given": "Cl\u00e9ment",
      "family": "Dombry"
    },
    {
      "given": "Philippe",
      "family": "Naveau"
    },
    {
      "given": "Maxime",
      "family": "Taillardat"
    }
  ],
  "container-title": "Advances in statistical climatology, meteorology and oceanography",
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
  "URL": "https://doi.org/10.5194/ascmo-11-23-2025",
  "DOI": "10.5194/ascmo-11-23-2025"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5194/ascmo-11-23-2025`, arXiv `2407.00650`, OpenAlex `W4400193469`). Inspected abstract and bibliographic scope (1099 characters of registry abstract text; `36` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2103831` bytes, SHA-256 `383e4fd37ce33db9545d2efe4e334771c4a396a3b4bed79a0f29ff6af5c1c04f`) and full registry metadata snapshot (SHA-256 `13511c1ff64f86e5672938ddb2f5a57fa0420ef1a6553cf1e85be3ce81fde4d3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
