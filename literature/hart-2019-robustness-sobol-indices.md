---
title: "ROBUSTNESS OF THE SOBOL' INDICES TO DISTRIBUTIONAL UNCERTAINTY"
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
reference_key: "hart-2019-robustness-sobol-indices"
---
# ROBUSTNESS OF THE SOBOL' INDICES TO DISTRIBUTIONAL UNCERTAINTY

This record registers and evaluates *ROBUSTNESS OF THE SOBOL' INDICES TO DISTRIBUTIONAL UNCERTAINTY* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hart, J., & Gremaud, P. A. (2019). *ROBUSTNESS OF THE SOBOL' INDICES TO DISTRIBUTIONAL UNCERTAINTY*. International Journal for Uncertainty Quantification. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1615/int.j.uncertaintyquantification.2019030553).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hart-2019-robustness-sobol-indices",
  "type": "article-journal",
  "title": "ROBUSTNESS OF THE SOBOL' INDICES TO DISTRIBUTIONAL UNCERTAINTY",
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
  "URL": "https://doi.org/10.1615/int.j.uncertaintyquantification.2019030553",
  "DOI": "10.1615/int.j.uncertaintyquantification.2019030553"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1615/int.j.uncertaintyquantification.2019030553`, arXiv `1803.11249`, OpenAlex `W2794593881`). Inspected abstract and bibliographic scope (812 characters of registry abstract text; `20` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `538815` bytes, SHA-256 `19aa75791955586ef09070d1aa71f3379790c0b1628718d62abcf51b935e46c1`) and full registry metadata snapshot (SHA-256 `b49605063e4180b02cad6e094fffba6f7076be6072e21d2e6d510dc0a4b707c2`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
