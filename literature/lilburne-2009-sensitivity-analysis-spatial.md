---
title: "Sensitivity analysis of spatial models"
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
reference_key: "lilburne-2009-sensitivity-analysis-spatial"
---
# Sensitivity analysis of spatial models

This record registers and evaluates *Sensitivity analysis of spatial models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lilburne, L., & Tarantola, S. (2009). *Sensitivity analysis of spatial models*. International Journal of Geographical Information Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/13658810802094995).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lilburne-2009-sensitivity-analysis-spatial",
  "type": "article-journal",
  "title": "Sensitivity analysis of spatial models",
  "author": [
    {
      "given": "Linda",
      "family": "Lilburne"
    },
    {
      "given": "Stefano",
      "family": "Tarantola"
    }
  ],
  "container-title": "International Journal of Geographical Information Science",
  "issued": {
    "date-parts": [
      [
        2009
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
  "URL": "https://doi.org/10.1080/13658810802094995",
  "DOI": "10.1080/13658810802094995"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/13658810802094995`, OpenAlex `W2098363069`). Inspected abstract and bibliographic scope (1095 characters of registry abstract text; `330` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `72f61170f0a88a9d05db10fdf755b0ba9035d24787579df6485418bee6a972aa`) are staged outside version control under gitignored `literature/downloads/metadata/lilburne-2009-sensitivity-analysis-spatial.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
