---
title: "Variance Components and Generalized Sobol' Indices"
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
reference_key: "owen-2013-variance-components-generalized"
---
# Variance Components and Generalized Sobol' Indices

This record registers and evaluates *Variance Components and Generalized Sobol' Indices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Owen, A. B. (2013). *Variance Components and Generalized Sobol' Indices*. SIAM/ASA Journal on Uncertainty Quantification. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/120876782).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "owen-2013-variance-components-generalized",
  "type": "article-journal",
  "title": "Variance Components and Generalized Sobol' Indices",
  "author": [
    {
      "given": "Art B.",
      "family": "Owen"
    }
  ],
  "container-title": "SIAM/ASA Journal on Uncertainty Quantification",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1137/120876782",
  "DOI": "10.1137/120876782"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/120876782`, arXiv `1205.1774`, OpenAlex `W1979359254`). Inspected abstract and bibliographic scope (934 characters of registry abstract text; `130` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `278023` bytes, SHA-256 `03e1a67a12916e201985e5847db2c39b609286c593892b39914879252c827723`) and full registry metadata snapshot (SHA-256 `9f4bb16c0188b61ddde2a6e4c3ad697e8dbc5316a20c023b9256ee044a978882`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
