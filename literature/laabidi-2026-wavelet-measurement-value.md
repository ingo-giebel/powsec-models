---
title: "Wavelet-Based Measurement of Value-at-Risk and Expected Shortfall in Emerging Financial Markets"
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
reference_key: "laabidi-2026-wavelet-measurement-value"
---
# Wavelet-Based Measurement of Value-at-Risk and Expected Shortfall in Emerging Financial Markets

This record registers and evaluates *Wavelet-Based Measurement of Value-at-Risk and Expected Shortfall in Emerging Financial Markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Laabidi, K., & El Aallaoui, M. (2026). *Wavelet-Based Measurement of Value-at-Risk and Expected Shortfall in Emerging Financial Markets*. Financial Markets Institutions and Risks. Retrieved December 7, 2026, from [primary source](https://doi.org/10.61093/fmir.10(3).196-215.2026).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "laabidi-2026-wavelet-measurement-value",
  "type": "article-journal",
  "title": "Wavelet-Based Measurement of Value-at-Risk and Expected Shortfall in Emerging Financial Markets",
  "author": [
    {
      "given": "Khalid",
      "family": "Laabidi"
    },
    {
      "given": "Mohamed",
      "family": "El Aallaoui"
    }
  ],
  "container-title": "Financial Markets Institutions and Risks",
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
  "URL": "https://doi.org/10.61093/fmir.10(3).196-215.2026",
  "DOI": "10.61093/fmir.10(3).196-215.2026"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.61093/fmir.10(3).196-215.2026`, OpenAlex `W7214622501`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1352971` bytes, SHA-256 `df27913158fc5a205adae95aabf9ada06953c37c2238252a9ab6749d42e5602c`) and full registry metadata snapshot (SHA-256 `426a75cd514aa960f5df99bfb0923ba58dc340a9eb7262129a2a0e92e640ca2c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
