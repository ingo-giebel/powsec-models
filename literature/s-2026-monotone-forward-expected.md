---
title: "Monotone forward expected shortfall paths with joint conformal calibration"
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
reference_key: "s-2026-monotone-forward-expected"
---
# Monotone forward expected shortfall paths with joint conformal calibration

This record registers and evaluates *Monotone forward expected shortfall paths with joint conformal calibration* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sözen, Ç. (2026). *Monotone forward expected shortfall paths with joint conformal calibration*. AIMS Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3934/math.20261106).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "s-2026-monotone-forward-expected",
  "type": "article-journal",
  "title": "Monotone forward expected shortfall paths with joint conformal calibration",
  "author": [
    {
      "given": "\u00c7a\u011flar",
      "family": "S\u00f6zen"
    }
  ],
  "container-title": "AIMS Mathematics",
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
  "URL": "https://doi.org/10.3934/math.20261106",
  "DOI": "10.3934/math.20261106"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3934/math.20261106`, OpenAlex `W7204874072`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `839211` bytes, SHA-256 `e06cb174182d64e5ce2c31369ef6f7adc2060368232ccf9cca8ccc6416c73a18`) and full registry metadata snapshot (SHA-256 `7c663103ddb22cb68d100b38fe283bc034b0821006ec2e9eb9026455e1a11423`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
