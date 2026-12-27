---
title: "Randomized quasi-Monte Carlo and Owen’s boundary growth condition: a spectral analysis"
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
reference_key: "liu-2025-randomized-quasi-monte"
---
# Randomized quasi-Monte Carlo and Owen’s boundary growth condition: a spectral analysis

This record registers and evaluates *Randomized quasi-Monte Carlo and Owen’s boundary growth condition: a spectral analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liu, Y. (2025). *Randomized quasi-Monte Carlo and Owen’s boundary growth condition: a spectral analysis*. IMA Journal of Numerical Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/imanum/draf020).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liu-2025-randomized-quasi-monte",
  "type": "article-journal",
  "title": "Randomized quasi-Monte Carlo and Owen\u2019s boundary growth condition: a spectral analysis",
  "author": [
    {
      "given": "Yang",
      "family": "Liu"
    }
  ],
  "container-title": "IMA Journal of Numerical Analysis",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1093/imanum/draf020",
  "DOI": "10.1093/imanum/draf020"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/imanum/draf020`, arXiv `2405.05181`, OpenAlex `W4410510974`). Inspected abstract and bibliographic scope (738 characters of registry abstract text; `14` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1382388` bytes, SHA-256 `40ac0abf4e4001e9c80ceb9249d7103899cda320e7dc95f5b99547dacc8308a3`) and full registry metadata snapshot (SHA-256 `4b877137afb3cd5e9c761baaa1744675b961f1d6bf83dea4c3ba3a4250a01ce5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
