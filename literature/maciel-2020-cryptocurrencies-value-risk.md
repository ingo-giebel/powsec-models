---
title: "Cryptocurrencies value‐at‐risk and expected shortfall: Do regime‐switching volatility models improve forecasting?"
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
reference_key: "maciel-2020-cryptocurrencies-value-risk"
---
# Cryptocurrencies value‐at‐risk and expected shortfall: Do regime‐switching volatility models improve forecasting?

This record registers and evaluates *Cryptocurrencies value‐at‐risk and expected shortfall: Do regime‐switching volatility models improve forecasting?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Maciel, L. (2020). *Cryptocurrencies value‐at‐risk and expected shortfall: Do regime‐switching volatility models improve forecasting?*. International Journal of Finance & Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/ijfe.2043).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "maciel-2020-cryptocurrencies-value-risk",
  "type": "article-journal",
  "title": "Cryptocurrencies value\u2010at\u2010risk and expected shortfall: Do regime\u2010switching volatility models improve forecasting?",
  "author": [
    {
      "given": "Leandro",
      "family": "Maciel"
    }
  ],
  "container-title": "International Journal of Finance & Economics",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1002/ijfe.2043",
  "DOI": "10.1002/ijfe.2043"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/ijfe.2043`, OpenAlex `W3081449056`). Inspected abstract and bibliographic scope (1039 characters of registry abstract text; `88` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `fb57babbc3b1d832d481c7262a15e80f421f93a8c3d5456b946b613b0d044c77`) are staged outside version control under gitignored `literature/downloads/metadata/maciel-2020-cryptocurrencies-value-risk.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
