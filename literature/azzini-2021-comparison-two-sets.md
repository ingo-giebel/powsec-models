---
title: "Comparison of two sets of Monte Carlo estimators of Sobol’ indices"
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
reference_key: "azzini-2021-comparison-two-sets"
---
# Comparison of two sets of Monte Carlo estimators of Sobol’ indices

This record registers and evaluates *Comparison of two sets of Monte Carlo estimators of Sobol’ indices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Azzini, I., Mara, T. A., & Rosati, R. (2021). *Comparison of two sets of Monte Carlo estimators of Sobol’ indices*. Environmental Modeling & Software. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.envsoft.2021.105167).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "azzini-2021-comparison-two-sets",
  "type": "article-journal",
  "title": "Comparison of two sets of Monte Carlo estimators of Sobol\u2019 indices",
  "author": [
    {
      "given": "Ivano",
      "family": "Azzini"
    },
    {
      "given": "Thierry A.",
      "family": "Mara"
    },
    {
      "given": "Rossana",
      "family": "Rosati"
    }
  ],
  "container-title": "Environmental Modeling & Software",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1016/j.envsoft.2021.105167",
  "DOI": "10.1016/j.envsoft.2021.105167"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.envsoft.2021.105167`, OpenAlex `W3193833728`). Inspected abstract and bibliographic scope (930 characters of registry abstract text; `60` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `67699995dd2421cf98b95f475968e67d6633b17160d67093d4f2a59ac2165719`) are staged outside version control under gitignored `literature/downloads/metadata/azzini-2021-comparison-two-sets.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
