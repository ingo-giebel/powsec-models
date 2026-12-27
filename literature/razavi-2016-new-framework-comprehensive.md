---
title: "A new framework for comprehensive, robust, and efficient global sensitivity analysis: 1. Theory"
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
reference_key: "razavi-2016-new-framework-comprehensive"
---
# A new framework for comprehensive, robust, and efficient global sensitivity analysis: 1. Theory

This record registers and evaluates *A new framework for comprehensive, robust, and efficient global sensitivity analysis: 1. Theory* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Razavi, S., & Gupta, H. V. (2016). *A new framework for comprehensive, robust, and efficient global sensitivity analysis: 1. Theory*. Water Resources Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/2015wr017558).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "razavi-2016-new-framework-comprehensive",
  "type": "article-journal",
  "title": "A new framework for comprehensive, robust, and efficient global sensitivity analysis: 1. Theory",
  "author": [
    {
      "given": "Saman",
      "family": "Razavi"
    },
    {
      "given": "Hoshin V.",
      "family": "Gupta"
    }
  ],
  "container-title": "Water Resources Research",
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
  "URL": "https://doi.org/10.1002/2015wr017558",
  "DOI": "10.1002/2015wr017558"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/2015wr017558`, OpenAlex `W2209897355`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `234` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `05d2ca536dd4ecac68c4ea9b9327a83f3ec4ffa5e7c4506dfe93678698785453`) are staged outside version control under gitignored `literature/downloads/metadata/razavi-2016-new-framework-comprehensive.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
