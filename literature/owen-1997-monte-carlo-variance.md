---
title: "Monte Carlo Variance of Scrambled Net Quadrature"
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
reference_key: "owen-1997-monte-carlo-variance"
---
# Monte Carlo Variance of Scrambled Net Quadrature

This record registers and evaluates *Monte Carlo Variance of Scrambled Net Quadrature* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Owen, A. B. (1997). *Monte Carlo Variance of Scrambled Net Quadrature*. SIAM Journal on Numerical Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/s0036142994277468).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "owen-1997-monte-carlo-variance",
  "type": "article-journal",
  "title": "Monte Carlo Variance of Scrambled Net Quadrature",
  "author": [
    {
      "given": "Art B.",
      "family": "Owen"
    }
  ],
  "container-title": "SIAM Journal on Numerical Analysis",
  "issued": {
    "date-parts": [
      [
        1997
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
  "URL": "https://doi.org/10.1137/s0036142994277468",
  "DOI": "10.1137/s0036142994277468"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/s0036142994277468`, OpenAlex `W2023711160`). Inspected abstract and bibliographic scope (1084 characters of registry abstract text; `358` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `dea42e015917b13e1d904084766e5b3e7b7672d08990fdd9fc21f3f6aebdfbd7`) are staged outside version control under gitignored `literature/downloads/metadata/owen-1997-monte-carlo-variance.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `91/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Owen (1997) SINUM exact Monte Carlo variance characterization of scrambled (t,m,s)-net quadrature without smooth-integrand assumptions. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
