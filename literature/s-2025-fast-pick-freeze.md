---
title: "Fast pick-freeze estimation of Sobol’ sensitivity maps using basis expansions"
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
reference_key: "s-2025-fast-pick-freeze"
---
# Fast pick-freeze estimation of Sobol’ sensitivity maps using basis expansions

This record registers and evaluates *Fast pick-freeze estimation of Sobol’ sensitivity maps using basis expansions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sáo, Y. T., Roustant, O., & de Freitas Maciel, G. (2025). *Fast pick-freeze estimation of Sobol’ sensitivity maps using basis expansions*. Reliability Engineering & System Safety. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ress.2025.111504).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "s-2025-fast-pick-freeze",
  "type": "article-journal",
  "title": "Fast pick-freeze estimation of Sobol\u2019 sensitivity maps using basis expansions",
  "author": [
    {
      "given": "Yuri Taglieri",
      "family": "S\u00e1o"
    },
    {
      "given": "Olivier",
      "family": "Roustant"
    },
    {
      "given": "Geraldo",
      "family": "de Freitas Maciel"
    }
  ],
  "container-title": "Reliability Engineering & System Safety",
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
  "URL": "https://doi.org/10.1016/j.ress.2025.111504",
  "DOI": "10.1016/j.ress.2025.111504"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ress.2025.111504`, arXiv `2412.08224`, OpenAlex `W4412981636`). Inspected registry bibliographic record, venue classification, and citation metadata (`12` recorded citations at verification). A verified local artifact (`application/pdf`, `3403750` bytes, SHA-256 `c6226dbdac5736b69363dbb2e7eeb330267d451d67dd2d171dc8174b20b87b8d`) and full registry metadata snapshot (SHA-256 `ac2320f50c7d426dad323b3145d8047532f1fb2bf297176322e1de53a8e96a48`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `15/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
