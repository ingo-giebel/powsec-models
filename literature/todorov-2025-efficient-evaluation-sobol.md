---
title: "Efficient Evaluation of Sobol’ Sensitivity Indices via Polynomial Lattice Rules and Modified Sobol’ Sequences"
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
reference_key: "todorov-2025-efficient-evaluation-sobol"
---
# Efficient Evaluation of Sobol’ Sensitivity Indices via Polynomial Lattice Rules and Modified Sobol’ Sequences

This record registers and evaluates *Efficient Evaluation of Sobol’ Sensitivity Indices via Polynomial Lattice Rules and Modified Sobol’ Sequences* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Todorov, V., & Zhivkov, P. (2025). *Efficient Evaluation of Sobol’ Sensitivity Indices via Polynomial Lattice Rules and Modified Sobol’ Sequences*. Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/math13213402).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "todorov-2025-efficient-evaluation-sobol",
  "type": "article-journal",
  "title": "Efficient Evaluation of Sobol\u2019 Sensitivity Indices via Polynomial Lattice Rules and Modified Sobol\u2019 Sequences",
  "author": [
    {
      "given": "Venelin",
      "family": "Todorov"
    },
    {
      "given": "Petar",
      "family": "Zhivkov"
    }
  ],
  "container-title": "Mathematics",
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
  "URL": "https://doi.org/10.3390/math13213402",
  "DOI": "10.3390/math13213402"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/math13213402`, OpenAlex `W4415570007`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `14` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `20b7ed74c4bafe3e585190ae122e61aa59bcfc8d754e6d2ad3a78b8c6242c2e2`) are staged outside version control under gitignored `literature/downloads/metadata/todorov-2025-efficient-evaluation-sobol.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
