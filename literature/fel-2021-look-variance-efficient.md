---
title: "Look at the Variance! Efficient Black-box Explanations with Sobol-based Sensitivity Analysis"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "fel-2021-look-variance-efficient"
---
# Look at the Variance! Efficient Black-box Explanations with Sobol-based Sensitivity Analysis

This record registers and evaluates *Look at the Variance! Efficient Black-box Explanations with Sobol-based Sensitivity Analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fel, T., Cadène, R., Chalvidal, M., Cord, M., Vigouroux, D., & Serre, T. (2021). *Look at the Variance! Efficient Black-box Explanations with Sobol-based Sensitivity Analysis*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2111.04138).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fel-2021-look-variance-efficient",
  "type": "report",
  "title": "Look at the Variance! Efficient Black-box Explanations with Sobol-based Sensitivity Analysis",
  "author": [
    {
      "given": "Thomas",
      "family": "Fel"
    },
    {
      "given": "R\u00e9mi",
      "family": "Cad\u00e8ne"
    },
    {
      "given": "Mathieu",
      "family": "Chalvidal"
    },
    {
      "given": "Matthieu",
      "family": "Cord"
    },
    {
      "given": "David",
      "family": "Vigouroux"
    },
    {
      "given": "Thomas",
      "family": "Serre"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2111.04138",
  "DOI": "10.48550/arxiv.2111.04138"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2111.04138`, arXiv `2111.04138`, OpenAlex `W3213833087`). Inspected abstract and bibliographic scope (982 characters of registry abstract text; `109` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `12260967` bytes, SHA-256 `4dc05ab2f090974435eeb21fe7ac984e40d53760059478007fbde9e4e9e7ac55`) and full registry metadata snapshot (SHA-256 `e91bbaf00706f248523a6aa5b78ccc277994a6232f32b166397e83f074462b1b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
