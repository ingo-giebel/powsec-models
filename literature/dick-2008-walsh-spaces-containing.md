---
title: "Walsh Spaces Containing Smooth Functions and Quasi–Monte Carlo Rules of Arbitrary High Order"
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
reference_key: "dick-2008-walsh-spaces-containing"
---
# Walsh Spaces Containing Smooth Functions and Quasi–Monte Carlo Rules of Arbitrary High Order

This record registers and evaluates *Walsh Spaces Containing Smooth Functions and Quasi–Monte Carlo Rules of Arbitrary High Order* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dick, J. (2008). *Walsh Spaces Containing Smooth Functions and Quasi–Monte Carlo Rules of Arbitrary High Order*. SIAM Journal on Numerical Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/060666639).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "dick-2008-walsh-spaces-containing",
  "type": "article-journal",
  "title": "Walsh Spaces Containing Smooth Functions and Quasi\u2013Monte Carlo Rules of Arbitrary High Order",
  "author": [
    {
      "given": "Josef",
      "family": "Dick"
    }
  ],
  "container-title": "SIAM Journal on Numerical Analysis",
  "issued": {
    "date-parts": [
      [
        2008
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
  "URL": "https://doi.org/10.1137/060666639",
  "DOI": "10.1137/060666639"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/060666639`, arXiv `1304.0328`, OpenAlex `W2014551121`). Inspected abstract and bibliographic scope (773 characters of registry abstract text; `162` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `434340` bytes, SHA-256 `bd4bf1319d00561e049028a61f6cab7161c5c28edb20ac3828820535bd018da7`) and full registry metadata snapshot (SHA-256 `0d1af59ea6df5ff99bf03b56b731d27c49d023b00485de5c5b0d1460870271c6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
