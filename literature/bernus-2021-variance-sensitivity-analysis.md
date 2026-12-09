---
title: "Variance Based Sensitivity Analysis of FLake Lake Model for Global Land Surface Modeling"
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
reference_key: "bernus-2021-variance-sensitivity-analysis"
---
# Variance Based Sensitivity Analysis of FLake Lake Model for Global Land Surface Modeling

This record registers and evaluates *Variance Based Sensitivity Analysis of FLake Lake Model for Global Land Surface Modeling* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bernus, A., Ottlé, C., & Raoult, N. (2021). *Variance Based Sensitivity Analysis of FLake Lake Model for Global Land Surface Modeling*. Journal of Geophysical Research Atmospheres. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1029/2019jd031928).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bernus-2021-variance-sensitivity-analysis",
  "type": "article-journal",
  "title": "Variance Based Sensitivity Analysis of FLake Lake Model for Global Land Surface Modeling",
  "author": [
    {
      "given": "Anthony",
      "family": "Bernus"
    },
    {
      "given": "Catherine",
      "family": "Ottl\u00e9"
    },
    {
      "given": "Nina",
      "family": "Raoult"
    }
  ],
  "container-title": "Journal of Geophysical Research Atmospheres",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1029/2019jd031928",
  "DOI": "10.1029/2019jd031928"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1029/2019jd031928`, OpenAlex `W3156673057`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `23` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `17cd3a1e221450d4bd52e22cc801f7b61ff28d03fa3ee02a324c2ae70a042812`) are staged outside version control under gitignored `literature/downloads/metadata/bernus-2021-variance-sensitivity-analysis.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
