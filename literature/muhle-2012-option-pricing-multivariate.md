---
title: "Option Pricing in Multivariate Stochastic Volatility Models of OU Type"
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
reference_key: "muhle-2012-option-pricing-multivariate"
---
# Option Pricing in Multivariate Stochastic Volatility Models of OU Type

This record registers and evaluates *Option Pricing in Multivariate Stochastic Volatility Models of OU Type* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Muhle‐Karbe, J., Pfaffel, O., & Stelzer, R. (2012). *Option Pricing in Multivariate Stochastic Volatility Models of OU Type*. SIAM Journal on Financial Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/100803687).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "muhle-2012-option-pricing-multivariate",
  "type": "article-journal",
  "title": "Option Pricing in Multivariate Stochastic Volatility Models of OU Type",
  "author": [
    {
      "given": "Johannes",
      "family": "Muhle\u2010Karbe"
    },
    {
      "given": "Oliver",
      "family": "Pfaffel"
    },
    {
      "given": "Robert",
      "family": "Stelzer"
    }
  ],
  "container-title": "SIAM Journal on Financial Mathematics",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://doi.org/10.1137/100803687",
  "DOI": "10.1137/100803687"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/100803687`, arXiv `1001.3223`, OpenAlex `W1982030118`). Inspected abstract and bibliographic scope (951 characters of registry abstract text; `69` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `293767` bytes, SHA-256 `b476b54784d532227d2b037d9b2fe12650c47c3d518d7025ada295fd9b5e3164`) and full registry metadata snapshot (SHA-256 `b5cccdf04f1f9455749dc88af922e596fdad3ff761078bd3a6c76ccb37e1f95d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
