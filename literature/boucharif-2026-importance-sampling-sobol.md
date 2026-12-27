---
title: "Importance sampling for Sobol' indices estimation"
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
reference_key: "boucharif-2026-importance-sampling-sobol"
---
# Importance sampling for Sobol' indices estimation

This record registers and evaluates *Importance sampling for Sobol' indices estimation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Boucharif, H., Morio, J., & Rochet, P. (2026). *Importance sampling for Sobol' indices estimation*. ESAIM Probability and Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1051/ps/2026013).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "boucharif-2026-importance-sampling-sobol",
  "type": "article-journal",
  "title": "Importance sampling for Sobol' indices estimation",
  "author": [
    {
      "given": "Haythem",
      "family": "Boucharif"
    },
    {
      "given": "J\u00e9r\u00f4me",
      "family": "Morio"
    },
    {
      "given": "Paul",
      "family": "Rochet"
    }
  ],
  "container-title": "ESAIM Probability and Statistics",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1051/ps/2026013",
  "DOI": "10.1051/ps/2026013"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1051/ps/2026013`, arXiv `2507.05958`, OpenAlex `W4416061729`). Inspected abstract and bibliographic scope (702 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1495908` bytes, SHA-256 `a6d928068a30ff353da7c676f8a9922a6fc96421c6391beff2ab0b3201d62cf7`) and full registry metadata snapshot (SHA-256 `c8218a34907bef46ca6e6ab8c404760fb823eb1550918f3a73ff8873b2f223d2`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
