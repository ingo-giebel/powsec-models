---
title: "Higher order elicitability and Osband’s principle"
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
reference_key: "fissler-2016-higher-order-elicitability"
---
# Higher order elicitability and Osband’s principle

This record registers and evaluates *Higher order elicitability and Osband’s principle* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fissler, T., & Ziegel, J. F. (2016). *Higher order elicitability and Osband’s principle*. The Annals of Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1214/16-aos1439).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fissler-2016-higher-order-elicitability",
  "type": "article-journal",
  "title": "Higher order elicitability and Osband\u2019s principle",
  "author": [
    {
      "given": "Tobias",
      "family": "Fissler"
    },
    {
      "given": "Johanna F.",
      "family": "Ziegel"
    }
  ],
  "container-title": "The Annals of Statistics",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1214/16-aos1439",
  "DOI": "10.1214/16-aos1439"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1214/16-aos1439`, arXiv `1503.08123`, OpenAlex `W3101267821`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `678` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `391305` bytes, SHA-256 `53901af9c620ac4cc0fbb1b8e65501cbf459edcb2b5bdc9b962ad5a1c6032ccb`) and full registry metadata snapshot (SHA-256 `8b35dd80212294f32f595dbd5d83dade536808e25b3bf7fd9a1bdd96facae0b1`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Specific anchor note: Fissler & Ziegel (2016) AoS joint elicitability and strictly consistent scoring of (VaR, ES). Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
