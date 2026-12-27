---
title: "Efficient method for variance-based sensitivity analysis"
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
reference_key: "chen-2018-efficient-method-variance"
---
# Efficient method for variance-based sensitivity analysis

This record registers and evaluates *Efficient method for variance-based sensitivity analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, X., Molina-Cristóbal, A., Guenov, M. D., & Riaz, A. (2018). *Efficient method for variance-based sensitivity analysis*. Reliability Engineering & System Safety. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ress.2018.06.016).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2018-efficient-method-variance",
  "type": "article-journal",
  "title": "Efficient method for variance-based sensitivity analysis",
  "author": [
    {
      "given": "Xin",
      "family": "Chen"
    },
    {
      "given": "Arturo",
      "family": "Molina-Crist\u00f3bal"
    },
    {
      "given": "Marin D.",
      "family": "Guenov"
    },
    {
      "given": "Atif",
      "family": "Riaz"
    }
  ],
  "container-title": "Reliability Engineering & System Safety",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1016/j.ress.2018.06.016",
  "DOI": "10.1016/j.ress.2018.06.016"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ress.2018.06.016`, OpenAlex `W2862829455`). Inspected registry bibliographic record, venue classification, and citation metadata (`21` recorded citations at verification). A verified local artifact (`application/pdf`, `1791832` bytes, SHA-256 `73e13f26293aedc6ac7909862304fe02b4d4ebec16566d1fb4e809ef41dbd9d7`) and full registry metadata snapshot (SHA-256 `ee1658f2e5592ff75925391be236a92e3ae78640aa3beea401a678ea602a6645`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
