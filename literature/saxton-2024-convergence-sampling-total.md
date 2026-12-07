---
title: "Convergence, sampling and total order estimator effects on parameter orthogonality in global sensitivity analysis"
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
reference_key: "saxton-2024-convergence-sampling-total"
---
# Convergence, sampling and total order estimator effects on parameter orthogonality in global sensitivity analysis

This record registers and evaluates *Convergence, sampling and total order estimator effects on parameter orthogonality in global sensitivity analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Saxton, H., Xu, X., Schenkel, T., Clayton, R. H., & Halliday, I. (2024). *Convergence, sampling and total order estimator effects on parameter orthogonality in global sensitivity analysis*. PLoS Computational Biology. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1371/journal.pcbi.1011946).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "saxton-2024-convergence-sampling-total",
  "type": "article-journal",
  "title": "Convergence, sampling and total order estimator effects on parameter orthogonality in global sensitivity analysis",
  "author": [
    {
      "given": "Harry",
      "family": "Saxton"
    },
    {
      "given": "Xu",
      "family": "Xu"
    },
    {
      "given": "Torsten",
      "family": "Schenkel"
    },
    {
      "given": "Richard H.",
      "family": "Clayton"
    },
    {
      "given": "Ian",
      "family": "Halliday"
    }
  ],
  "container-title": "PLoS Computational Biology",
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
  "URL": "https://doi.org/10.1371/journal.pcbi.1011946",
  "DOI": "10.1371/journal.pcbi.1011946"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1371/journal.pcbi.1011946`, OpenAlex `W4400726472`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `11` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `253d6ede5c45cc5429501e6511e393fda9bccc78458b7bd1604f027c0e6faf38`) are staged outside version control under gitignored `literature/downloads/metadata/saxton-2024-convergence-sampling-total.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
