---
title: "Application of Quasi-Monte Carlo Methods to Elliptic PDEs with Random Diffusion Coefficients: A Survey of Analysis and Implementation"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "kuo-2016-application-quasi-monte"
---
# Application of Quasi-Monte Carlo Methods to Elliptic PDEs with Random Diffusion Coefficients: A Survey of Analysis and Implementation

This record registers and evaluates *Application of Quasi-Monte Carlo Methods to Elliptic PDEs with Random Diffusion Coefficients: A Survey of Analysis and Implementation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kuo, F. Y., & Nuyens, D. (2016). *Application of Quasi-Monte Carlo Methods to Elliptic PDEs with Random Diffusion Coefficients: A Survey of Analysis and Implementation*. Foundations of Computational Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10208-016-9329-5).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kuo-2016-application-quasi-monte",
  "type": "article-journal",
  "title": "Application of Quasi-Monte Carlo Methods to Elliptic PDEs with Random Diffusion Coefficients: A Survey of Analysis and Implementation",
  "author": [
    {
      "given": "Frances Y.",
      "family": "Kuo"
    },
    {
      "given": "Dirk",
      "family": "Nuyens"
    }
  ],
  "container-title": "Foundations of Computational Mathematics",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1007/s10208-016-9329-5",
  "DOI": "10.1007/s10208-016-9329-5"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10208-016-9329-5`, arXiv `1606.06613`, OpenAlex `W2472038253`). Inspected registry bibliographic record, venue classification, and citation metadata (`204` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `64495aa595c378fafee8306061d16cf9a2b5e29adf86b0b8b0bbe08401be5668`) are staged outside version control under gitignored `literature/downloads/metadata/kuo-2016-application-quasi-monte.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `19/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
