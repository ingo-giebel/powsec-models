---
title: "Comparative Backtesting of Value-at-Risk and Expected Shortfall Models Across the US, UK, and India (2005–2025)"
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
reference_key: "chawla-2025-comparative-backtesting-value"
---
# Comparative Backtesting of Value-at-Risk and Expected Shortfall Models Across the US, UK, and India (2005–2025)

This record registers and evaluates *Comparative Backtesting of Value-at-Risk and Expected Shortfall Models Across the US, UK, and India (2005–2025)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chawla, A. (2025). *Comparative Backtesting of Value-at-Risk and Expected Shortfall Models Across the US, UK, and India (2005–2025)*. International Journal of Innovative Science and Research Technology. Retrieved December 7, 2026, from [primary source](https://doi.org/10.38124/ijisrt/25aug1095).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chawla-2025-comparative-backtesting-value",
  "type": "article-journal",
  "title": "Comparative Backtesting of Value-at-Risk and Expected Shortfall Models Across the US, UK, and India (2005–2025)",
  "author": [
    {
      "given": "Attharva",
      "family": "Chawla"
    }
  ],
  "container-title": "International Journal of Innovative Science and Research Technology",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.38124/ijisrt/25aug1095",
  "DOI": "10.38124/ijisrt/25aug1095"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.38124/ijisrt/25aug1095`, OpenAlex `W4413872751`). Inspected abstract and bibliographic scope (1075 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `828017` bytes, SHA-256 `870a180ce96eb9bfaa88c5903fe78ce5e2b63e7210b2459d48a922b1bae076ca`) and full registry metadata snapshot (SHA-256 `b5ef18c4fbf36960f9ff1fb8b34b99eb76d469be27ed147805bc3103381be6ff`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
