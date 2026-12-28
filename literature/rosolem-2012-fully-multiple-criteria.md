---
title: "A fully multiple‐criteria implementation of the Sobol′ method for parameter sensitivity analysis"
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
reference_key: "rosolem-2012-fully-multiple-criteria"
---
# A fully multiple‐criteria implementation of the Sobol′ method for parameter sensitivity analysis

This record registers and evaluates *A fully multiple‐criteria implementation of the Sobol′ method for parameter sensitivity analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Rosolem, R., Gupta, H. V., Shuttleworth, W. J., Zeng, X., & de Gonçalves, L. G. (2012). *A fully multiple‐criteria implementation of the Sobol′ method for parameter sensitivity analysis*. Journal of Geophysical Research Atmospheres. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1029/2011jd016355).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "rosolem-2012-fully-multiple-criteria",
  "type": "article-journal",
  "title": "A fully multiple\u2010criteria implementation of the Sobol\u2032 method for parameter sensitivity analysis",
  "author": [
    {
      "given": "Rafael",
      "family": "Rosolem"
    },
    {
      "given": "Hoshin V.",
      "family": "Gupta"
    },
    {
      "given": "William James",
      "family": "Shuttleworth"
    },
    {
      "given": "Xubin",
      "family": "Zeng"
    },
    {
      "given": "Luis Gustavo",
      "family": "de Gon\u00e7alves"
    }
  ],
  "container-title": "Journal of Geophysical Research Atmospheres",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://doi.org/10.1029/2011jd016355",
  "DOI": "10.1029/2011jd016355"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1029/2011jd016355`, OpenAlex `W1579788486`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `165` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `78506cb6fe351f6e173b0ad83ed7cb33e29c0a5cb4a515c9339b72b3a8f97e58`) are staged outside version control under gitignored `literature/downloads/metadata/rosolem-2012-fully-multiple-criteria.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
