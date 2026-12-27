---
title: "Computing Sobol indices in probabilistic graphical models"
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
reference_key: "ballester-2022-computing-sobol-indices"
---
# Computing Sobol indices in probabilistic graphical models

This record registers and evaluates *Computing Sobol indices in probabilistic graphical models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ballester‐Ripoll, R., & Leonelli, M. (2022). *Computing Sobol indices in probabilistic graphical models*. Reliability Engineering & System Safety. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ress.2022.108573).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ballester-2022-computing-sobol-indices",
  "type": "article-journal",
  "title": "Computing Sobol indices in probabilistic graphical models",
  "author": [
    {
      "given": "Rafael",
      "family": "Ballester\u2010Ripoll"
    },
    {
      "given": "Manuele",
      "family": "Leonelli"
    }
  ],
  "container-title": "Reliability Engineering & System Safety",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1016/j.ress.2022.108573",
  "DOI": "10.1016/j.ress.2022.108573"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ress.2022.108573`, arXiv `2110.03749`, OpenAlex `W4282017169`). Inspected registry bibliographic record, venue classification, and citation metadata (`37` recorded citations at verification). A verified local artifact (`application/pdf`, `572000` bytes, SHA-256 `9527a8310f64d9441a756ce3d05c12cf013b778afa61aab1000162f4aeb5654e`) and full registry metadata snapshot (SHA-256 `b099b1ee44be992148ac679f6861dc89d3acfaf48fd2179fa47af6991afc8716`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
