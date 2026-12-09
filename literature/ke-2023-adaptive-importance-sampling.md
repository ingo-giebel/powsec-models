---
title: "Adaptive Importance Sampling and Quasi-Monte Carlo Methods for 6G URLLC Systems"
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
reference_key: "ke-2023-adaptive-importance-sampling"
---
# Adaptive Importance Sampling and Quasi-Monte Carlo Methods for 6G URLLC Systems

This record registers and evaluates *Adaptive Importance Sampling and Quasi-Monte Carlo Methods for 6G URLLC Systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ke, X., Zhu, H., Yi, K., He, G., Yang, G., & Wang, Y. G. (2023). *Adaptive Importance Sampling and Quasi-Monte Carlo Methods for 6G URLLC Systems*. International Conference on Communications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/icc45041.2023.10279562).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ke-2023-adaptive-importance-sampling",
  "type": "article-journal",
  "title": "Adaptive Importance Sampling and Quasi-Monte Carlo Methods for 6G URLLC Systems",
  "author": [
    {
      "given": "Xiongwen",
      "family": "Ke"
    },
    {
      "given": "Houying",
      "family": "Zhu"
    },
    {
      "given": "Kai",
      "family": "Yi"
    },
    {
      "given": "Gaoning",
      "family": "He"
    },
    {
      "given": "Ganghua",
      "family": "Yang"
    },
    {
      "given": "Yu Guang",
      "family": "Wang"
    }
  ],
  "container-title": "International Conference on Communications",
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
  "URL": "https://doi.org/10.1109/icc45041.2023.10279562",
  "DOI": "10.1109/icc45041.2023.10279562"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/icc45041.2023.10279562`, arXiv `2303.03575`, OpenAlex `W4387869959`). Inspected abstract and bibliographic scope (683 characters of registry abstract text; `6` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `734519` bytes, SHA-256 `1bee56d56aec9f16323212a4dc44b3bac8e54ba8a71d2c1ecc286e0bac26a7e5`) and full registry metadata snapshot (SHA-256 `f847b0f1f3a9de4b3d7aa764323b53823f2fe3ff69d3692783153415823a66a6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
