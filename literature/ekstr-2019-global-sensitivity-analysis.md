---
title: "Global Sensitivity Analysis of Bulk Properties of an Atomic Nucleus"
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
reference_key: "ekstr-2019-global-sensitivity-analysis"
---
# Global Sensitivity Analysis of Bulk Properties of an Atomic Nucleus

This record registers and evaluates *Global Sensitivity Analysis of Bulk Properties of an Atomic Nucleus* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ekström, A., & Hagen, G. (2019). *Global Sensitivity Analysis of Bulk Properties of an Atomic Nucleus*. Physical Review Letters. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1103/physrevlett.123.252501).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ekstr-2019-global-sensitivity-analysis",
  "type": "article-journal",
  "title": "Global Sensitivity Analysis of Bulk Properties of an Atomic Nucleus",
  "author": [
    {
      "given": "A.",
      "family": "Ekstr\u00f6m"
    },
    {
      "given": "G.",
      "family": "Hagen"
    }
  ],
  "container-title": "Physical Review Letters",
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
  "URL": "https://doi.org/10.1103/physrevlett.123.252501",
  "DOI": "10.1103/physrevlett.123.252501"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1103/physrevlett.123.252501`, arXiv `1910.02922`, OpenAlex `W2996187552`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `146` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `703274` bytes, SHA-256 `308d1b41574a627015247dc59e76dea13f4df407e17a5b5cc199aaf82775e176`) and full registry metadata snapshot (SHA-256 `85561e155be0b1b3bc41827e180056b06379ac742444e62a7539443f1f0afaaa`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
