---
title: "Forward Starting Option Pricing under Double Fractional Stochastic Volatilities and Jumps"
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
reference_key: "zhang-2024-forward-starting-option"
---
# Forward Starting Option Pricing under Double Fractional Stochastic Volatilities and Jumps

This record registers and evaluates *Forward Starting Option Pricing under Double Fractional Stochastic Volatilities and Jumps* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, S., Xiao, H., & Yong, H. (2024). *Forward Starting Option Pricing under Double Fractional Stochastic Volatilities and Jumps*. Fractal and Fractional. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/fractalfract8050283).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2024-forward-starting-option",
  "type": "article-journal",
  "title": "Forward Starting Option Pricing under Double Fractional Stochastic Volatilities and Jumps",
  "author": [
    {
      "given": "Sumei",
      "family": "Zhang"
    },
    {
      "given": "Haiyang",
      "family": "Xiao"
    },
    {
      "given": "Hongquan",
      "family": "Yong"
    }
  ],
  "container-title": "Fractal and Fractional",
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
  "URL": "https://doi.org/10.3390/fractalfract8050283",
  "DOI": "10.3390/fractalfract8050283"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/fractalfract8050283`, OpenAlex `W4396732804`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f4200337aa958a52b8576491a225135094020b61da3bb4cc1b22effd862499ba`) are staged outside version control under gitignored `literature/downloads/metadata/zhang-2024-forward-starting-option.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
