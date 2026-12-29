---
title: "Techniques for Verifying the Accuracy of Risk Measurement Models"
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
reference_key: "kupiec-1995-techniques-verifying-accuracy"
---
# Techniques for Verifying the Accuracy of Risk Measurement Models

This record registers and evaluates *Techniques for Verifying the Accuracy of Risk Measurement Models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kupiec, P. H. (1995). *Techniques for Verifying the Accuracy of Risk Measurement Models*. The Journal of Derivatives. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3905/jod.1995.407942).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kupiec-1995-techniques-verifying-accuracy",
  "type": "article-journal",
  "title": "Techniques for Verifying the Accuracy of Risk Measurement Models",
  "author": [
    {
      "given": "Paul Henry",
      "family": "Kupiec"
    }
  ],
  "container-title": "The Journal of Derivatives",
  "issued": {
    "date-parts": [
      [
        1995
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
  "URL": "https://doi.org/10.3905/jod.1995.407942",
  "DOI": "10.3905/jod.1995.407942"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3905/jod.1995.407942`, OpenAlex `W2100406142`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3274` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `b0f54343fa934241a7b8cec5886f60e6e2df60b8613bd4e0d79dd202b60f335a`) are staged outside version control under gitignored `literature/downloads/metadata/kupiec-1995-techniques-verifying-accuracy.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Specific anchor note: Kupiec (1995) derives the likelihood-ratio unconditional coverage backtest for tail-risk VaR exception counts and demonstrates its low finite-sample statistical power on rare tail events. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
