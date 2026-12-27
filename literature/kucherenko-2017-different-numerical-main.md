---
title: "Different numerical estimators for main effect global sensitivity indices"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "kucherenko-2017-different-numerical-main"
---
# Different numerical estimators for main effect global sensitivity indices

This record registers and evaluates *Different numerical estimators for main effect global sensitivity indices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kucherenko, S. S., & Song, S. (2017). *Different numerical estimators for main effect global sensitivity indices*. Reliability Engineering & System Safety. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ress.2017.04.003).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kucherenko-2017-different-numerical-main",
  "type": "article-journal",
  "title": "Different numerical estimators for main effect global sensitivity indices",
  "author": [
    {
      "given": "Sergei S.",
      "family": "Kucherenko"
    },
    {
      "given": "Shufang",
      "family": "Song"
    }
  ],
  "container-title": "Reliability Engineering & System Safety",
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
  "URL": "https://doi.org/10.1016/j.ress.2017.04.003",
  "DOI": "10.1016/j.ress.2017.04.003"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ress.2017.04.003`, arXiv `1606.00770`, OpenAlex `W2962811482`). Inspected registry bibliographic record, venue classification, and citation metadata (`74` recorded citations at verification). A verified local artifact (`application/pdf`, `1127554` bytes, SHA-256 `23c0883181e8216cab97a55324f109a88a9a394d8d54319213740af6d797a441`) and full registry metadata snapshot (SHA-256 `07b5cf7014948c790bfd3098a9e335b118430ce68569d57eaeca53f45606b2ca`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Conference provenance: the UNCECOMP 2015 proceedings edition *Comparison of Different Numerical Estimators for Main Effect Global Sensitivity Indices* (DOI `10.7712/120215.4296.648`) was screened as a duplicate conference edition and merged into this archival journal record, so the corpus counts the work once.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
