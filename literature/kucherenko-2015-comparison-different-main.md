---
title: "COMPARISON OF DIFFERENT NUMERICAL ESTIMATORS FOR MAIN EFFECT GLOBAL SENSITIVITY INDICES"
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
reference_key: "kucherenko-2015-comparison-different-main"
---
# COMPARISON OF DIFFERENT NUMERICAL ESTIMATORS FOR MAIN EFFECT GLOBAL SENSITIVITY INDICES

This record registers and evaluates *COMPARISON OF DIFFERENT NUMERICAL ESTIMATORS FOR MAIN EFFECT GLOBAL SENSITIVITY INDICES* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kucherenko, S. S., & Song, S. (2015). *COMPARISON OF DIFFERENT NUMERICAL ESTIMATORS FOR MAIN EFFECT GLOBAL SENSITIVITY INDICES*. UNCECOMP Proceedings. Retrieved December 7, 2026, from [primary source](https://doi.org/10.7712/120215.4296.648).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kucherenko-2015-comparison-different-main",
  "type": "article-journal",
  "title": "COMPARISON OF DIFFERENT NUMERICAL ESTIMATORS FOR MAIN EFFECT GLOBAL SENSITIVITY INDICES",
  "author": [
    {
      "given": "Sergei S.",
      "family": "Kucherenko"
    },
    {
      "given": "Shufang",
      "family": "Song"
    }
  ],
  "container-title": "UNCECOMP Proceedings",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.7712/120215.4296.648",
  "DOI": "10.7712/120215.4296.648"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.7712/120215.4296.648`, OpenAlex `W2601247127`). Inspected abstract and bibliographic scope (912 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1127780` bytes, SHA-256 `bbf7c44abc80ae01ac28db99eb5649941d029b9f2e20aed51eed74ce97072b40`) and full registry metadata snapshot (SHA-256 `bba7265be80bbf94865357c46799cb0329d0c15f2e46c58bec65ac72cfb986e1`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
