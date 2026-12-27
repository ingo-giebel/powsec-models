---
title: "Improving Approximate Bayesian Computation via Quasi-Monte Carlo"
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
reference_key: "buchholz-2018-improving-approximate-via"
---
# Improving Approximate Bayesian Computation via Quasi-Monte Carlo

This record registers and evaluates *Improving Approximate Bayesian Computation via Quasi-Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Buchholz, A., & Chopin, N. (2018). *Improving Approximate Bayesian Computation via Quasi-Monte Carlo*. Journal of Computational and Graphical Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/10618600.2018.1497511).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "buchholz-2018-improving-approximate-via",
  "type": "article-journal",
  "title": "Improving Approximate Bayesian Computation via Quasi-Monte Carlo",
  "author": [
    {
      "given": "Alexander",
      "family": "Buchholz"
    },
    {
      "given": "Nicolas",
      "family": "Chopin"
    }
  ],
  "container-title": "Journal of Computational and Graphical Statistics",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1080/10618600.2018.1497511",
  "DOI": "10.1080/10618600.2018.1497511"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/10618600.2018.1497511`, arXiv `1710.01057`, OpenAlex `W2760896450`). Inspected abstract and bibliographic scope (528 characters of registry abstract text; `32` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1333530` bytes, SHA-256 `493a94ae2f86bacc57be9628354485faf7b6b3402a4939dfc83020b6ecb90c39`) and full registry metadata snapshot (SHA-256 `70e27a59150dafea16b809a90bd96fe75a92ff8ea5cfb56b9ca213a43eafdc1a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
