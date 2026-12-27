---
title: "Empirical Bernstein and betting confidence intervals for randomized quasi-Monte Carlo"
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
reference_key: "jain-2026-empirical-bernstein-betting"
---
# Empirical Bernstein and betting confidence intervals for randomized quasi-Monte Carlo

This record registers and evaluates *Empirical Bernstein and betting confidence intervals for randomized quasi-Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jain, A., Hickernell, F. J., Owen, A. B., & Sorokin, A. G. (2026). *Empirical Bernstein and betting confidence intervals for randomized quasi-Monte Carlo*. Information and Inference A Journal of the IMA. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/imaiai/iaag003).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jain-2026-empirical-bernstein-betting",
  "type": "article-journal",
  "title": "Empirical Bernstein and betting confidence intervals for randomized quasi-Monte Carlo",
  "author": [
    {
      "given": "Aadit",
      "family": "Jain"
    },
    {
      "given": "Fred J.",
      "family": "Hickernell"
    },
    {
      "given": "Art B.",
      "family": "Owen"
    },
    {
      "given": "Aleksei G.",
      "family": "Sorokin"
    }
  ],
  "container-title": "Information and Inference A Journal of the IMA",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1093/imaiai/iaag003",
  "DOI": "10.1093/imaiai/iaag003"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/imaiai/iaag003`, arXiv `2504.18677`, OpenAlex `W7134110643`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `527979` bytes, SHA-256 `a38c7673712952cd918e987077c1a09e86d432c08d03779fcf61dc6d32fc8e00`) and full registry metadata snapshot (SHA-256 `9a0eb386a7e85990ad078d5b3bdb6ebe04e3e7aec314eb1a7934b9f752afa27a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
