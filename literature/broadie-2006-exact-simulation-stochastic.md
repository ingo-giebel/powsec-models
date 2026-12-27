---
title: "Exact Simulation of Stochastic Volatility and Other Affine Jump Diffusion Processes"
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
reference_key: "broadie-2006-exact-simulation-stochastic"
---
# Exact Simulation of Stochastic Volatility and Other Affine Jump Diffusion Processes

This record registers and evaluates *Exact Simulation of Stochastic Volatility and Other Affine Jump Diffusion Processes* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Broadie, M. N., & Kaya, Ö. (2006). *Exact Simulation of Stochastic Volatility and Other Affine Jump Diffusion Processes*. Operations Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/opre.1050.0247).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "broadie-2006-exact-simulation-stochastic",
  "type": "article-journal",
  "title": "Exact Simulation of Stochastic Volatility and Other Affine Jump Diffusion Processes",
  "author": [
    {
      "given": "Mark N.",
      "family": "Broadie"
    },
    {
      "given": "\u00d6zg\u00fcr",
      "family": "Kaya"
    }
  ],
  "container-title": "Operations Research",
  "issued": {
    "date-parts": [
      [
        2006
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
  "URL": "https://doi.org/10.1287/opre.1050.0247",
  "DOI": "10.1287/opre.1050.0247"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/opre.1050.0247`, OpenAlex `W2106198262`). Inspected abstract and bibliographic scope (1119 characters of registry abstract text; `610` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8ccd89ef523b10d9c92abc64ae42a44391a63bfb7828ff3c3eb67360818fe437`) are staged outside version control under gitignored `literature/downloads/metadata/broadie-2006-exact-simulation-stochastic.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Broadie & Kaya (2006) exact endpoint simulation vs. intra-step extremum distinction. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
