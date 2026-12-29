---
title: "Confidence Intervals for Randomized Quasi-Monte Carlo Estimators"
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
reference_key: "l-2023-confidence-intervals-randomized"
---
# Confidence Intervals for Randomized Quasi-Monte Carlo Estimators

This record registers and evaluates *Confidence Intervals for Randomized Quasi-Monte Carlo Estimators* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

L’Ecuyer, P., Nakayama, M. K., Owen, A. B., & Tuffin, B. (2023). *Confidence Intervals for Randomized Quasi-Monte Carlo Estimators*. Winter Simulation Conference. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/wsc60868.2023.10408613).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "l-2023-confidence-intervals-randomized",
  "type": "paper-conference",
  "title": "Confidence Intervals for Randomized Quasi-Monte Carlo Estimators",
  "author": [
    {
      "given": "Pierre",
      "family": "L\u2019Ecuyer"
    },
    {
      "given": "Marvin K.",
      "family": "Nakayama"
    },
    {
      "given": "Art B.",
      "family": "Owen"
    },
    {
      "given": "Bruno",
      "family": "Tuffin"
    }
  ],
  "container-title": "Winter Simulation Conference",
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
  "URL": "https://doi.org/10.1109/wsc60868.2023.10408613",
  "DOI": "10.1109/wsc60868.2023.10408613"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/wsc60868.2023.10408613`, OpenAlex `W4391382084`). Inspected abstract and bibliographic scope (905 characters of registry abstract text; `29` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `9b395ece5bc14ca1474b4e2b8b1d77a8bed9ee94079dde1a3f4a53b33a0c51e0`) are staged outside version control under gitignored `literature/downloads/metadata/l-2023-confidence-intervals-randomized.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
