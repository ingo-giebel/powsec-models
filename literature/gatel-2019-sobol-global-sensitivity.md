---
title: "Sobol Global Sensitivity Analysis of a Coupled Surface/Subsurface Water Flow and Reactive Solute Transfer Model on a Real Hillslope"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "gatel-2019-sobol-global-sensitivity"
---
# Sobol Global Sensitivity Analysis of a Coupled Surface/Subsurface Water Flow and Reactive Solute Transfer Model on a Real Hillslope

This record registers and evaluates *Sobol Global Sensitivity Analysis of a Coupled Surface/Subsurface Water Flow and Reactive Solute Transfer Model on a Real Hillslope* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gatel, L., Lauvernet, C., Carluer, N., Weill, S., & Paniconi, C. (2019). *Sobol Global Sensitivity Analysis of a Coupled Surface/Subsurface Water Flow and Reactive Solute Transfer Model on a Real Hillslope*. Water. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/w12010121).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gatel-2019-sobol-global-sensitivity",
  "type": "article-journal",
  "title": "Sobol Global Sensitivity Analysis of a Coupled Surface/Subsurface Water Flow and Reactive Solute Transfer Model on a Real Hillslope",
  "author": [
    {
      "given": "Laura",
      "family": "Gatel"
    },
    {
      "given": "Claire",
      "family": "Lauvernet"
    },
    {
      "given": "Nadia",
      "family": "Carluer"
    },
    {
      "given": "Sylvain",
      "family": "Weill"
    },
    {
      "given": "Claudio",
      "family": "Paniconi"
    }
  ],
  "container-title": "Water",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.3390/w12010121",
  "DOI": "10.3390/w12010121"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/w12010121`, OpenAlex `W2996910836`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `54` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `426cf1040f20cdf938b7ecab7c578b0d83965b70b95c69737540c4dd90f03c6e`) are staged outside version control under gitignored `literature/downloads/metadata/gatel-2019-sobol-global-sensitivity.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
