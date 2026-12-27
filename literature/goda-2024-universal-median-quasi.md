---
title: "A Universal Median Quasi-Monte Carlo Integration"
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
reference_key: "goda-2024-universal-median-quasi"
---
# A Universal Median Quasi-Monte Carlo Integration

This record registers and evaluates *A Universal Median Quasi-Monte Carlo Integration* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Goda, T., Suzuki, K., & Matsumoto, M. (2024). *A Universal Median Quasi-Monte Carlo Integration*. SIAM Journal on Numerical Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/22m1525077).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "goda-2024-universal-median-quasi",
  "type": "article-journal",
  "title": "A Universal Median Quasi-Monte Carlo Integration",
  "author": [
    {
      "given": "Takashi",
      "family": "Goda"
    },
    {
      "given": "Kosuke",
      "family": "Suzuki"
    },
    {
      "given": "Makoto",
      "family": "Matsumoto"
    }
  ],
  "container-title": "SIAM Journal on Numerical Analysis",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1137/22m1525077",
  "DOI": "10.1137/22m1525077"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/22m1525077`, arXiv `2209.13186`, OpenAlex `W4391881703`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `21` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `995124` bytes, SHA-256 `761573e97f2dc9fa04d93f277f2ecc1dda79832fd9fbc9a4d1e5290624ed3f96`) and full registry metadata snapshot (SHA-256 `086d5d99a57b052eadc365b02fa2ce0227f652699c7420825281f419f6d04a71`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
