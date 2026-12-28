---
title: "Optimal Block Time for AMM Liquidity Providers under Jump-Diffusion Prices"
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
reference_key: "bundi-2026-optimal-block-time"
---
# Optimal Block Time for AMM Liquidity Providers under Jump-Diffusion Prices

This record registers and evaluates *Optimal Block Time for AMM Liquidity Providers under Jump-Diffusion Prices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bundi, N. (2026). *Optimal Block Time for AMM Liquidity Providers under Jump-Diffusion Prices*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2608.30321).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bundi-2026-optimal-block-time",
  "type": "report",
  "title": "Optimal Block Time for AMM Liquidity Providers under Jump-Diffusion Prices",
  "author": [
    {
      "given": "Nils",
      "family": "Bundi"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2608.30321",
  "DOI": "10.48550/arxiv.2608.30321"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2608.30321`, arXiv `2608.30321`, OpenAlex `W7204928407`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `518480` bytes, SHA-256 `caced21e9971af775d1204680a0603fd2588de0fdc4a780102609acf18c1954a`) and full registry metadata snapshot (SHA-256 `206985c89d192efc648dbf13e2d3d30bd4614174a9c9e8ed7ebfaa4939ffa093`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `64/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
