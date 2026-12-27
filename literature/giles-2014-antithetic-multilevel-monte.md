---
title: "Antithetic multilevel Monte Carlo estimation for multi-dimensional SDEs without Lévy area simulation"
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
reference_key: "giles-2014-antithetic-multilevel-monte"
---
# Antithetic multilevel Monte Carlo estimation for multi-dimensional SDEs without Lévy area simulation

This record registers and evaluates *Antithetic multilevel Monte Carlo estimation for multi-dimensional SDEs without Lévy area simulation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Giles, M. B., & Szpruch, L. (2014). *Antithetic multilevel Monte Carlo estimation for multi-dimensional SDEs without Lévy area simulation*. The Annals of Applied Probability. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1214/13-aap957).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "giles-2014-antithetic-multilevel-monte",
  "type": "article-journal",
  "title": "Antithetic multilevel Monte Carlo estimation for multi-dimensional SDEs without L\u00e9vy area simulation",
  "author": [
    {
      "given": "Michael B.",
      "family": "Giles"
    },
    {
      "given": "Lukasz",
      "family": "Szpruch"
    }
  ],
  "container-title": "The Annals of Applied Probability",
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
  "URL": "https://doi.org/10.1214/13-aap957",
  "DOI": "10.1214/13-aap957"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1214/13-aap957`, arXiv `1202.6283`, OpenAlex `W2039393861`). Inspected abstract and bibliographic scope (1091 characters of registry abstract text; `148` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `456476` bytes, SHA-256 `2386893b55c850aa090977b7584628e4c68f1ba03bd59df50d2be100746489d2`) and full registry metadata snapshot (SHA-256 `27b796fbcd42301fb60bf427d3e7d5497d0619aa2b3093f0eb289b04fa5ddf47`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
