---
title: "Analytic estimation of parameters of stochastic volatility diffusion models with exponential-affine characteristic function for currency option pricing"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "ab-2025-analytic-estimation-parameters"
---
# Analytic estimation of parameters of stochastic volatility diffusion models with exponential-affine characteristic function for currency option pricing

This record registers and evaluates *Analytic estimation of parameters of stochastic volatility diffusion models with exponential-affine characteristic function for currency option pricing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Łabędzki, M. (2025). *Analytic estimation of parameters of stochastic volatility diffusion models with exponential-affine characteristic function for currency option pricing*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2507.11868).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ab-2025-analytic-estimation-parameters",
  "type": "report",
  "title": "Analytic estimation of parameters of stochastic volatility diffusion models with exponential-affine characteristic function for currency option pricing",
  "author": [
    {
      "given": "Miko\u0142aj",
      "family": "\u0141ab\u0119dzki"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2507.11868",
  "DOI": "10.48550/arxiv.2507.11868"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2507.11868`, arXiv `2507.11868`, OpenAlex `W4415140816`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2583284` bytes, SHA-256 `4813d61f7ec147a84a0482028fc6a15a399cc06434de42a28c13665a569c0c97`) and full registry metadata snapshot (SHA-256 `66f09d999dbdd78a8dd9a0e3c6f2e8bcce910af79df3353d537ae762e0db0865`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
