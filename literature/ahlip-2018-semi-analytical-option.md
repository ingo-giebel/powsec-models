---
title: "Semi-Analytical Option Pricing Under Double Heston Jump-Diffusion Hybrid Model"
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
reference_key: "ahlip-2018-semi-analytical-option"
---
# Semi-Analytical Option Pricing Under Double Heston Jump-Diffusion Hybrid Model

This record registers and evaluates *Semi-Analytical Option Pricing Under Double Heston Jump-Diffusion Hybrid Model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ahlip, R., Park, L. A. F., & Prodan, A. (2018). *Semi-Analytical Option Pricing Under Double Heston Jump-Diffusion Hybrid Model*. Journal of Mathematical Sciences and Modeling. Retrieved December 7, 2026, from [primary source](https://doi.org/10.33187/jmsm.432019).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ahlip-2018-semi-analytical-option",
  "type": "article-journal",
  "title": "Semi-Analytical Option Pricing Under Double Heston Jump-Diffusion Hybrid Model",
  "author": [
    {
      "given": "Rehez",
      "family": "Ahlip"
    },
    {
      "given": "Laurence A. F.",
      "family": "Park"
    },
    {
      "given": "Ante",
      "family": "Prodan"
    }
  ],
  "container-title": "Journal of Mathematical Sciences and Modeling",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.33187/jmsm.432019",
  "DOI": "10.33187/jmsm.432019"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.33187/jmsm.432019`, OpenAlex `W2914625622`). Inspected abstract and bibliographic scope (970 characters of registry abstract text; `5` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ccbc6f6f91db87b3667e8e5b737727f1213b8f81f2134b8fc0388fb505769e45`) are staged outside version control under gitignored `literature/downloads/metadata/ahlip-2018-semi-analytical-option.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
