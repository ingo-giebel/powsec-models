---
title: "Discrepancy-based inference for intractable generative models using Quasi-Monte Carlo"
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
reference_key: "niu-2023-discrepancy-inference-intractable"
---
# Discrepancy-based inference for intractable generative models using Quasi-Monte Carlo

This record registers and evaluates *Discrepancy-based inference for intractable generative models using Quasi-Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Niu, Z., Meier, J., & Briol, F. (2023). *Discrepancy-based inference for intractable generative models using Quasi-Monte Carlo*. Electronic Journal of Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1214/23-ejs2131).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "niu-2023-discrepancy-inference-intractable",
  "type": "article-journal",
  "title": "Discrepancy-based inference for intractable generative models using Quasi-Monte Carlo",
  "author": [
    {
      "given": "Ziang",
      "family": "Niu"
    },
    {
      "given": "Johanna",
      "family": "Meier"
    },
    {
      "given": "Fran\u00e7ois\u2010Xavier",
      "family": "Briol"
    }
  ],
  "container-title": "Electronic Journal of Statistics",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1214/23-ejs2131",
  "DOI": "10.1214/23-ejs2131"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1214/23-ejs2131`, arXiv `2106.11561`, OpenAlex `W4382318823`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `23` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3fcc7cabcc95fa7f2384ce2786956728fb6ddf03351de59cad41db2b11ad7531`) are staged outside version control under gitignored `literature/downloads/metadata/niu-2023-discrepancy-inference-intractable.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
