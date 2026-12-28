---
title: "Calibration and option pricing with stochastic volatility and double exponential jumps"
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
reference_key: "agazzotti-2025-calibration-option-pricing"
---
# Calibration and option pricing with stochastic volatility and double exponential jumps

This record registers and evaluates *Calibration and option pricing with stochastic volatility and double exponential jumps* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Agazzotti, G., Aguilar, J.-P., Aglieri Rinella, C., & Kirkby, J. (2025). *Calibration and option pricing with stochastic volatility and double exponential jumps*. Journal of Computational and Applied Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.cam.2025.116563).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "agazzotti-2025-calibration-option-pricing",
  "type": "article-journal",
  "title": "Calibration and option pricing with stochastic volatility and double exponential jumps",
  "author": [
    {
      "given": "Gaetano",
      "family": "Agazzotti"
    },
    {
      "given": "Jean-Philippe",
      "family": "Aguilar"
    },
    {
      "given": "Claudio",
      "family": "Aglieri Rinella"
    },
    {
      "given": "Justin",
      "family": "Kirkby"
    }
  ],
  "container-title": "Journal of Computational and Applied Mathematics",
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
  "URL": "https://doi.org/10.1016/j.cam.2025.116563",
  "DOI": "10.1016/j.cam.2025.116563"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.cam.2025.116563`, arXiv `2502.13824`, OpenAlex `W4407800551`). Inspected registry bibliographic record, venue classification, and citation metadata (`8` recorded citations at verification). A verified local artifact (`application/pdf`, `8674436` bytes, SHA-256 `e21ed14eced613edd3ccf8a8f097b0f4a1b886aa37380b92eb297b53c3755257`) and full registry metadata snapshot (SHA-256 `30c71cf51085142ca75a78dfd2d074feae072e4ad46d7a7cbd27232c95240b51`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
