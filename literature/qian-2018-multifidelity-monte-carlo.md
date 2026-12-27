---
title: "Multifidelity Monte Carlo Estimation of Variance and Sensitivity Indices"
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
reference_key: "qian-2018-multifidelity-monte-carlo"
---
# Multifidelity Monte Carlo Estimation of Variance and Sensitivity Indices

This record registers and evaluates *Multifidelity Monte Carlo Estimation of Variance and Sensitivity Indices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Qian, E., Peherstorfer, B., O’Malley, D., Vesselinov, V. V., & Willcox, K. E. (2018). *Multifidelity Monte Carlo Estimation of Variance and Sensitivity Indices*. SIAM/ASA Journal on Uncertainty Quantification. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/17m1151006).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "qian-2018-multifidelity-monte-carlo",
  "type": "article-journal",
  "title": "Multifidelity Monte Carlo Estimation of Variance and Sensitivity Indices",
  "author": [
    {
      "given": "Elizabeth",
      "family": "Qian"
    },
    {
      "given": "Benjamin",
      "family": "Peherstorfer"
    },
    {
      "given": "Daniel",
      "family": "O\u2019Malley"
    },
    {
      "given": "Velimir V.",
      "family": "Vesselinov"
    },
    {
      "given": "Karen E.",
      "family": "Willcox"
    }
  ],
  "container-title": "SIAM/ASA Journal on Uncertainty Quantification",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1137/17m1151006",
  "DOI": "10.1137/17m1151006"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/17m1151006`, OpenAlex `W2803535874`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `98` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ba2a0e0f58529e5f9b48378fc616e8a777c64e99b2e67bc6c8d10b3d5565a01c`) are staged outside version control under gitignored `literature/downloads/metadata/qian-2018-multifidelity-monte-carlo.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
