---
title: "The evaluation of two vulnerable powered options under a general stochastic volatility jump diffusion model using a Laplace–Fourier transform"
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
reference_key: "wang-2026-evaluation-two-vulnerable"
---
# The evaluation of two vulnerable powered options under a general stochastic volatility jump diffusion model using a Laplace–Fourier transform

This record registers and evaluates *The evaluation of two vulnerable powered options under a general stochastic volatility jump diffusion model using a Laplace–Fourier transform* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wang, L., & Zhang, R. (2026). *The evaluation of two vulnerable powered options under a general stochastic volatility jump diffusion model using a Laplace–Fourier transform*. AIMS Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3934/math.2026786).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wang-2026-evaluation-two-vulnerable",
  "type": "article-journal",
  "title": "The evaluation of two vulnerable powered options under a general stochastic volatility jump diffusion model using a Laplace\u2013Fourier transform",
  "author": [
    {
      "given": "Libin",
      "family": "Wang"
    },
    {
      "given": "Ruonan",
      "family": "Zhang"
    }
  ],
  "container-title": "AIMS Mathematics",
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
  "URL": "https://doi.org/10.3934/math.2026786",
  "DOI": "10.3934/math.2026786"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3934/math.2026786`, OpenAlex `W7166867742`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `857794` bytes, SHA-256 `b63badfdf3a80abedb1792113d4208472da513a27d593c6afc7d06e1038fb9ff`) and full registry metadata snapshot (SHA-256 `db837394d867a0596dfcb4b3b73a3db8ba097eac279e491063ef9a089cf098f5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
