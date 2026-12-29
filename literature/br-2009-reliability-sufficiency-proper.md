---
title: "Reliability, sufficiency, and the decomposition of proper scores"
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
reference_key: "br-2009-reliability-sufficiency-proper"
---
# Reliability, sufficiency, and the decomposition of proper scores

This record registers and evaluates *Reliability, sufficiency, and the decomposition of proper scores* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bröcker, J. (2009). *Reliability, sufficiency, and the decomposition of proper scores*. Quarterly Journal of the Royal Meteorological Society. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/qj.456).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "br-2009-reliability-sufficiency-proper",
  "type": "article-journal",
  "title": "Reliability, sufficiency, and the decomposition of proper scores",
  "author": [
    {
      "given": "Jochen",
      "family": "Br\u00f6cker"
    }
  ],
  "container-title": "Quarterly Journal of the Royal Meteorological Society",
  "issued": {
    "date-parts": [
      [
        2009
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
  "URL": "https://doi.org/10.1002/qj.456",
  "DOI": "10.1002/qj.456"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/qj.456`, arXiv `0806.0813`, OpenAlex `W2167226181`). Inspected abstract and bibliographic scope (1166 characters of registry abstract text; `293` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `206214` bytes, SHA-256 `a7e25e53c5192e432fac3d27613803256975bca9b2ec271e29e985ba4e887e0e`) and full registry metadata snapshot (SHA-256 `dbac8ca4bea77561701b6cb010e661afa1bfc52a3ac3f573e5c68f4ec5c378cc`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
