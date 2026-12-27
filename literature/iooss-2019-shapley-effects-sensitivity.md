---
title: "SHAPLEY EFFECTS FOR SENSITIVITY ANALYSIS WITH CORRELATED INPUTS: COMPARISONS WITH SOBOL' INDICES, NUMERICAL ESTIMATION AND APPLICATIONS"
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
reference_key: "iooss-2019-shapley-effects-sensitivity"
---
# SHAPLEY EFFECTS FOR SENSITIVITY ANALYSIS WITH CORRELATED INPUTS: COMPARISONS WITH SOBOL' INDICES, NUMERICAL ESTIMATION AND APPLICATIONS

This record registers and evaluates *SHAPLEY EFFECTS FOR SENSITIVITY ANALYSIS WITH CORRELATED INPUTS: COMPARISONS WITH SOBOL' INDICES, NUMERICAL ESTIMATION AND APPLICATIONS* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Iooss, B., & Prieur, C. (2019). *SHAPLEY EFFECTS FOR SENSITIVITY ANALYSIS WITH CORRELATED INPUTS: COMPARISONS WITH SOBOL' INDICES, NUMERICAL ESTIMATION AND APPLICATIONS*. International Journal for Uncertainty Quantification. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1615/int.j.uncertaintyquantification.2019028372).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "iooss-2019-shapley-effects-sensitivity",
  "type": "article-journal",
  "title": "SHAPLEY EFFECTS FOR SENSITIVITY ANALYSIS WITH CORRELATED INPUTS: COMPARISONS WITH SOBOL' INDICES, NUMERICAL ESTIMATION AND APPLICATIONS",
  "author": [
    {
      "given": "Bertrand",
      "family": "Iooss"
    },
    {
      "given": "Cl\u00e9mentine",
      "family": "Prieur"
    }
  ],
  "container-title": "International Journal for Uncertainty Quantification",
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
  "URL": "https://doi.org/10.1615/int.j.uncertaintyquantification.2019028372",
  "DOI": "10.1615/int.j.uncertaintyquantification.2019028372"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1615/int.j.uncertaintyquantification.2019028372`, arXiv `1707.01334`, OpenAlex `W2731110410`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `149` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `776473` bytes, SHA-256 `57b87aaa3447d84fa4bdc5413353d79f86bdfde7526b149cbac3b7956d30dc14`) and full registry metadata snapshot (SHA-256 `62e4f60d65459df2d4b0633bf1ba8a3d3d124753eb8dc9ef0624d2ff9732fdbe`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
