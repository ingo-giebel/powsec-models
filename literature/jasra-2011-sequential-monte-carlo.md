---
title: "Sequential Monte Carlo Methods for Option Pricing"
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
reference_key: "jasra-2011-sequential-monte-carlo"
---
# Sequential Monte Carlo Methods for Option Pricing

This record registers and evaluates *Sequential Monte Carlo Methods for Option Pricing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jasra, A., & Del Moral, P. (2011). *Sequential Monte Carlo Methods for Option Pricing*. Stochastic Analysis and Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/07362994.2011.548993).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jasra-2011-sequential-monte-carlo",
  "type": "article-journal",
  "title": "Sequential Monte Carlo Methods for Option Pricing",
  "author": [
    {
      "given": "Ajay",
      "family": "Jasra"
    },
    {
      "given": "Pierre",
      "family": "Del Moral"
    }
  ],
  "container-title": "Stochastic Analysis and Applications",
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
  "URL": "https://doi.org/10.1080/07362994.2011.548993",
  "DOI": "10.1080/07362994.2011.548993"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/07362994.2011.548993`, arXiv `1005.4797`, OpenAlex `W2038064624`). Inspected abstract and bibliographic scope (1037 characters of registry abstract text; `42` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `315142` bytes, SHA-256 `988d1684e885520d923c52b43041d97a6ed44bb6d90614da7c1f4180590e0e77`) and full registry metadata snapshot (SHA-256 `5a161787a85e4e893064df1a2421526f73b0ee837e8a5507804ead43fd2f70ce`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
