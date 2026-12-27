---
title: "EXTREME LEARNING MACHINES FOR VARIANCE-BASED GLOBAL SENSITIVITY ANALYSIS"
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
reference_key: "darges-2024-extreme-learning-machines"
---
# EXTREME LEARNING MACHINES FOR VARIANCE-BASED GLOBAL SENSITIVITY ANALYSIS

This record registers and evaluates *EXTREME LEARNING MACHINES FOR VARIANCE-BASED GLOBAL SENSITIVITY ANALYSIS* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Darges, J. E., Alexanderian, A., & Gremaud, P. A. (2024). *EXTREME LEARNING MACHINES FOR VARIANCE-BASED GLOBAL SENSITIVITY ANALYSIS*. International Journal for Uncertainty Quantification. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1615/int.j.uncertaintyquantification.2024049519).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "darges-2024-extreme-learning-machines",
  "type": "article-journal",
  "title": "EXTREME LEARNING MACHINES FOR VARIANCE-BASED GLOBAL SENSITIVITY ANALYSIS",
  "author": [
    {
      "given": "John E.",
      "family": "Darges"
    },
    {
      "given": "Alen",
      "family": "Alexanderian"
    },
    {
      "given": "Pierre A.",
      "family": "Gremaud"
    }
  ],
  "container-title": "International Journal for Uncertainty Quantification",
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
  "URL": "https://doi.org/10.1615/int.j.uncertaintyquantification.2024049519",
  "DOI": "10.1615/int.j.uncertaintyquantification.2024049519"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1615/int.j.uncertaintyquantification.2024049519`, arXiv `2201.05586`, OpenAlex `W4392406464`). Inspected abstract and bibliographic scope (987 characters of registry abstract text; `9` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `458750` bytes, SHA-256 `8634e9627d030b40a863adc518c3322099e5e6109c16a7a7ee8cbaccd9f3080b`) and full registry metadata snapshot (SHA-256 `3daff7963b136755cda50d20598720ba2eeded9523c2b036284e7d41134f74ed`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
