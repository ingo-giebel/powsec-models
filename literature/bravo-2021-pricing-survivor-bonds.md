---
title: "Pricing Survivor Bonds with Affine-Jump Diffusion Stochastic Mortality Models"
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
reference_key: "bravo-2021-pricing-survivor-bonds"
---
# Pricing Survivor Bonds with Affine-Jump Diffusion Stochastic Mortality Models

This record registers and evaluates *Pricing Survivor Bonds with Affine-Jump Diffusion Stochastic Mortality Models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bravo, J. M. (2021). *Pricing Survivor Bonds with Affine-Jump Diffusion Stochastic Mortality Models*. International Conference on E-Commerce, E-Business and E-Government (ICEEG). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3466029.3466037).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bravo-2021-pricing-survivor-bonds",
  "type": "article-journal",
  "title": "Pricing Survivor Bonds with Affine-Jump Diffusion Stochastic Mortality Models",
  "author": [
    {
      "given": "Jorge Miguel",
      "family": "Bravo"
    }
  ],
  "container-title": "International Conference on E-Commerce, E-Business and E-Government (ICEEG)",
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
  "URL": "https://doi.org/10.1145/3466029.3466037",
  "DOI": "10.1145/3466029.3466037"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3466029.3466037`, OpenAlex `W3186051463`). Inspected abstract and bibliographic scope (1094 characters of registry abstract text; `18` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f1e68f87f946724fe23ae3903418e7dfd174b9eec0e380de8987cf3ca78db5eb`) are staged outside version control under gitignored `literature/downloads/metadata/bravo-2021-pricing-survivor-bonds.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
