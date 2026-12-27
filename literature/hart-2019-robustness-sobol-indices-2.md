---
title: "Robustness of the Sobol' Indices to Marginal Distribution Uncertainty"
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
reference_key: "hart-2019-robustness-sobol-indices-2"
---
# Robustness of the Sobol' Indices to Marginal Distribution Uncertainty

This record registers and evaluates *Robustness of the Sobol' Indices to Marginal Distribution Uncertainty* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hart, J., & Gremaud, P. A. (2019). *Robustness of the Sobol' Indices to Marginal Distribution Uncertainty*. SIAM/ASA Journal on Uncertainty Quantification. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/18m123387x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hart-2019-robustness-sobol-indices-2",
  "type": "article-journal",
  "title": "Robustness of the Sobol' Indices to Marginal Distribution Uncertainty",
  "author": [
    {
      "given": "Joseph",
      "family": "Hart"
    },
    {
      "given": "Pierre A.",
      "family": "Gremaud"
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
  "URL": "https://doi.org/10.1137/18m123387x",
  "DOI": "10.1137/18m123387x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/18m123387x`, arXiv `1812.07042`, OpenAlex `W2905407609`). Inspected abstract and bibliographic scope (743 characters of registry abstract text; `17` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1216142` bytes, SHA-256 `006b430baca2abcbb1178f30c36bc23bdb66227ce6e0b6f342d9cb329dea9bb5`) and full registry metadata snapshot (SHA-256 `a667715afaa752e7f52b33929184ee4a8fe0a0266c780a24b7ce350f01a6333d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
