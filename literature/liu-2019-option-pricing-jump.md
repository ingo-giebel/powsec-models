---
title: "Option Pricing under the Jump Diffusion and Multifactor Stochastic Processes"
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
reference_key: "liu-2019-option-pricing-jump"
---
# Option Pricing under the Jump Diffusion and Multifactor Stochastic Processes

This record registers and evaluates *Option Pricing under the Jump Diffusion and Multifactor Stochastic Processes* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liu, S., Zhou, Y., Wu, Y., & Ge, X. (2019). *Option Pricing under the Jump Diffusion and Multifactor Stochastic Processes*. Journal of Function Spaces. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1155/2019/9754679).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liu-2019-option-pricing-jump",
  "type": "article-journal",
  "title": "Option Pricing under the Jump Diffusion and Multifactor Stochastic Processes",
  "author": [
    {
      "given": "Shican",
      "family": "Liu"
    },
    {
      "given": "Yanli",
      "family": "Zhou"
    },
    {
      "given": "Yonghong",
      "family": "Wu"
    },
    {
      "given": "Xiangyu",
      "family": "Ge"
    }
  ],
  "container-title": "Journal of Function Spaces",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1155/2019/9754679",
  "DOI": "10.1155/2019/9754679"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1155/2019/9754679`, OpenAlex `W2913272652`). Inspected abstract and bibliographic scope (1081 characters of registry abstract text; `9` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ea3e60461dbb9e32f95dbb7986ee4b42914570c34f52ae455ea4998a072d6463`) are staged outside version control under gitignored `literature/downloads/metadata/liu-2019-option-pricing-jump.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
