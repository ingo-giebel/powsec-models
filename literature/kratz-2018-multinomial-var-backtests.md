---
title: "Multinomial VaR backtests: A simple implicit approach to backtesting expected shortfall"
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
reference_key: "kratz-2018-multinomial-var-backtests"
---
# Multinomial VaR backtests: A simple implicit approach to backtesting expected shortfall

This record registers and evaluates *Multinomial VaR backtests: A simple implicit approach to backtesting expected shortfall* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kratz, M. F., Lok, Y. H., & McNeil, A. J. (2018). *Multinomial VaR backtests: A simple implicit approach to backtesting expected shortfall*. Journal of Banking & Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jbankfin.2018.01.002).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kratz-2018-multinomial-var-backtests",
  "type": "article-journal",
  "title": "Multinomial VaR backtests: A simple implicit approach to backtesting expected shortfall",
  "author": [
    {
      "given": "Marie F.",
      "family": "Kratz"
    },
    {
      "given": "Yen H.",
      "family": "Lok"
    },
    {
      "given": "Alexander J.",
      "family": "McNeil"
    }
  ],
  "container-title": "Journal of Banking & Finance",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1016/j.jbankfin.2018.01.002",
  "DOI": "10.1016/j.jbankfin.2018.01.002"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jbankfin.2018.01.002`, arXiv `1611.04851`, OpenAlex `W2950028708`). Inspected registry bibliographic record, venue classification, and citation metadata (`133` recorded citations at verification). A verified local artifact (`application/pdf`, `517697` bytes, SHA-256 `be56d8df14ded9c3d5a2b7b2cd0f00600d6fe2aec2930ee27fac9debbcfa4e04`) and full registry metadata snapshot (SHA-256 `512a1e1fb858f2db960998d4417795acdbbe61abdfb7d4ce2bd3e894a9f053c4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `18/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
