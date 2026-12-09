---
title: "Sensitivity Estimates for Nonlinear Mathematical Models"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "sobol-1993-sensitivity-estimates-nonlinear"
---
# Sensitivity Estimates for Nonlinear Mathematical Models

This record registers and evaluates *Sensitivity Estimates for Nonlinear Mathematical Models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sobol, I. M. (1993). *Sensitivity Estimates for Nonlinear Mathematical Models*. Mathematical Modeling and Computational Experiment. Retrieved December 7, 2026, from [primary source](https://openalex.org/W2995161752).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sobol-1993-sensitivity-estimates-nonlinear",
  "type": "article-journal",
  "title": "Sensitivity Estimates for Nonlinear Mathematical Models",
  "author": [
    {
      "given": "Ilya M.",
      "family": "Sobol"
    }
  ],
  "container-title": "Mathematical Modeling and Computational Experiment",
  "issued": {
    "date-parts": [
      [
        1993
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
  "URL": "https://openalex.org/W2995161752"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W2995161752`). Inspected abstract and bibliographic scope (175 characters of registry abstract text; `2853` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8fec02cc0d0db5d3da10024f2053d71dd3bf0ea832e7fd4d6d37374adaffe8c3`) are staged outside version control under gitignored `literature/downloads/metadata/sobol-1993-sensitivity-estimates-nonlinear.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `88/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `14/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Foundational functional ANOVA decomposition defining first-order and higher-order variance-based global sensitivity indices; undefined whenever total output variance vanishes. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
