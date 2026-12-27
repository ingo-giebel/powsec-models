---
title: "Stochastic Simulation: Algorithms and Analysis"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "asmussen-2007-stochastic-simulation"
---
# Stochastic Simulation: Algorithms and Analysis

This record registers and evaluates *Stochastic Simulation: Algorithms and Analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Asmussen, S., & Glynn, P. W. (2007). *Stochastic Simulation: Algorithms and Analysis*. Applications of mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-0-387-69033-9).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "asmussen-2007-stochastic-simulation",
  "type": "book",
  "title": "Stochastic Simulation: Algorithms and Analysis",
  "author": [
    {
      "given": "S\u00f8ren",
      "family": "Asmussen"
    },
    {
      "given": "Peter W.",
      "family": "Glynn"
    }
  ],
  "container-title": "Applications of mathematics",
  "issued": {
    "date-parts": [
      [
        2007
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
  "URL": "https://doi.org/10.1007/978-0-387-69033-9",
  "DOI": "10.1007/978-0-387-69033-9"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-0-387-69033-9`, OpenAlex `W242065599`). Inspected registry bibliographic record, venue classification, and citation metadata (`1545` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `2aee78b5ed7ae00ea8b076752a673ada3b08f76cad6f6e29a8b1080962fd843e`) are staged outside version control under gitignored `literature/downloads/metadata/asmussen-2007-stochastic-simulation.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Asmussen & Glynn (2007) rigorous mathematical reference on rare-event stochastic simulation, variance reduction, regenerative output analysis, and SDE discretization. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
