---
title: "Discrepancy Measures for Global Sensitivity Analysis"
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
reference_key: "puy-2024-discrepancy-measures-global"
---
# Discrepancy Measures for Global Sensitivity Analysis

This record registers and evaluates *Discrepancy Measures for Global Sensitivity Analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Puy, A., Roy, P. T., & Saltelli, A. (2024). *Discrepancy Measures for Global Sensitivity Analysis*. Technometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/00401706.2024.2304341).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "puy-2024-discrepancy-measures-global",
  "type": "article-journal",
  "title": "Discrepancy Measures for Global Sensitivity Analysis",
  "author": [
    {
      "given": "Arnald",
      "family": "Puy"
    },
    {
      "given": "Pamphile T.",
      "family": "Roy"
    },
    {
      "given": "Andrea",
      "family": "Saltelli"
    }
  ],
  "container-title": "Technometrics",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1080/00401706.2024.2304341",
  "DOI": "10.1080/00401706.2024.2304341"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/00401706.2024.2304341`, arXiv `2206.13470`, OpenAlex `W4390965175`). Inspected abstract and bibliographic scope (827 characters of registry abstract text; `13` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `bb8ff3b2b5ef728b181b1e3cb2e68321850b67d0d8c76df70a7c841eba1e3ae2`) are staged outside version control under gitignored `literature/downloads/metadata/puy-2024-discrepancy-measures-global.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
