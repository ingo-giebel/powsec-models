---
title: "Efficient Computation of Sobol' Indices for Stochastic Models"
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
reference_key: "hart-2017-efficient-computation-sobol"
---
# Efficient Computation of Sobol' Indices for Stochastic Models

This record registers and evaluates *Efficient Computation of Sobol' Indices for Stochastic Models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hart, J., Alexanderian, A., & Gremaud, P. A. (2017). *Efficient Computation of Sobol' Indices for Stochastic Models*. SIAM Journal on Scientific Computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/16m106193x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hart-2017-efficient-computation-sobol",
  "type": "article-journal",
  "title": "Efficient Computation of Sobol' Indices for Stochastic Models",
  "author": [
    {
      "given": "Joseph",
      "family": "Hart"
    },
    {
      "given": "Alen",
      "family": "Alexanderian"
    },
    {
      "given": "Pierre A.",
      "family": "Gremaud"
    }
  ],
  "container-title": "SIAM Journal on Scientific Computing",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1137/16m106193x",
  "DOI": "10.1137/16m106193x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/16m106193x`, arXiv `1602.06218`, OpenAlex `W2280097266`). Inspected abstract and bibliographic scope (722 characters of registry abstract text; `66` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3496967` bytes, SHA-256 `28b15be2c9579f6bb91f4a2664cf63de4c59c3c4d44b4dca557b981465f347ba`) and full registry metadata snapshot (SHA-256 `f7238073e9c6b9d8b4ab713ec23a14586b2a1036a240727e77bc8a9d6e77eca1`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
