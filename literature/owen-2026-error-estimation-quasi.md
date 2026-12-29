---
title: "Error Estimation for Quasi-Monte Carlo"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "owen-2026-error-estimation-quasi"
---
# Error Estimation for Quasi-Monte Carlo

This record registers and evaluates *Error Estimation for Quasi-Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Owen, A. B. (2026). *Error Estimation for Quasi-Monte Carlo*. Springer proceedings in mathematics & statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-032-10590-5_4).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "owen-2026-error-estimation-quasi",
  "type": "paper-conference",
  "title": "Error Estimation for Quasi-Monte Carlo",
  "author": [
    {
      "given": "Art B.",
      "family": "Owen"
    }
  ],
  "container-title": "Springer proceedings in mathematics & statistics",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1007/978-3-032-10590-5_4",
  "DOI": "10.1007/978-3-032-10590-5_4"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-032-10590-5_4`, arXiv `2501.00150`, OpenAlex `W4406030896`). Inspected registry bibliographic record, venue classification, and citation metadata (`13` recorded citations at verification). A verified local artifact (`application/pdf`, `400712` bytes, SHA-256 `e625a6bf718de96d003518ccc371b30db14ea1667e1f66d878ecba58f77c981e`) and full registry metadata snapshot (SHA-256 `d7a920ba2647dbec7497f76e017080e0f13f308c73852f6911a33aa6b5045da8`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
