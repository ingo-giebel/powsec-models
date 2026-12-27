---
title: "Randomized Quasi-Monte Carlo Methods for Risk-Averse Stochastic Optimization"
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
reference_key: "anon-2025-randomized-quasi-monte"
---
# Randomized Quasi-Monte Carlo Methods for Risk-Averse Stochastic Optimization

This record registers and evaluates *Randomized Quasi-Monte Carlo Methods for Risk-Averse Stochastic Optimization* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Melnikov, O., & Milz, J. (2025). *Randomized Quasi-Monte Carlo Methods for Risk-Averse Stochastic Optimization*. Journal of Optimization Theory and Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10957-025-02693-6).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "anon-2025-randomized-quasi-monte",
  "type": "article-journal",
  "title": "Randomized Quasi-Monte Carlo Methods for Risk-Averse Stochastic Optimization",
  "author": [
    {
      "given": "Olena",
      "family": "Melnikov"
    },
    {
      "given": "Johannes",
      "family": "Milz"
    }
  ],
  "container-title": "Journal of Optimization Theory and Applications",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1007/s10957-025-02693-6",
  "DOI": "10.1007/s10957-025-02693-6"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10957-025-02693-6`, arXiv `2408.02842`, OpenAlex `W4410476875`). Inspected abstract and bibliographic scope (666 characters of registry abstract text; `11` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `721758` bytes, SHA-256 `c79e008d639998f92862a7363173895444155cfbe1d07c972ff9a54be93a6500`) and full registry metadata snapshot (SHA-256 `bbe319216bbee7bd450aaa041f995262af6ce3ff38faac0515e0e49fac2e8b42`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
