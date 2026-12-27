---
title: "Neural Network for Valuing Bitcoin Options Under Jump-Diffusion and Market Sentiment Model"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "pindza-2024-neural-network-valuing"
---
# Neural Network for Valuing Bitcoin Options Under Jump-Diffusion and Market Sentiment Model

This record registers and evaluates *Neural Network for Valuing Bitcoin Options Under Jump-Diffusion and Market Sentiment Model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pindza, E., Mba, J. C., Mwambi, S. M., & Umeorah, N. (2024). *Neural Network for Valuing Bitcoin Options Under Jump-Diffusion and Market Sentiment Model*. Computational Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10614-024-10792-1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pindza-2024-neural-network-valuing",
  "type": "article-journal",
  "title": "Neural Network for Valuing Bitcoin Options Under Jump-Diffusion and Market Sentiment Model",
  "author": [
    {
      "given": "Edson",
      "family": "Pindza"
    },
    {
      "given": "Jules Cl\u00e9ment",
      "family": "Mba"
    },
    {
      "given": "Sutene Mwambetania",
      "family": "Mwambi"
    },
    {
      "given": "Nneka",
      "family": "Umeorah"
    }
  ],
  "container-title": "Computational Economics",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1007/s10614-024-10792-1",
  "DOI": "10.1007/s10614-024-10792-1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10614-024-10792-1`, arXiv `2310.09622`, OpenAlex `W4404601627`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3548971` bytes, SHA-256 `778e37ced89879d81d33ab3ad066e2204357e4a9233d9d123b182a0cbc5766a1`) and full registry metadata snapshot (SHA-256 `d55cd13420bdadd306de71de306673baa58ba72b5cf619685074dea8d50d21d9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
