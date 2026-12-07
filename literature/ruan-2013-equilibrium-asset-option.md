---
title: "Equilibrium Asset and Option Pricing under Jump-Diffusion Model with Stochastic Volatility"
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
reference_key: "ruan-2013-equilibrium-asset-option"
---
# Equilibrium Asset and Option Pricing under Jump-Diffusion Model with Stochastic Volatility

This record registers and evaluates *Equilibrium Asset and Option Pricing under Jump-Diffusion Model with Stochastic Volatility* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ruan, X., Zhu, W., Li, S., & Huang, J. (2013). *Equilibrium Asset and Option Pricing under Jump-Diffusion Model with Stochastic Volatility*. Abstract and Applied Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1155/2013/780542).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ruan-2013-equilibrium-asset-option",
  "type": "article-journal",
  "title": "Equilibrium Asset and Option Pricing under Jump-Diffusion Model with Stochastic Volatility",
  "author": [
    {
      "given": "Xinfeng",
      "family": "Ruan"
    },
    {
      "given": "Wenli",
      "family": "Zhu"
    },
    {
      "given": "Shuang",
      "family": "Li"
    },
    {
      "given": "Jiexiang",
      "family": "Huang"
    }
  ],
  "container-title": "Abstract and Applied Analysis",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1155/2013/780542",
  "DOI": "10.1155/2013/780542"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1155/2013/780542`, OpenAlex `W1965173794`). Inspected abstract and bibliographic scope (554 characters of registry abstract text; `3` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3de51dbff2498d8383e203126a53f0f755cf5a642fd6f6a8bf850506502dac74`) are staged outside version control under gitignored `literature/downloads/metadata/ruan-2013-equilibrium-asset-option.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
