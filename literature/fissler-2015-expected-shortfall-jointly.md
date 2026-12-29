---
title: "Expected Shortfall is jointly elicitable with Value at Risk - Implications for backtesting"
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
reference_key: "fissler-2015-expected-shortfall-jointly"
---
# Expected Shortfall is jointly elicitable with Value at Risk - Implications for backtesting

This record registers and evaluates *Expected Shortfall is jointly elicitable with Value at Risk - Implications for backtesting* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fissler, T., Ziegel, J. F., & Gneiting, T. (2015). *Expected Shortfall is jointly elicitable with Value at Risk - Implications for backtesting*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1507.00244).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fissler-2015-expected-shortfall-jointly",
  "type": "report",
  "title": "Expected Shortfall is jointly elicitable with Value at Risk - Implications for backtesting",
  "author": [
    {
      "given": "Tobias",
      "family": "Fissler"
    },
    {
      "given": "Johanna F.",
      "family": "Ziegel"
    },
    {
      "given": "Tilmann",
      "family": "Gneiting"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.48550/arxiv.1507.00244",
  "DOI": "10.48550/arxiv.1507.00244"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1507.00244`, arXiv `1507.00244`, OpenAlex `W1865176962`). Inspected abstract and bibliographic scope (330 characters of registry abstract text; `188` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `117508` bytes, SHA-256 `50f6f860939883b6078c516d4e5f03119b61ccca603aad1905863ba7f5b51d95`) and full registry metadata snapshot (SHA-256 `92b6c003c3ab343fddc87209314e674aae3c05df43ef9b2ae5f23891ae56bd88`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `15/25`, coupled-model relevance `19/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
