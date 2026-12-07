---
title: "Variance-based sensitivity analysis: The quest for better estimators and designs between explorativity and economy"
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
reference_key: "piano-2020-variance-sensitivity-analysis"
---
# Variance-based sensitivity analysis: The quest for better estimators and designs between explorativity and economy

This record registers and evaluates *Variance-based sensitivity analysis: The quest for better estimators and designs between explorativity and economy* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Piano, S. L., Ferretti, F., Puy, A., Albrecht, D., & Saltelli, A. (2020). *Variance-based sensitivity analysis: The quest for better estimators and designs between explorativity and economy*. Reliability Engineering & System Safety. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ress.2020.107300).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "piano-2020-variance-sensitivity-analysis",
  "type": "article-journal",
  "title": "Variance-based sensitivity analysis: The quest for better estimators and designs between explorativity and economy",
  "author": [
    {
      "given": "Samuele Lo",
      "family": "Piano"
    },
    {
      "given": "Federico",
      "family": "Ferretti"
    },
    {
      "given": "Arnald",
      "family": "Puy"
    },
    {
      "given": "Daniel",
      "family": "Albrecht"
    },
    {
      "given": "Andrea",
      "family": "Saltelli"
    }
  ],
  "container-title": "Reliability Engineering & System Safety",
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
  "URL": "https://doi.org/10.1016/j.ress.2020.107300",
  "DOI": "10.1016/j.ress.2020.107300"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ress.2020.107300`, arXiv `2203.00639`, OpenAlex `W3097926108`). Inspected registry bibliographic record, venue classification, and citation metadata (`65` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c575e6def2bf3ff002cb99a3ee4f2ea2e844548f436b891589ca2d0fe9af66c4`) are staged outside version control under gitignored `literature/downloads/metadata/piano-2020-variance-sensitivity-analysis.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
