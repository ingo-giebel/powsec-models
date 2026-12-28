---
title: "Global sensitivity analysis of stochastic computer models with joint metamodels"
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
reference_key: "marrel-2011-global-sensitivity-analysis"
---
# Global sensitivity analysis of stochastic computer models with joint metamodels

This record registers and evaluates *Global sensitivity analysis of stochastic computer models with joint metamodels* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Marrel, A., Iooss, B., Da Veiga, S., & Ribatet, M. (2011). *Global sensitivity analysis of stochastic computer models with joint metamodels*. Statistics and Computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s11222-011-9274-8).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "marrel-2011-global-sensitivity-analysis",
  "type": "article-journal",
  "title": "Global sensitivity analysis of stochastic computer models with joint metamodels",
  "author": [
    {
      "given": "Amandine",
      "family": "Marrel"
    },
    {
      "given": "Bertrand",
      "family": "Iooss"
    },
    {
      "given": "S\u00e9bastien",
      "family": "Da Veiga"
    },
    {
      "given": "Mathieu",
      "family": "Ribatet"
    }
  ],
  "container-title": "Statistics and Computing",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://doi.org/10.1007/s11222-011-9274-8",
  "DOI": "10.1007/s11222-011-9274-8"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s11222-011-9274-8`, arXiv `0802.0443`, OpenAlex `W1963591457`). Inspected registry bibliographic record, venue classification, and citation metadata (`176` recorded citations at verification). A verified local artifact (`application/pdf`, `855212` bytes, SHA-256 `a17c9794a21f7972c4b9428ed09f8e3a27fef9d2be8f770e2884c4ad0a7d3b07`) and full registry metadata snapshot (SHA-256 `b36368f33f28c6245dfff1e2f25c842f040558fcb4e92734a110e38df68582e5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
