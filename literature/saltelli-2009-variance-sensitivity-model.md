---
title: "Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index"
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
reference_key: "saltelli-2009-variance-sensitivity-model"
---
# Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index

This record registers and evaluates *Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Saltelli, A., Annoni, P., Azzini, I., Campolongo, F., Ratto, M., & Tarantola, S. (2010). *Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index*. Computer Physics Communications, *181*(2), 259-270. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.cpc.2009.09.018).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "saltelli-2009-variance-sensitivity-model",
  "type": "article-journal",
  "title": "Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index",
  "author": [
    {
      "given": "Andrea",
      "family": "Saltelli"
    },
    {
      "given": "Paola",
      "family": "Annoni"
    },
    {
      "given": "Ivano",
      "family": "Azzini"
    },
    {
      "given": "Francesca",
      "family": "Campolongo"
    },
    {
      "given": "Marco",
      "family": "Ratto"
    },
    {
      "given": "Stefano",
      "family": "Tarantola"
    }
  ],
  "container-title": "Computer Physics Communications",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.1016/j.cpc.2009.09.018",
  "DOI": "10.1016/j.cpc.2009.09.018",
  "volume": "181",
  "issue": "2",
  "page": "259-270"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.cpc.2009.09.018`, OpenAlex `W2088765131`). Inspected registry bibliographic record, venue classification, and citation metadata (`4592` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `20e6dc784ddc631df9110c9ef86efe20c9e8ddd827428c3362b7f2083d07fa7f`) are staged outside version control under gitignored `literature/downloads/metadata/saltelli-2009-variance-sensitivity-model.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Saltelli et al. (2010) benchmark comparison proving Jansen/Sobol estimator superiority on total effects. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
