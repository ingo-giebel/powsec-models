---
title: "Adaptive use of replicated Latin Hypercube Designs for computing Sobol’ sensitivity indices"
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
reference_key: "damblin-2021-adaptive-use-replicated"
---
# Adaptive use of replicated Latin Hypercube Designs for computing Sobol’ sensitivity indices

This record registers and evaluates *Adaptive use of replicated Latin Hypercube Designs for computing Sobol’ sensitivity indices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Damblin, G., & Ghione, A. (2021). *Adaptive use of replicated Latin Hypercube Designs for computing Sobol’ sensitivity indices*. Reliability Engineering & System Safety. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ress.2021.107507).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "damblin-2021-adaptive-use-replicated",
  "type": "article-journal",
  "title": "Adaptive use of replicated Latin Hypercube Designs for computing Sobol\u2019 sensitivity indices",
  "author": [
    {
      "given": "Guillaume",
      "family": "Damblin"
    },
    {
      "given": "Alberto",
      "family": "Ghione"
    }
  ],
  "container-title": "Reliability Engineering & System Safety",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1016/j.ress.2021.107507",
  "DOI": "10.1016/j.ress.2021.107507"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ress.2021.107507`, arXiv `2103.09572`, OpenAlex `W3129234675`). Inspected registry bibliographic record, venue classification, and citation metadata (`24` recorded citations at verification). A verified local artifact (`application/pdf`, `817420` bytes, SHA-256 `82707b610b94fb88bfcc408f8452340a601a526090cadab2163297541d133bb8`) and full registry metadata snapshot (SHA-256 `6e0473bc3b2612e7723b7a503d9395a24a1d48c2f529f95541773216e9618528`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
