---
title: "On the distribution of points in a cube and the approximate evaluation of integrals"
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
reference_key: "sobol-1967-distribution-points-cube"
---
# On the distribution of points in a cube and the approximate evaluation of integrals

This record registers and evaluates *On the distribution of points in a cube and the approximate evaluation of integrals* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sobol, I. M. (1967). *On the distribution of points in a cube and the approximate evaluation of integrals*. USSR Computational Mathematics and Mathematical Physics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/0041-5553(67)90144-9).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sobol-1967-distribution-points-cube",
  "type": "article-journal",
  "title": "On the distribution of points in a cube and the approximate evaluation of integrals",
  "author": [
    {
      "given": "Ilya M.",
      "family": "Sobol"
    }
  ],
  "container-title": "USSR Computational Mathematics and Mathematical Physics",
  "issued": {
    "date-parts": [
      [
        1967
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
  "URL": "https://doi.org/10.1016/0041-5553(67)90144-9",
  "DOI": "10.1016/0041-5553(67)90144-9"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/0041-5553(67)90144-9`, OpenAlex `W2093625674`). Inspected registry bibliographic record, venue classification, and citation metadata (`3701` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `fd0cec1010a01fd2f35e920aea981c4c8ff8f337fd42ae04cd5262790baa46ea`) are staged outside version control under gitignored `literature/downloads/metadata/sobol-1967-distribution-points-cube.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Sobol (1967) foundational construction of low-discrepancy LP-tau / (t,s)-sequences over the unit hypercube. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
