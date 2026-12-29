---
title: "Beyond Value-at-Risk: Expected Shortfall, Tail Dependence, and the Changing Architecture of Market Risk Measurement"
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
reference_key: "okonkwo-2026-beyond-value-risk"
---
# Beyond Value-at-Risk: Expected Shortfall, Tail Dependence, and the Changing Architecture of Market Risk Measurement

This record registers and evaluates *Beyond Value-at-Risk: Expected Shortfall, Tail Dependence, and the Changing Architecture of Market Risk Measurement* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Okonkwo, C., & Obi, N. (2026). *Beyond Value-at-Risk: Expected Shortfall, Tail Dependence, and the Changing Architecture of Market Risk Measurement*. Zenodo. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5281/zenodo.24020595).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "okonkwo-2026-beyond-value-risk",
  "type": "report",
  "title": "Beyond Value-at-Risk: Expected Shortfall, Tail Dependence, and the Changing Architecture of Market Risk Measurement",
  "author": [
    {
      "given": "Chidi",
      "family": "Okonkwo"
    },
    {
      "given": "Ngozi",
      "family": "Obi"
    }
  ],
  "publisher": "Zenodo",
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
  "URL": "https://doi.org/10.5281/zenodo.24020595",
  "DOI": "10.5281/zenodo.24020595"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5281/zenodo.24020595`, OpenAlex `W7225430819`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `672860` bytes, SHA-256 `205031aa920b1869fee795dd2e43688d6c02964b5b6d6ca799b6c0ab416aa451`) and full registry metadata snapshot (SHA-256 `55d5803fccd1db49ca785e68d333c45bee48092d52bbf4dc0125df5a883b106e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
