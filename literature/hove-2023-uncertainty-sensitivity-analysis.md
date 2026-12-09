---
title: "Uncertainty and sensitivity analysis of building-stock energy models: sampling procedure, stock size and Sobol’ convergence"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "hove-2023-uncertainty-sensitivity-analysis"
---
# Uncertainty and sensitivity analysis of building-stock energy models: sampling procedure, stock size and Sobol’ convergence

This record registers and evaluates *Uncertainty and sensitivity analysis of building-stock energy models: sampling procedure, stock size and Sobol’ convergence* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hove, M. Y. C. V., Delghust, M., & Laverge, J. (2023). *Uncertainty and sensitivity analysis of building-stock energy models: sampling procedure, stock size and Sobol’ convergence*. Journal of Building Performance Simulation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/19401493.2023.2201816).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hove-2023-uncertainty-sensitivity-analysis",
  "type": "article-journal",
  "title": "Uncertainty and sensitivity analysis of building-stock energy models: sampling procedure, stock size and Sobol\u2019 convergence",
  "author": [
    {
      "given": "Matthias Yvan Chris Van",
      "family": "Hove"
    },
    {
      "given": "Marc",
      "family": "Delghust"
    },
    {
      "given": "Jelle",
      "family": "Laverge"
    }
  ],
  "container-title": "Journal of Building Performance Simulation",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1080/19401493.2023.2201816",
  "DOI": "10.1080/19401493.2023.2201816"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/19401493.2023.2201816`, OpenAlex `W4366825773`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `21` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2430255` bytes, SHA-256 `0bf2d251ae5c3ed2dd0c8ae134c625d1b4fec5a554ebbcb271cfdca1d37613c1`) and full registry metadata snapshot (SHA-256 `88ea4c94b01a788e1cb5d37713402f92b0b222b8938ed1942c64fbd371de6250`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
