---
title: "Simulating Bitcoin price movements with the Bates model and Monte Carlo methods"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "staenly-2025-simulating-bitcoin-price"
---
# Simulating Bitcoin price movements with the Bates model and Monte Carlo methods

This record registers and evaluates *Simulating Bitcoin price movements with the Bates model and Monte Carlo methods* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Staenly, & Irsan, M. Y. T. (2025). *Simulating Bitcoin price movements with the Bates model and Monte Carlo methods*. Bulletin of Applied Mathematics and Mathematics Education. Retrieved December 7, 2026, from [primary source](https://doi.org/10.12928/bamme.v5i1.12815).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "staenly-2025-simulating-bitcoin-price",
  "type": "article-journal",
  "title": "Simulating Bitcoin price movements with the Bates model and Monte Carlo methods",
  "author": [
    {
      "literal": "Staenly"
    },
    {
      "given": "Maria Yus Trinity",
      "family": "Irsan"
    }
  ],
  "container-title": "Bulletin of Applied Mathematics and Mathematics Education",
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
  "URL": "https://doi.org/10.12928/bamme.v5i1.12815",
  "DOI": "10.12928/bamme.v5i1.12815"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.12928/bamme.v5i1.12815`, OpenAlex `W4410978292`). Inspected abstract and bibliographic scope (937 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8b781acab316a97856117c22016d1b13e812c88364c0f86925f35c690d974355`) are staged outside version control under gitignored `literature/downloads/metadata/staenly-2025-simulating-bitcoin-price.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
