---
title: "Backtesting Expected Shortfall"
document_type: "reference-record"
status: "current"
version: "0.1.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "acerbi-2014-backtesting-expected-shortfall"
---
# Backtesting Expected Shortfall

This record registers and evaluates *Backtesting Expected Shortfall* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Acerbi, C., & Szekely, B. (2014). *Backtesting Expected Shortfall*. Risk Magazine. Retrieved December 7, 2026, from [primary source](https://openalex.org/W2292483766).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "acerbi-2014-backtesting-expected-shortfall",
  "type": "article-journal",
  "title": "Backtesting Expected Shortfall",
  "author": [
    {
      "given": "Carlo",
      "family": "Acerbi"
    },
    {
      "given": "Balazs",
      "family": "Szekely"
    }
  ],
  "container-title": "Risk Magazine",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://openalex.org/W2292483766"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W2292483766`). Inspected bibliographic registry record and project screening scope (no verbatim registry abstract returned by OpenAlex; `13` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). Authoritative bibliographic metadata provenance (SHA-256 `3ea865e0cd77861017dc2b56f66318bdea42503bbf2499a57ce5752225b0690d`) is staged outside version control under gitignored `literature/downloads/metadata/acerbi-2014-backtesting-expected-shortfall.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `14/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Specific anchor note: Acerbi and Szekely (2014) propose model-free Z-statistic backtests for Expected Shortfall tail severity that report higher statistical power than standard VaR exception-count tests. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
