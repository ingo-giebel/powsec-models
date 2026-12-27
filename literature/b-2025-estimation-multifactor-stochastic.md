---
title: "Estimation of multifactor stochastic volatility jump-diffusion models: A marginalized filter approach"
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
reference_key: "b-2025-estimation-multifactor-stochastic"
---
# Estimation of multifactor stochastic volatility jump-diffusion models: A marginalized filter approach

This record registers and evaluates *Estimation of multifactor stochastic volatility jump-diffusion models: A marginalized filter approach* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bégin, J., & Zafari, G. (2025). *Estimation of multifactor stochastic volatility jump-diffusion models: A marginalized filter approach*. Econometrics and Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ecosta.2025.03.002).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "b-2025-estimation-multifactor-stochastic",
  "type": "article-journal",
  "title": "Estimation of multifactor stochastic volatility jump-diffusion models: A marginalized filter approach",
  "author": [
    {
      "given": "Jean\u2010Fran\u00e7ois",
      "family": "B\u00e9gin"
    },
    {
      "given": "Golara",
      "family": "Zafari"
    }
  ],
  "container-title": "Econometrics and Statistics",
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
  "URL": "https://doi.org/10.1016/j.ecosta.2025.03.002",
  "DOI": "10.1016/j.ecosta.2025.03.002"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ecosta.2025.03.002`, OpenAlex `W4408520359`). Inspected abstract and bibliographic scope (772 characters of registry abstract text; `3` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `029dc1cfe7acde818213056a93af5716e0e1576bf9ea337c86cff75b044bfade`) are staged outside version control under gitignored `literature/downloads/metadata/b-2025-estimation-multifactor-stochastic.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
