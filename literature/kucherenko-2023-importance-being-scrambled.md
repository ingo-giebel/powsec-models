---
title: "The importance of being scrambled: supercharged quasi-Monte Carlo"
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
reference_key: "kucherenko-2023-importance-being-scrambled"
---
# The importance of being scrambled: supercharged quasi-Monte Carlo

This record registers and evaluates *The importance of being scrambled: supercharged quasi-Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kucherenko, S. S., & Hok, J. (2023). *The importance of being scrambled: supercharged quasi-Monte Carlo*. The Journal of Risk. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21314/jor.2023.008).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kucherenko-2023-importance-being-scrambled",
  "type": "article-journal",
  "title": "The importance of being scrambled: supercharged quasi-Monte Carlo",
  "author": [
    {
      "given": "Sergei S.",
      "family": "Kucherenko"
    },
    {
      "given": "Julien",
      "family": "Hok"
    }
  ],
  "container-title": "The Journal of Risk",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.21314/jor.2023.008",
  "DOI": "10.21314/jor.2023.008"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21314/jor.2023.008`, arXiv `2210.16548`, OpenAlex `W4386488965`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `833571` bytes, SHA-256 `849e577faca20f5387b8aba78ddff31d4c02c8f02c39d0d8c17633cb5c2e57fc`) and full registry metadata snapshot (SHA-256 `6512ae32e252349f791acb9ab4c87aeb617d63b10749c84031e77f55877102aa`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
