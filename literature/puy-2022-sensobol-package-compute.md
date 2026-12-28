---
title: "sensobol: An R Package to Compute Variance-Based Sensitivity Indices"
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
reference_key: "puy-2022-sensobol-package-compute"
---
# sensobol: An R Package to Compute Variance-Based Sensitivity Indices

This record registers and evaluates *sensobol: An R Package to Compute Variance-Based Sensitivity Indices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Puy, A., Lo Piano, S., Saltelli, A., & Levin, S. A. (2022). *sensobol: An R Package to Compute Variance-Based Sensitivity Indices*. Journal of Statistical Software. Retrieved December 7, 2026, from [primary source](https://doi.org/10.18637/jss.v102.i05).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "puy-2022-sensobol-package-compute",
  "type": "article-journal",
  "title": "sensobol: An R Package to Compute Variance-Based Sensitivity Indices",
  "author": [
    {
      "given": "Arnald",
      "family": "Puy"
    },
    {
      "given": "Samuele",
      "family": "Lo Piano"
    },
    {
      "given": "Andrea",
      "family": "Saltelli"
    },
    {
      "given": "Simon A.",
      "family": "Levin"
    }
  ],
  "container-title": "Journal of Statistical Software",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.18637/jss.v102.i05",
  "DOI": "10.18637/jss.v102.i05"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.18637/jss.v102.i05`, arXiv `2101.10103`, OpenAlex `W3124553308`). Inspected abstract and bibliographic scope (778 characters of registry abstract text; `141` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `aad028c0aee872243cdbc717ed9062353577b1a79f556236e2e829eefe3e77a2`) are staged outside version control under gitignored `literature/downloads/metadata/puy-2022-sensobol-package-compute.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
