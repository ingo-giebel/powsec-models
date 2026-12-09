---
title: "Variance-based global sensitivity analysis and beyond in life cycle assessment: an application to geothermal heating networks"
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
reference_key: "jaxa-2021-variance-global-sensitivity"
---
# Variance-based global sensitivity analysis and beyond in life cycle assessment: an application to geothermal heating networks

This record registers and evaluates *Variance-based global sensitivity analysis and beyond in life cycle assessment: an application to geothermal heating networks* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jaxa-Rozen, M., Pratiwi, A. S., & Trutnevyte, E. (2021). *Variance-based global sensitivity analysis and beyond in life cycle assessment: an application to geothermal heating networks*. The International Journal of Life Cycle Assessment. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s11367-021-01921-1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jaxa-2021-variance-global-sensitivity",
  "type": "article-journal",
  "title": "Variance-based global sensitivity analysis and beyond in life cycle assessment: an application to geothermal heating networks",
  "author": [
    {
      "given": "Marc",
      "family": "Jaxa-Rozen"
    },
    {
      "given": "Astu Sam",
      "family": "Pratiwi"
    },
    {
      "given": "Evelina",
      "family": "Trutnevyte"
    }
  ],
  "container-title": "The International Journal of Life Cycle Assessment",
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
  "URL": "https://doi.org/10.1007/s11367-021-01921-1",
  "DOI": "10.1007/s11367-021-01921-1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s11367-021-01921-1`, OpenAlex `W3162572745`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `43` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `6385766` bytes, SHA-256 `60571d719e6999e805ecaed39849acbcafc3a98f3ea1aafb986b436d2e46bda6`) and full registry metadata snapshot (SHA-256 `bbf2784558d70e76b6e72faf77ed12003e6bce581db9c536cabb4b4326c84b4d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
