---
title: "Achieving High Convergence Rates by Quasi-Monte Carlo and Importance Sampling for Unbounded Integrands"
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
reference_key: "ouyang-2024-achieving-high-convergence"
---
# Achieving High Convergence Rates by Quasi-Monte Carlo and Importance Sampling for Unbounded Integrands

This record registers and evaluates *Achieving High Convergence Rates by Quasi-Monte Carlo and Importance Sampling for Unbounded Integrands* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ouyang, D., Wang, X., & He, Z. (2024). *Achieving High Convergence Rates by Quasi-Monte Carlo and Importance Sampling for Unbounded Integrands*. SIAM Journal on Numerical Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/23m1622489).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ouyang-2024-achieving-high-convergence",
  "type": "article-journal",
  "title": "Achieving High Convergence Rates by Quasi-Monte Carlo and Importance Sampling for Unbounded Integrands",
  "author": [
    {
      "given": "Du",
      "family": "Ouyang"
    },
    {
      "given": "Xiaoqun",
      "family": "Wang"
    },
    {
      "given": "Zhijian",
      "family": "He"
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
  "URL": "https://doi.org/10.1137/23m1622489",
  "DOI": "10.1137/23m1622489"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/23m1622489`, arXiv `2310.00650`, OpenAlex `W4403612693`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `19` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1563541` bytes, SHA-256 `50c063a788f03e92da69e3200041813a1af57139adb84732c74babd4863779e8`) and full registry metadata snapshot (SHA-256 `832b7510f37a98824a4b83c5affb3af4a46c761806e0491c94351a3d60482ca9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
