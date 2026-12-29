---
title: "Scoring Rules for Continuous Probability Distributions"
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
reference_key: "matheson-1976-scoring-rules-continuous"
---
# Scoring Rules for Continuous Probability Distributions

This record registers and evaluates *Scoring Rules for Continuous Probability Distributions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Matheson, J. E., & Winkler, R. L. (1976). *Scoring Rules for Continuous Probability Distributions*. Management Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/mnsc.22.10.1087).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "matheson-1976-scoring-rules-continuous",
  "type": "article-journal",
  "title": "Scoring Rules for Continuous Probability Distributions",
  "author": [
    {
      "given": "James E.",
      "family": "Matheson"
    },
    {
      "given": "Robert L.",
      "family": "Winkler"
    }
  ],
  "container-title": "Management Science",
  "issued": {
    "date-parts": [
      [
        1976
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
  "URL": "https://doi.org/10.1287/mnsc.22.10.1087",
  "DOI": "10.1287/mnsc.22.10.1087"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/mnsc.22.10.1087`, OpenAlex `W1984113680`). Inspected abstract and bibliographic scope (633 characters of registry abstract text; `1353` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e19b69aeb84cbeb041a18b96116e7eb98b5bf20662e5700fbc0b812dccf25164`) are staged outside version control under gitignored `literature/downloads/metadata/matheson-1976-scoring-rules-continuous.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Specific anchor note: Matheson & Winkler (1976) strictly proper continuous probability distribution scoring rules (CRPS). Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
