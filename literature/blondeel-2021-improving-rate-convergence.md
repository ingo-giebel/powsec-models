---
title: "IMPROVING THE RATE OF CONVERGENCE OF THE QUASI-MONTE CARLO METHOD IN ESTIMATING EXPECTATIONS ON A GEOTECHNICAL SLOPE STABILITY PROBLEM"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "blondeel-2021-improving-rate-convergence"
---
# IMPROVING THE RATE OF CONVERGENCE OF THE QUASI-MONTE CARLO METHOD IN ESTIMATING EXPECTATIONS ON A GEOTECHNICAL SLOPE STABILITY PROBLEM

This record registers and evaluates *IMPROVING THE RATE OF CONVERGENCE OF THE QUASI-MONTE CARLO METHOD IN ESTIMATING EXPECTATIONS ON A GEOTECHNICAL SLOPE STABILITY PROBLEM* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Blondeel, P., Robbe, P., Nuyens, D., Lombaert, G., & Vandewalle, S. (2021). *IMPROVING THE RATE OF CONVERGENCE OF THE QUASI-MONTE CARLO METHOD IN ESTIMATING EXPECTATIONS ON A GEOTECHNICAL SLOPE STABILITY PROBLEM*. UNCECOMP Proceedings. Retrieved December 7, 2026, from [primary source](https://doi.org/10.7712/120221.8032.18886).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "blondeel-2021-improving-rate-convergence",
  "type": "paper-conference",
  "title": "IMPROVING THE RATE OF CONVERGENCE OF THE QUASI-MONTE CARLO METHOD IN ESTIMATING EXPECTATIONS ON A GEOTECHNICAL SLOPE STABILITY PROBLEM",
  "author": [
    {
      "given": "Philippe",
      "family": "Blondeel"
    },
    {
      "given": "Pieterjan",
      "family": "Robbe"
    },
    {
      "given": "Dirk",
      "family": "Nuyens"
    },
    {
      "given": "Geert",
      "family": "Lombaert"
    },
    {
      "given": "Stefan",
      "family": "Vandewalle"
    }
  ],
  "container-title": "UNCECOMP Proceedings",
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
  "URL": "https://doi.org/10.7712/120221.8032.18886",
  "DOI": "10.7712/120221.8032.18886"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.7712/120221.8032.18886`, OpenAlex `W3199377634`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `435822` bytes, SHA-256 `c793cbc05b1e743ab05f47c1b316eb3fa9997f3ee4754f1fa200a5871001f47f`) and full registry metadata snapshot (SHA-256 `335ddad6ea92169bac79187fbf1c8deae7d96d4e10717f0ece522cf0bc114a86`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
