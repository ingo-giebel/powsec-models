---
title: "QMCPy: A Python Framework for (Quasi-)Monte Carlo Algorithms"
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
reference_key: "sorokin-2026-qmcpy-python-framework"
---
# QMCPy: A Python Framework for (Quasi-)Monte Carlo Algorithms

This record registers and evaluates *QMCPy: A Python Framework for (Quasi-)Monte Carlo Algorithms* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sorokin, A. G., Hickernell, F. J., Choi, S. T., Rathinavel, J., Robbe, P., & Jain, A. (2026). *QMCPy: A Python Framework for (Quasi-)Monte Carlo Algorithms*. The Journal of Open Source Software. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21105/joss.09705).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sorokin-2026-qmcpy-python-framework",
  "type": "article-journal",
  "title": "QMCPy: A Python Framework for (Quasi-)Monte Carlo Algorithms",
  "author": [
    {
      "given": "Aleksei G.",
      "family": "Sorokin"
    },
    {
      "given": "Fred J.",
      "family": "Hickernell"
    },
    {
      "given": "Sou-Cheng Terrya",
      "family": "Choi"
    },
    {
      "given": "Jagadeeswaran",
      "family": "Rathinavel"
    },
    {
      "given": "Pieterjan",
      "family": "Robbe"
    },
    {
      "given": "Aadit",
      "family": "Jain"
    }
  ],
  "container-title": "The Journal of Open Source Software",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.21105/joss.09705",
  "DOI": "10.21105/joss.09705"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21105/joss.09705`, OpenAlex `W7124833502`). Inspected abstract and bibliographic scope (362 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `432151` bytes, SHA-256 `e2697568dba1e0b11eaf14be5b32739a66781837f67c33829a991ce5efc166b4`) and full registry metadata snapshot (SHA-256 `73c73aa103e97765daec37f6238e3a068d8914091b6702d09672d795cfd5fb26`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
