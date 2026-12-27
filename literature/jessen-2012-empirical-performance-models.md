---
title: "Empirical performance of models for barrier option valuation"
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
reference_key: "jessen-2012-empirical-performance-models"
---
# Empirical performance of models for barrier option valuation

This record registers and evaluates *Empirical performance of models for barrier option valuation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jessen, C., & Poulsen, R. (2012). *Empirical performance of models for barrier option valuation*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697688.2012.723820).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jessen-2012-empirical-performance-models",
  "type": "article-journal",
  "title": "Empirical performance of models for barrier option valuation",
  "author": [
    {
      "given": "Cathrine",
      "family": "Jessen"
    },
    {
      "given": "Rolf",
      "family": "Poulsen"
    }
  ],
  "container-title": "Quantitative Finance",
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
  "URL": "https://doi.org/10.1080/14697688.2012.723820",
  "DOI": "10.1080/14697688.2012.723820"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697688.2012.723820`, OpenAlex `W2048384967`). Inspected abstract and bibliographic scope (1193 characters of registry abstract text; `17` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `9533b0801d571de4709219dd5dfc4cddf7132a4b728b2542f5f518110d8b51fc`) are staged outside version control under gitignored `literature/downloads/metadata/jessen-2012-empirical-performance-models.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
