---
title: "Global Sensitivity Analysis for Optimization with Variable Selection"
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
reference_key: "spagnol-2019-global-sensitivity-analysis"
---
# Global Sensitivity Analysis for Optimization with Variable Selection

This record registers and evaluates *Global Sensitivity Analysis for Optimization with Variable Selection* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Spagnol, A., Le Riche, R., & Da Veiga, S. (2019). *Global Sensitivity Analysis for Optimization with Variable Selection*. SIAM/ASA Journal on Uncertainty Quantification. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/18m1167978).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "spagnol-2019-global-sensitivity-analysis",
  "type": "article-journal",
  "title": "Global Sensitivity Analysis for Optimization with Variable Selection",
  "author": [
    {
      "given": "Adrien",
      "family": "Spagnol"
    },
    {
      "given": "Rodolphe",
      "family": "Le Riche"
    },
    {
      "given": "S\u00e9bastien",
      "family": "Da Veiga"
    }
  ],
  "container-title": "SIAM/ASA Journal on Uncertainty Quantification",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1137/18m1167978",
  "DOI": "10.1137/18m1167978"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/18m1167978`, arXiv `1811.04646`, OpenAlex `W2951769871`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `66` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1770131` bytes, SHA-256 `f81522636fc458c23f424d5263c7ffc8ebb1954103c36b3058a696bd858cb779`) and full registry metadata snapshot (SHA-256 `c1a10168dc453af1a3d55a9c8163380ddfc461397a01e549c63e646859dd194c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
