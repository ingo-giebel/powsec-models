---
title: "Pricing green financial options under the mixed fractal Brownian motions with jump diffusion environment"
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
reference_key: "chen-2024-pricing-green-financial"
---
# Pricing green financial options under the mixed fractal Brownian motions with jump diffusion environment

This record registers and evaluates *Pricing green financial options under the mixed fractal Brownian motions with jump diffusion environment* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, K., & Chen, K. (2024). *Pricing green financial options under the mixed fractal Brownian motions with jump diffusion environment*. AIMS Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3934/math.20241044).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2024-pricing-green-financial",
  "type": "article-journal",
  "title": "Pricing green financial options under the mixed fractal Brownian motions with jump diffusion environment",
  "author": [
    {
      "given": "Kung\u2010Chi",
      "family": "Chen"
    },
    {
      "given": "Kuo\u2010Shing",
      "family": "Chen"
    }
  ],
  "container-title": "AIMS Mathematics",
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
  "URL": "https://doi.org/10.3934/math.20241044",
  "DOI": "10.3934/math.20241044"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3934/math.20241044`, OpenAlex `W4400323715`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1428521` bytes, SHA-256 `4043ab7e313b308d4cd6bacc10615161ad6057f75e80f041177295a2ba2e69d6`) and full registry metadata snapshot (SHA-256 `93549f5d8e90dae9fab24789723ecb2aea47f8bf2871ce916029f082cfc38442`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
