---
title: "A global sensitivity analysis framework for hybrid simulation"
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
reference_key: "abbiati-2020-global-sensitivity-analysis"
---
# A global sensitivity analysis framework for hybrid simulation

This record registers and evaluates *A global sensitivity analysis framework for hybrid simulation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Abbiati, G., Marelli, S., Tsokanas, N., Sudret, B., & Stojadinović, B. (2020). *A global sensitivity analysis framework for hybrid simulation*. Mechanical Systems and Signal Processing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ymssp.2020.106997).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "abbiati-2020-global-sensitivity-analysis",
  "type": "article-journal",
  "title": "A global sensitivity analysis framework for hybrid simulation",
  "author": [
    {
      "given": "Giuseppe",
      "family": "Abbiati"
    },
    {
      "given": "Stefano",
      "family": "Marelli"
    },
    {
      "given": "Nikolaos",
      "family": "Tsokanas"
    },
    {
      "given": "Bruno",
      "family": "Sudret"
    },
    {
      "given": "Bo\u017eidar",
      "family": "Stojadinovi\u0107"
    }
  ],
  "container-title": "Mechanical Systems and Signal Processing",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1016/j.ymssp.2020.106997",
  "DOI": "10.1016/j.ymssp.2020.106997"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ymssp.2020.106997`, OpenAlex `W3037914829`). Inspected registry bibliographic record, venue classification, and citation metadata (`74` recorded citations at verification). A verified local artifact (`application/pdf`, `2673013` bytes, SHA-256 `1332e6ef808cb2db34f133b1a358740e24fb3da73edf87d336e59d4352d26045`) and full registry metadata snapshot (SHA-256 `2dbeab8c5479c34ef9c06eb938951996d9b41ede0ee1b49ceb88253c656a56e1`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
