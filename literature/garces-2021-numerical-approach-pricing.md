---
title: "A numerical approach to pricing exchange options under stochastic volatility and jump-diffusion dynamics"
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
reference_key: "garces-2021-numerical-approach-pricing"
---
# A numerical approach to pricing exchange options under stochastic volatility and jump-diffusion dynamics

This record registers and evaluates *A numerical approach to pricing exchange options under stochastic volatility and jump-diffusion dynamics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Garces, L. P. D. M., & Cheang, G. H. L. (2021). *A numerical approach to pricing exchange options under stochastic volatility and jump-diffusion dynamics*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697688.2021.1926534).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "garces-2021-numerical-approach-pricing",
  "type": "article-journal",
  "title": "A numerical approach to pricing exchange options under stochastic volatility and jump-diffusion dynamics",
  "author": [
    {
      "given": "Len Patrick Dominic M.",
      "family": "Garces"
    },
    {
      "given": "Gerald H. L.",
      "family": "Cheang"
    }
  ],
  "container-title": "Quantitative Finance",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1080/14697688.2021.1926534",
  "DOI": "10.1080/14697688.2021.1926534"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697688.2021.1926534`, arXiv `2106.07362`, OpenAlex `W3167516163`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `11` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2537106` bytes, SHA-256 `4f5993bd37fcbff491634fd7960473ba7fc28f135e3b62d16950e3968bde0d25`) and full registry metadata snapshot (SHA-256 `6737058a836dc44f0de4de0b8dca30c955b90aa3bcea07fb0d0ee91ceaa226e2`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
