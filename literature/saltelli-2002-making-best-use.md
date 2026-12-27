---
title: "Making best use of model evaluations to compute sensitivity indices"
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
reference_key: "saltelli-2002-making-best-use"
---
# Making best use of model evaluations to compute sensitivity indices

This record registers and evaluates *Making best use of model evaluations to compute sensitivity indices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Saltelli, A. (2002). *Making best use of model evaluations to compute sensitivity indices*. Computer Physics Communications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/s0010-4655(02)00280-1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "saltelli-2002-making-best-use",
  "type": "article-journal",
  "title": "Making best use of model evaluations to compute sensitivity indices",
  "author": [
    {
      "given": "Andrea",
      "family": "Saltelli"
    }
  ],
  "container-title": "Computer Physics Communications",
  "issued": {
    "date-parts": [
      [
        2002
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
  "URL": "https://doi.org/10.1016/s0010-4655(02)00280-1",
  "DOI": "10.1016/s0010-4655(02)00280-1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/s0010-4655(02)00280-1`, OpenAlex `W2029767409`). Inspected registry bibliographic record, venue classification, and citation metadata (`2786` recorded citations at verification). A verified local artifact (`application/pdf`, `319447` bytes, SHA-256 `715cf56ca26e82946945d0fc224888a67c03041b9ffa96bddc1e352b572d5071`) and full registry metadata snapshot (SHA-256 `9648d57fe8b6ef029edabf703a4a6af9af35d356ac436d6bcabde38783617071`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Saltelli (2002) efficient matrix design for simultaneous first- and total-order Sobol indices. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
