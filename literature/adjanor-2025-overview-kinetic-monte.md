---
title: "Overview of kinetic Monte Carlo methods used to simulate microstructural evolution of materials under irradiation"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "adjanor-2025-overview-kinetic-monte"
---
# Overview of kinetic Monte Carlo methods used to simulate microstructural evolution of materials under irradiation

This record registers and evaluates *Overview of kinetic Monte Carlo methods used to simulate microstructural evolution of materials under irradiation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Adjanor, G., Vasav, R., Jourdan, T., Domain, C., Mousseau, N., Rahman, M. M., & Athènes, M. (2025). *Overview of kinetic Monte Carlo methods used to simulate microstructural evolution of materials under irradiation*. EPJ Nuclear Sciences & Technologies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1051/epjn/2025064).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "adjanor-2025-overview-kinetic-monte",
  "type": "article-journal",
  "title": "Overview of kinetic Monte Carlo methods used to simulate microstructural evolution of materials under irradiation",
  "author": [
    {
      "given": "Gilles",
      "family": "Adjanor"
    },
    {
      "given": "Rohit",
      "family": "Vasav"
    },
    {
      "given": "Thomas",
      "family": "Jourdan"
    },
    {
      "given": "Christophe",
      "family": "Domain"
    },
    {
      "given": "Normand",
      "family": "Mousseau"
    },
    {
      "given": "Md Mijanur",
      "family": "Rahman"
    },
    {
      "given": "Manuel",
      "family": "Ath\u00e8nes"
    }
  ],
  "container-title": "EPJ Nuclear Sciences & Technologies",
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
  "URL": "https://doi.org/10.1051/epjn/2025064",
  "DOI": "10.1051/epjn/2025064"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1051/epjn/2025064`, OpenAlex `W4415362710`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `54efb280ee518ab120c267260a6ebf260ff0aa57474de1c3f6b8de68ab591286`) are staged outside version control under gitignored `literature/downloads/metadata/adjanor-2025-overview-kinetic-monte.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
