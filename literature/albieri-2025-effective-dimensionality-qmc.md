---
title: "Effective Dimensionality Reduction for Greeks Computation Using Randomized QMC"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "albieri-2025-effective-dimensionality-qmc"
---
# Effective Dimensionality Reduction for Greeks Computation Using Randomized QMC

This record registers and evaluates *Effective Dimensionality Reduction for Greeks Computation Using Randomized QMC* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kucherenko, S. S., Albieri, L., Bianchetti, M., & Scoleri, S. (2025). *Effective Dimensionality Reduction for Greeks Computation Using Randomized QMC*. Wilmott. Retrieved December 7, 2026, from [primary source](https://doi.org/10.54946/wilm.12142).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "albieri-2025-effective-dimensionality-qmc",
  "type": "article-journal",
  "title": "Effective Dimensionality Reduction for Greeks Computation Using Randomized QMC",
  "author": [
    {
      "given": "Sergei S.",
      "family": "Kucherenko"
    },
    {
      "given": "Luca",
      "family": "Albieri"
    },
    {
      "given": "Marco",
      "family": "Bianchetti"
    },
    {
      "given": "Stefano",
      "family": "Scoleri"
    }
  ],
  "container-title": "Wilmott",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.54946/wilm.12142",
  "DOI": "10.54946/wilm.12142"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.54946/wilm.12142`, arXiv `2504.11576`, OpenAlex `W4409271029`). Inspected abstract and bibliographic scope (1027 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1514864` bytes, SHA-256 `70de3c4758b6134d5a7ff9603e5a51ffc91c1370ab8f9acb2399c2e8cc269c02`) and full registry metadata snapshot (SHA-256 `150a0f9d4c8e55c20815737e37122c878f84593f41d708a5323690870a37447b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
