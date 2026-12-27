---
title: "Sensitivity estimation of conditional value at risk using randomized quasi-Monte Carlo"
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
reference_key: "he-2021-sensitivity-estimation-conditional"
---
# Sensitivity estimation of conditional value at risk using randomized quasi-Monte Carlo

This record registers and evaluates *Sensitivity estimation of conditional value at risk using randomized quasi-Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

He, Z. (2021). *Sensitivity estimation of conditional value at risk using randomized quasi-Monte Carlo*. European Journal of Operational Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ejor.2021.11.013).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "he-2021-sensitivity-estimation-conditional",
  "type": "article-journal",
  "title": "Sensitivity estimation of conditional value at risk using randomized quasi-Monte Carlo",
  "author": [
    {
      "given": "Zhijian",
      "family": "He"
    }
  ],
  "container-title": "European Journal of Operational Research",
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
  "URL": "https://doi.org/10.1016/j.ejor.2021.11.013",
  "DOI": "10.1016/j.ejor.2021.11.013"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ejor.2021.11.013`, arXiv `1908.07232`, OpenAlex `W2969651548`). Inspected registry bibliographic record, venue classification, and citation metadata (`16` recorded citations at verification). A verified local artifact (`application/pdf`, `493015` bytes, SHA-256 `e6bfe35566144778d0abf1a09e7ba09452443072205b0d266690d27e40c2bb6f`) and full registry metadata snapshot (SHA-256 `7458e865bd08d0ea216febe6fd122146969272928ff5f60484ef01b62e651d74`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
