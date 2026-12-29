---
title: "Backtesting Value-at-Risk and Expected Shortfall in the Presence of Estimation Error"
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
reference_key: "barendse-2021-backtesting-value-risk"
---
# Backtesting Value-at-Risk and Expected Shortfall in the Presence of Estimation Error

This record registers and evaluates *Backtesting Value-at-Risk and Expected Shortfall in the Presence of Estimation Error* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Barendse, S., Kole, E., & van Dijk, D. J. C. (2021). *Backtesting Value-at-Risk and Expected Shortfall in the Presence of Estimation Error*. Journal of Financial Econometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/jjfinec/nbab008).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "barendse-2021-backtesting-value-risk",
  "type": "article-journal",
  "title": "Backtesting Value-at-Risk and Expected Shortfall in the Presence of Estimation Error",
  "author": [
    {
      "given": "Sander",
      "family": "Barendse"
    },
    {
      "given": "Erik",
      "family": "Kole"
    },
    {
      "given": "Dick J. C.",
      "family": "van Dijk"
    }
  ],
  "container-title": "Journal of Financial Econometrics",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1093/jjfinec/nbab008",
  "DOI": "10.1093/jjfinec/nbab008"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/jjfinec/nbab008`, OpenAlex `W3121180509`). Inspected abstract and bibliographic scope (1190 characters of registry abstract text; `39` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `fe9968cd925c2350a74e191358c8b43aa20638e9502237f9960aa8a1c9e067cd`) are staged outside version control under gitignored `literature/downloads/metadata/barendse-2021-backtesting-value-risk.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
