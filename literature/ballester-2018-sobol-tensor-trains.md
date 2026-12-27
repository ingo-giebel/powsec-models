---
title: "Sobol tensor trains for global sensitivity analysis"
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
reference_key: "ballester-2018-sobol-tensor-trains"
---
# Sobol tensor trains for global sensitivity analysis

This record registers and evaluates *Sobol tensor trains for global sensitivity analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ballester‐Ripoll, R., Paredes, E. G., & Pajarola, R. (2018). *Sobol tensor trains for global sensitivity analysis*. Reliability Engineering & System Safety. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ress.2018.11.007).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ballester-2018-sobol-tensor-trains",
  "type": "article-journal",
  "title": "Sobol tensor trains for global sensitivity analysis",
  "author": [
    {
      "given": "Rafael",
      "family": "Ballester\u2010Ripoll"
    },
    {
      "given": "Enrique G.",
      "family": "Paredes"
    },
    {
      "given": "Renato",
      "family": "Pajarola"
    }
  ],
  "container-title": "Reliability Engineering & System Safety",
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
  "URL": "https://doi.org/10.1016/j.ress.2018.11.007",
  "DOI": "10.1016/j.ress.2018.11.007"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ress.2018.11.007`, arXiv `1712.00233`, OpenAlex `W2772826596`). Inspected registry bibliographic record, venue classification, and citation metadata (`85` recorded citations at verification). A verified local artifact (`application/pdf`, `1182941` bytes, SHA-256 `d1afa203dfad8c3958aed0226aa196fca5deb141509c95644a50f2357b6c7dd3`) and full registry metadata snapshot (SHA-256 `f4ac291dd0e4fec0171e6ab8035ab7ea87bea7e1bdfa09f9318df9586554723d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
