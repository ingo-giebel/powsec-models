---
title: "Efficient risk estimation via nested multilevel quasi-Monte Carlo simulation"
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
reference_key: "xu-2024-efficient-risk-estimation"
---
# Efficient risk estimation via nested multilevel quasi-Monte Carlo simulation

This record registers and evaluates *Efficient risk estimation via nested multilevel quasi-Monte Carlo simulation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Xu, Z., He, Z., & Wang, X. (2024). *Efficient risk estimation via nested multilevel quasi-Monte Carlo simulation*. Journal of Computational and Applied Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.cam.2023.115745).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "xu-2024-efficient-risk-estimation",
  "type": "article-journal",
  "title": "Efficient risk estimation via nested multilevel quasi-Monte Carlo simulation",
  "author": [
    {
      "given": "Zhenghang",
      "family": "Xu"
    },
    {
      "given": "Zhijian",
      "family": "He"
    },
    {
      "given": "Xiaoqun",
      "family": "Wang"
    }
  ],
  "container-title": "Journal of Computational and Applied Mathematics",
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
  "URL": "https://doi.org/10.1016/j.cam.2023.115745",
  "DOI": "10.1016/j.cam.2023.115745"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.cam.2023.115745`, arXiv `2011.11898`, OpenAlex `W4390546200`). Inspected registry bibliographic record, venue classification, and citation metadata (`14` recorded citations at verification). A verified local artifact (`application/pdf`, `837982` bytes, SHA-256 `c3985b3c0ed10efb6f58b3ccf8b928b4b3974b3f0186f0ad8318cfa104a7e334`) and full registry metadata snapshot (SHA-256 `c00e17afb170c3d2ec8fe0fe49b2426b6c2ddb10f00cb04dee0dbd4c845eed5b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
