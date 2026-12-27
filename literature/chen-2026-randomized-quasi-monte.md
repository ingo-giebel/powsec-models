---
title: "Randomized quasi-Monte Carlo and importance sampling for super-fast growing functions with applications to finance"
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
reference_key: "chen-2026-randomized-quasi-monte"
---
# Randomized quasi-Monte Carlo and importance sampling for super-fast growing functions with applications to finance

This record registers and evaluates *Randomized quasi-Monte Carlo and importance sampling for super-fast growing functions with applications to finance* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, J., Xu, Y., Du, J., & Wang, X. (2026). *Randomized quasi-Monte Carlo and importance sampling for super-fast growing functions with applications to finance*. Journal of Complexity. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jco.2026.102069).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2026-randomized-quasi-monte",
  "type": "article-journal",
  "title": "Randomized quasi-Monte Carlo and importance sampling for super-fast growing functions with applications to finance",
  "author": [
    {
      "given": "Jianlong",
      "family": "Chen"
    },
    {
      "given": "Yu",
      "family": "Xu"
    },
    {
      "given": "Jiarui",
      "family": "Du"
    },
    {
      "given": "Xiaoqun",
      "family": "Wang"
    }
  ],
  "container-title": "Journal of Complexity",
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
  "URL": "https://doi.org/10.1016/j.jco.2026.102069",
  "DOI": "10.1016/j.jco.2026.102069"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jco.2026.102069`, arXiv `2510.06705`, OpenAlex `W7168280231`). Inspected registry bibliographic record, venue classification, and citation metadata (`0` recorded citations at verification). A verified local artifact (`application/pdf`, `667229` bytes, SHA-256 `bda89f830542f0a332ede8a4aa602253866dad2ba06b8a1c918351cce5f8eef0`) and full registry metadata snapshot (SHA-256 `3a20f44660a8d615325ad33190b4ec301d8b04f6525629bba16f7ca367e1aec7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
