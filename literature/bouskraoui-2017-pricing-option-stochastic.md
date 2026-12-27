---
title: "PRICING OPTION UNDER STOCHASTIC VOLATILITY DOUBLE JUMP MODEL (SVJJ)"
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
reference_key: "bouskraoui-2017-pricing-option-stochastic"
---
# PRICING OPTION UNDER STOCHASTIC VOLATILITY DOUBLE JUMP MODEL (SVJJ)

This record registers and evaluates *PRICING OPTION UNDER STOCHASTIC VOLATILITY DOUBLE JUMP MODEL (SVJJ)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bouskraoui, M., & Arbai, A. (2017). *PRICING OPTION UNDER STOCHASTIC VOLATILITY DOUBLE JUMP MODEL (SVJJ)*. International Journal of Applied Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.12732/ijam.v30i2.2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bouskraoui-2017-pricing-option-stochastic",
  "type": "article-journal",
  "title": "PRICING OPTION UNDER STOCHASTIC VOLATILITY DOUBLE JUMP MODEL (SVJJ)",
  "author": [
    {
      "given": "Manal",
      "family": "Bouskraoui"
    },
    {
      "given": "Aziz",
      "family": "Arbai"
    }
  ],
  "container-title": "International Journal of Applied Mathematics",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.12732/ijam.v30i2.2",
  "DOI": "10.12732/ijam.v30i2.2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.12732/ijam.v30i2.2`, OpenAlex `W2606157049`). Inspected abstract and bibliographic scope (784 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `200468` bytes, SHA-256 `1e3e92af0b9369ca34249336765d6198b6cdd8a4ec8e1ff37fc07f9a8c0bb394`) and full registry metadata snapshot (SHA-256 `f88c07601ddf7707d427d500bde0dc6b14be34e3c3edc27ed0ba5cd31825f460`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
