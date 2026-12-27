---
title: "Sobol' Indices and Shapley Value"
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
reference_key: "owen-2014-sobol-indices-shapley"
---
# Sobol' Indices and Shapley Value

This record registers and evaluates *Sobol' Indices and Shapley Value* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Owen, A. B. (2014). *Sobol' Indices and Shapley Value*. SIAM/ASA Journal on Uncertainty Quantification. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/130936233).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "owen-2014-sobol-indices-shapley",
  "type": "article-journal",
  "title": "Sobol' Indices and Shapley Value",
  "author": [
    {
      "given": "Art B.",
      "family": "Owen"
    }
  ],
  "container-title": "SIAM/ASA Journal on Uncertainty Quantification",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.1137/130936233",
  "DOI": "10.1137/130936233"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/130936233`, OpenAlex `W2149426898`). Inspected abstract and bibliographic scope (1039 characters of registry abstract text; `407` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `25712155dfcfb857d203dddc3da6a01e00a8497ded323af5ce48d7d49463f56b`) are staged outside version control under gitignored `literature/downloads/metadata/owen-2014-sobol-indices-shapley.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Owen (2014) Shapley-value attribution reconciling variance allocation across dependent economic and financial risk factors. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
