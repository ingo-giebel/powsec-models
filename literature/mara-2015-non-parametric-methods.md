---
title: "Non-parametric methods for global sensitivity analysis of model output with dependent inputs"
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
reference_key: "mara-2015-non-parametric-methods"
---
# Non-parametric methods for global sensitivity analysis of model output with dependent inputs

This record registers and evaluates *Non-parametric methods for global sensitivity analysis of model output with dependent inputs* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mara, T. A., Tarantola, S., & Annoni, P. (2015). *Non-parametric methods for global sensitivity analysis of model output with dependent inputs*. Environmental Modeling & Software. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.envsoft.2015.07.010).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mara-2015-non-parametric-methods",
  "type": "article-journal",
  "title": "Non-parametric methods for global sensitivity analysis of model output with dependent inputs",
  "author": [
    {
      "given": "Thierry A.",
      "family": "Mara"
    },
    {
      "given": "Stefano",
      "family": "Tarantola"
    },
    {
      "given": "Paola",
      "family": "Annoni"
    }
  ],
  "container-title": "Environmental Modeling & Software",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.1016/j.envsoft.2015.07.010",
  "DOI": "10.1016/j.envsoft.2015.07.010"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.envsoft.2015.07.010`, OpenAlex `W2102300987`). Inspected registry bibliographic record, venue classification, and citation metadata (`151` recorded citations at verification). A verified local artifact (`application/pdf`, `495391` bytes, SHA-256 `023c3ab73d8cb4915d14cbd2b87011aa8e66e349afd9258db77fb4ce4e92a12e`) and full registry metadata snapshot (SHA-256 `201fe4874230c312c3fdd6c07de6a5d6065f8611138e3d7ac47e8ee62c0d8c53`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
