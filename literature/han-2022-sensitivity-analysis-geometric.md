---
title: "Sensitivity analysis of geometric error for a novel slide grinder based on improved Sobol method and its application"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "han-2022-sensitivity-analysis-geometric"
---
# Sensitivity analysis of geometric error for a novel slide grinder based on improved Sobol method and its application

This record registers and evaluates *Sensitivity analysis of geometric error for a novel slide grinder based on improved Sobol method and its application* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Han, J., Wang, L., Ma, F., Ge, Z., Wang, D., & Li, X. (2022). *Sensitivity analysis of geometric error for a novel slide grinder based on improved Sobol method and its application*. The International Journal of Advanced Manufacturing Technology. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s00170-022-09777-x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "han-2022-sensitivity-analysis-geometric",
  "type": "article-journal",
  "title": "Sensitivity analysis of geometric error for a novel slide grinder based on improved Sobol method and its application",
  "author": [
    {
      "given": "Jihui",
      "family": "Han"
    },
    {
      "given": "Liping",
      "family": "Wang"
    },
    {
      "given": "Fengju",
      "family": "Ma"
    },
    {
      "given": "Ziyang",
      "family": "Ge"
    },
    {
      "given": "Dong",
      "family": "Wang"
    },
    {
      "given": "Xuekun",
      "family": "Li"
    }
  ],
  "container-title": "The International Journal of Advanced Manufacturing Technology",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1007/s00170-022-09777-x",
  "DOI": "10.1007/s00170-022-09777-x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s00170-022-09777-x`, OpenAlex `W4286209583`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `23` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4151175` bytes, SHA-256 `90777719aa0af8540f5b240414f3f37af30443def2fda9edab223f7848afed97`) and full registry metadata snapshot (SHA-256 `d4a93a61acdea8d6870243464341b913a5231241ef1d13a362bef11ff8df9095`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
