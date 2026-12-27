---
title: "Population Quasi-Monte Carlo"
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
reference_key: "huang-2022-population-quasi-monte"
---
# Population Quasi-Monte Carlo

This record registers and evaluates *Population Quasi-Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Huang, C., Joseph, V. R., & Mak, S. (2022). *Population Quasi-Monte Carlo*. Journal of Computational and Graphical Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/10618600.2022.2034637).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "huang-2022-population-quasi-monte",
  "type": "article-journal",
  "title": "Population Quasi-Monte Carlo",
  "author": [
    {
      "given": "Chaofan",
      "family": "Huang"
    },
    {
      "given": "V. Roshan",
      "family": "Joseph"
    },
    {
      "given": "Simon",
      "family": "Mak"
    }
  ],
  "container-title": "Journal of Computational and Graphical Statistics",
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
  "URL": "https://doi.org/10.1080/10618600.2022.2034637",
  "DOI": "10.1080/10618600.2022.2034637"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/10618600.2022.2034637`, arXiv `2012.13769`, OpenAlex `W4210763369`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `7` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2192918` bytes, SHA-256 `81d6afaa8ab910bed1515ff41bfaf19d09029f169f80b9a6011d92c08849bb13`) and full registry metadata snapshot (SHA-256 `86cb6cab7befc321604f576b7637f98646bd02eb692abb6d5fe383317f31ef86`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
