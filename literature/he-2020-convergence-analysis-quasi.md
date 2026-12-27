---
title: "Convergence analysis of quasi-Monte Carlo sampling for quantile and expected shortfall"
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
reference_key: "he-2020-convergence-analysis-quasi"
---
# Convergence analysis of quasi-Monte Carlo sampling for quantile and expected shortfall

This record registers and evaluates *Convergence analysis of quasi-Monte Carlo sampling for quantile and expected shortfall* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

He, Z., & Wang, X. (2020). *Convergence analysis of quasi-Monte Carlo sampling for quantile and expected shortfall*. Mathematics of Computation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1090/mcom/3555).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "he-2020-convergence-analysis-quasi",
  "type": "article-journal",
  "title": "Convergence analysis of quasi-Monte Carlo sampling for quantile and expected shortfall",
  "author": [
    {
      "given": "Zhijian",
      "family": "He"
    },
    {
      "given": "Xiaoqun",
      "family": "Wang"
    }
  ],
  "container-title": "Mathematics of Computation",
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
  "URL": "https://doi.org/10.1090/mcom/3555",
  "DOI": "10.1090/mcom/3555"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1090/mcom/3555`, arXiv `1706.00540`, OpenAlex `W3023582532`). Inspected abstract and bibliographic scope (908 characters of registry abstract text; `12` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `435893` bytes, SHA-256 `c00cdf6df30e9c39e934655139da62c7b6b11126f877b7dfdacfc298ab3a860b`) and full registry metadata snapshot (SHA-256 `ea82c53e24211d36a6a24e93b3c660514ca0bbb8707dc61d7a22b944b1c6737f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
