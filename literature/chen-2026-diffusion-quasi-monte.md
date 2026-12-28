---
title: "Diffusion Quasi-Monte Carlo"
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
reference_key: "chen-2026-diffusion-quasi-monte"
---
# Diffusion Quasi-Monte Carlo

This record registers and evaluates *Diffusion Quasi-Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, J., & Yu, Y. (2026). *Diffusion Quasi-Monte Carlo*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2608.11055).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2026-diffusion-quasi-monte",
  "type": "report",
  "title": "Diffusion Quasi-Monte Carlo",
  "author": [
    {
      "given": "Jianlong",
      "family": "Chen"
    },
    {
      "given": "Yifeng",
      "family": "Yu"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2608.11055",
  "DOI": "10.48550/arxiv.2608.11055"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2608.11055`, arXiv `2608.11055`, OpenAlex `W7202281634`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4248180` bytes, SHA-256 `0f581bb1e79aaa3a205d5147355b74a62f3506396455bcfdb28b90510bf7f9c7`) and full registry metadata snapshot (SHA-256 `e29dd5e1161fa3b10e794201d0ea4f03ebe1b2dfd864e7a0dd4df3619f850e3b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
