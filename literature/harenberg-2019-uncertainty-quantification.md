---
title: "Uncertainty quantification and global sensitivity analysis for economic models"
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
reference_key: "harenberg-2019-uncertainty-quantification"
---
# Uncertainty quantification and global sensitivity analysis for economic models

This record registers and evaluates *Uncertainty quantification and global sensitivity analysis for economic models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Harenberg, D., Marelli, S., Sudret, B., & Winschel, V. (2019). *Uncertainty quantification and global sensitivity analysis for economic models*. Quantitative Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3982/qe866).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "harenberg-2019-uncertainty-quantification",
  "type": "article-journal",
  "title": "Uncertainty quantification and global sensitivity analysis for economic models",
  "author": [
    {
      "given": "Daniel",
      "family": "Harenberg"
    },
    {
      "given": "Stefano",
      "family": "Marelli"
    },
    {
      "given": "Bruno",
      "family": "Sudret"
    },
    {
      "given": "Viktor",
      "family": "Winschel"
    }
  ],
  "container-title": "Quantitative Economics",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.3982/qe866",
  "DOI": "10.3982/qe866"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3982/qe866`, OpenAlex `W2583502211`). Inspected abstract and bibliographic scope (874 characters of registry abstract text; `66` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `6f5204b0f395a214119812b5c5f8f34d1d873da692910d2ad531e6d6f0aa125f`) are staged outside version control under gitignored `literature/downloads/metadata/harenberg-2019-uncertainty-quantification.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
