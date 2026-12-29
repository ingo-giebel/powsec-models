---
title: "Modeling volatility of cryptocurrencies using Markov-Switching GARCH models"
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
reference_key: "caporale-2018-modeling-volatility-markov"
---
# Modeling volatility of cryptocurrencies using Markov-Switching GARCH models

This record registers and evaluates *Modeling volatility of cryptocurrencies using Markov-Switching GARCH models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Caporale, G. M., & Zekokh, T. (2018). *Modeling volatility of cryptocurrencies using Markov-Switching GARCH models*. Research in International Business and Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ribaf.2018.12.009).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "caporale-2018-modeling-volatility-markov",
  "type": "article-journal",
  "title": "Modeling volatility of cryptocurrencies using Markov-Switching GARCH models",
  "author": [
    {
      "given": "Guglielmo Maria",
      "family": "Caporale"
    },
    {
      "given": "Timur",
      "family": "Zekokh"
    }
  ],
  "container-title": "Research in International Business and Finance",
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
  "URL": "https://doi.org/10.1016/j.ribaf.2018.12.009",
  "DOI": "10.1016/j.ribaf.2018.12.009"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ribaf.2018.12.009`, OpenAlex `W2886561026`). Inspected abstract and bibliographic scope (964 characters of registry abstract text; `273` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `15a79dc103d04cd54ae2d0b119a7085a4a851e58e69e572aabb876c6640df44c`) are staged outside version control under gitignored `literature/downloads/metadata/caporale-2018-modeling-volatility-markov.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
