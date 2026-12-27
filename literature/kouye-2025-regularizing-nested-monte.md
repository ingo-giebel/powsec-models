---
title: "REGULARIZING NESTED MONTE CARLO SOBOL' INDEX ESTIMATORS TO BALANCE THE TRADE-OFF BETWEEN EXPLORATIONS AND REPETITIONS IN GLOBAL SENSITIVITY ANALYSIS OF STOCHASTIC MODELS"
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
reference_key: "kouye-2025-regularizing-nested-monte"
---
# REGULARIZING NESTED MONTE CARLO SOBOL' INDEX ESTIMATORS TO BALANCE THE TRADE-OFF BETWEEN EXPLORATIONS AND REPETITIONS IN GLOBAL SENSITIVITY ANALYSIS OF STOCHASTIC MODELS

This record registers and evaluates *REGULARIZING NESTED MONTE CARLO SOBOL' INDEX ESTIMATORS TO BALANCE THE TRADE-OFF BETWEEN EXPLORATIONS AND REPETITIONS IN GLOBAL SENSITIVITY ANALYSIS OF STOCHASTIC MODELS* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kouye, H. M., & Mazo, G. (2025). *REGULARIZING NESTED MONTE CARLO SOBOL' INDEX ESTIMATORS TO BALANCE THE TRADE-OFF BETWEEN EXPLORATIONS AND REPETITIONS IN GLOBAL SENSITIVITY ANALYSIS OF STOCHASTIC MODELS*. International Journal for Uncertainty Quantification. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1615/int.j.uncertaintyquantification.2025054175).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kouye-2025-regularizing-nested-monte",
  "type": "article-journal",
  "title": "REGULARIZING NESTED MONTE CARLO SOBOL' INDEX ESTIMATORS TO BALANCE THE TRADE-OFF BETWEEN EXPLORATIONS AND REPETITIONS IN GLOBAL SENSITIVITY ANALYSIS OF STOCHASTIC MODELS",
  "author": [
    {
      "given": "Henri Mermoz",
      "family": "Kouye"
    },
    {
      "given": "Gildas",
      "family": "Mazo"
    }
  ],
  "container-title": "International Journal for Uncertainty Quantification",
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
  "URL": "https://doi.org/10.1615/int.j.uncertaintyquantification.2025054175",
  "DOI": "10.1615/int.j.uncertaintyquantification.2025054175"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1615/int.j.uncertaintyquantification.2025054175`, arXiv `2210.08807`, OpenAlex `W4306802356`). Inspected abstract and bibliographic scope (1124 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `318656` bytes, SHA-256 `b8a161a90c7967e3f839cc244405d086c65606ebcb35a4fcc30283e0c20191a4`) and full registry metadata snapshot (SHA-256 `a049e2f5d0f315d20a7f3cca9de9278d8b5b9e38fe0608ef32a89f587c93e914`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
