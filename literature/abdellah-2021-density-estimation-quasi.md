---
title: "Density Estimation by Randomized Quasi-Monte Carlo"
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
reference_key: "abdellah-2021-density-estimation-quasi"
---
# Density Estimation by Randomized Quasi-Monte Carlo

This record registers and evaluates *Density Estimation by Randomized Quasi-Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ben Abdellah, A., L’Ecuyer, P., Owen, A. B., & Puchhammer, F. (2021). *Density Estimation by Randomized Quasi-Monte Carlo*. SIAM/ASA Journal on Uncertainty Quantification. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/19m1259213).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "abdellah-2021-density-estimation-quasi",
  "type": "article-journal",
  "title": "Density Estimation by Randomized Quasi-Monte Carlo",
  "author": [
    {
      "given": "Amal",
      "family": "Ben Abdellah"
    },
    {
      "given": "Pierre",
      "family": "L\u2019Ecuyer"
    },
    {
      "given": "Art B.",
      "family": "Owen"
    },
    {
      "given": "Florian",
      "family": "Puchhammer"
    }
  ],
  "container-title": "SIAM/ASA Journal on Uncertainty Quantification",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1137/19m1259213",
  "DOI": "10.1137/19m1259213"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/19m1259213`, arXiv `1807.06133`, OpenAlex `W2883093498`). Inspected abstract and bibliographic scope (1021 characters of registry abstract text; `17` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `329272` bytes, SHA-256 `55b781a77bc30d874371e88eb47d78e16f37390e648ba9d97888e1456d9bf892`) and full registry metadata snapshot (SHA-256 `fc167657926a387027416f1d39f64b4312ac91ea9687aede8e1d9aa25db05b3b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
