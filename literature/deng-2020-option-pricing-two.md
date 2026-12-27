---
title: "Option Pricing under Two-Factor Stochastic Volatility Jump-Diffusion Model"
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
reference_key: "deng-2020-option-pricing-two"
---
# Option Pricing under Two-Factor Stochastic Volatility Jump-Diffusion Model

This record registers and evaluates *Option Pricing under Two-Factor Stochastic Volatility Jump-Diffusion Model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Deng, G. (2020). *Option Pricing under Two-Factor Stochastic Volatility Jump-Diffusion Model*. Complexity. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1155/2020/1960121).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "deng-2020-option-pricing-two",
  "type": "article-journal",
  "title": "Option Pricing under Two-Factor Stochastic Volatility Jump-Diffusion Model",
  "author": [
    {
      "given": "Guohe",
      "family": "Deng"
    }
  ],
  "container-title": "Complexity",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1155/2020/1960121",
  "DOI": "10.1155/2020/1960121"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1155/2020/1960121`, OpenAlex `W3082182286`). Inspected abstract and bibliographic scope (1174 characters of registry abstract text; `13` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `cbdc79ba0cd910c62393403405585c6a92c06a882a65a7794ccaf5982b6d2a73`) are staged outside version control under gitignored `literature/downloads/metadata/deng-2020-option-pricing-two.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
