---
title: "Efficiency of the averaged rank-based estimator for first order Sobol index inference"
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
reference_key: "klein-2023-efficiency-averaged-rank"
---
# Efficiency of the averaged rank-based estimator for first order Sobol index inference

This record registers and evaluates *Efficiency of the averaged rank-based estimator for first order Sobol index inference* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Klein, T., & Rochet, P. (2023). *Efficiency of the averaged rank-based estimator for first order Sobol index inference*. Statistics & Probability Letters. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.spl.2023.110015).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "klein-2023-efficiency-averaged-rank",
  "type": "article-journal",
  "title": "Efficiency of the averaged rank-based estimator for first order Sobol index inference",
  "author": [
    {
      "given": "Thierry",
      "family": "Klein"
    },
    {
      "given": "Paul",
      "family": "Rochet"
    }
  ],
  "container-title": "Statistics & Probability Letters",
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
  "URL": "https://doi.org/10.1016/j.spl.2023.110015",
  "DOI": "10.1016/j.spl.2023.110015"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.spl.2023.110015`, arXiv `2306.05842`, OpenAlex `W4390452162`). Inspected registry bibliographic record, venue classification, and citation metadata (`10` recorded citations at verification). A verified local artifact (`application/pdf`, `559254` bytes, SHA-256 `abe41c28426da3af55ec71f84c1757b734f56e329dbab6188183432f7d6096b8`) and full registry metadata snapshot (SHA-256 `4d236ec9ae53069e9b90cf761881299c8f3be71eaa652ab6ee4f256cd14a83f5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
