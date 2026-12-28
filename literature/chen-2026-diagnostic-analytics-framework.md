---
title: "A Diagnostic Analytics Framework for Evaluating Model Compatibility in Event-Driven Markets: Evidence from the S&P 500 and Bitcoin"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "chen-2026-diagnostic-analytics-framework"
---
# A Diagnostic Analytics Framework for Evaluating Model Compatibility in Event-Driven Markets: Evidence from the S&P 500 and Bitcoin

This record registers and evaluates *A Diagnostic Analytics Framework for Evaluating Model Compatibility in Event-Driven Markets: Evidence from the S&P 500 and Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, L. (2026). *A Diagnostic Analytics Framework for Evaluating Model Compatibility in Event-Driven Markets: Evidence from the S&P 500 and Bitcoin*. Research Square. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21203/rs.3.rs-9230633/v1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2026-diagnostic-analytics-framework",
  "type": "report",
  "title": "A Diagnostic Analytics Framework for Evaluating Model Compatibility in Event-Driven Markets: Evidence from the S&P 500 and Bitcoin",
  "author": [
    {
      "given": "Li-Yung",
      "family": "Chen"
    }
  ],
  "publisher": "Research Square",
  "genre": "Preprint",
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
  "URL": "https://doi.org/10.21203/rs.3.rs-9230633/v1",
  "DOI": "10.21203/rs.3.rs-9230633/v1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21203/rs.3.rs-9230633/v1`, OpenAlex `W7155381544`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1529943` bytes, SHA-256 `d4b4451e45137768acee2b104e3aca9b8f79565e14a610a294eabe2f361d0106`) and full registry metadata snapshot (SHA-256 `63610187d1c914fc5153545ac6b66e4f3da450aa32af68398b8043b790745057`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `62/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
