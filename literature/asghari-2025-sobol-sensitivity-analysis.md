---
title: "The sobol sensitivity analysis of the pressure, stresses, and displacement arising from poroelastic modeling of hard mechanical systems"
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
reference_key: "asghari-2025-sobol-sensitivity-analysis"
---
# The sobol sensitivity analysis of the pressure, stresses, and displacement arising from poroelastic modeling of hard mechanical systems

This record registers and evaluates *The sobol sensitivity analysis of the pressure, stresses, and displacement arising from poroelastic modeling of hard mechanical systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Asghari, H., Miller, L., Penta, R., Melnikov, A., Spitas, C. A., & Merodio, J. (2025). *The sobol sensitivity analysis of the pressure, stresses, and displacement arising from poroelastic modeling of hard mechanical systems*. Scientific Reports. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1038/s41598-025-28109-z).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "asghari-2025-sobol-sensitivity-analysis",
  "type": "article-journal",
  "title": "The sobol sensitivity analysis of the pressure, stresses, and displacement arising from poroelastic modeling of hard mechanical systems",
  "author": [
    {
      "given": "Hadi",
      "family": "Asghari"
    },
    {
      "given": "Laura",
      "family": "Miller"
    },
    {
      "given": "Raimondo",
      "family": "Penta"
    },
    {
      "given": "Andrey",
      "family": "Melnikov"
    },
    {
      "given": "Christos A.",
      "family": "Spitas"
    },
    {
      "given": "Jos\u00e9",
      "family": "Merodio"
    }
  ],
  "container-title": "Scientific Reports",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1038/s41598-025-28109-z",
  "DOI": "10.1038/s41598-025-28109-z"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1038/s41598-025-28109-z`, OpenAlex `W7116866848`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3979205` bytes, SHA-256 `19353ea05842d57091e42e8dc597fbd5a0da9829014d5a598cc192d7fd82ed25`) and full registry metadata snapshot (SHA-256 `61d824bb516774ebe898c747286d401f1616a9daa891e9231940bd30911fe4d6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
