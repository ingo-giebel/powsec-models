---
title: "Methods for global sensitivity analysis in life cycle assessment"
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
reference_key: "groen-2016-methods-global-sensitivity"
---
# Methods for global sensitivity analysis in life cycle assessment

This record registers and evaluates *Methods for global sensitivity analysis in life cycle assessment* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Groen, E. A., Bokkers, E., Heijungs, R., & Boer, I. d. (2016). *Methods for global sensitivity analysis in life cycle assessment*. The International Journal of Life Cycle Assessment. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s11367-016-1217-3).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "groen-2016-methods-global-sensitivity",
  "type": "article-journal",
  "title": "Methods for global sensitivity analysis in life cycle assessment",
  "author": [
    {
      "given": "Evelyne A.",
      "family": "Groen"
    },
    {
      "given": "E.A.M.",
      "family": "Bokkers"
    },
    {
      "given": "Reinout",
      "family": "Heijungs"
    },
    {
      "given": "I.J.M. de",
      "family": "Boer"
    }
  ],
  "container-title": "The International Journal of Life Cycle Assessment",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1007/s11367-016-1217-3",
  "DOI": "10.1007/s11367-016-1217-3"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s11367-016-1217-3`, OpenAlex `W2559041644`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `249` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1491999` bytes, SHA-256 `98cef6d82e07fdfeca8d13e73a3409969b8fbb98fefa24e93c818cf72cae7d4b`) and full registry metadata snapshot (SHA-256 `330e6d3777a20f1510d863b6a7aaa566ede62c3c1efb54162152ceaa11a6780f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
