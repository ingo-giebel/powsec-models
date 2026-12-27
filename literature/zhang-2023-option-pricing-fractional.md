---
title: "Option Pricing with Fractional Stochastic Volatilities and Jumps"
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
reference_key: "zhang-2023-option-pricing-fractional"
---
# Option Pricing with Fractional Stochastic Volatilities and Jumps

This record registers and evaluates *Option Pricing with Fractional Stochastic Volatilities and Jumps* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, S., Yong, H., & Xiao, H. (2023). *Option Pricing with Fractional Stochastic Volatilities and Jumps*. Fractal and Fractional. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/fractalfract7090680).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2023-option-pricing-fractional",
  "type": "article-journal",
  "title": "Option Pricing with Fractional Stochastic Volatilities and Jumps",
  "author": [
    {
      "given": "Sumei",
      "family": "Zhang"
    },
    {
      "given": "Hongquan",
      "family": "Yong"
    },
    {
      "given": "Haiyang",
      "family": "Xiao"
    }
  ],
  "container-title": "Fractal and Fractional",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.3390/fractalfract7090680",
  "DOI": "10.3390/fractalfract7090680"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/fractalfract7090680`, OpenAlex `W4386620572`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `6` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8b0e3bc5117204a1481b6929e2bcab05e8e2265b12573e09fffd2c20e574ded7`) are staged outside version control under gitignored `literature/downloads/metadata/zhang-2023-option-pricing-fractional.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
