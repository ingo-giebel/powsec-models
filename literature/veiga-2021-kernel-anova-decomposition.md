---
title: "Kernel-based ANOVA decomposition and Shapley effects -- Application to global sensitivity analysis"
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
reference_key: "veiga-2021-kernel-anova-decomposition"
---
# Kernel-based ANOVA decomposition and Shapley effects -- Application to global sensitivity analysis

This record registers and evaluates *Kernel-based ANOVA decomposition and Shapley effects -- Application to global sensitivity analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Da Veiga, S. (2021). *Kernel-based ANOVA decomposition and Shapley effects -- Application to global sensitivity analysis*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2101.05487).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "veiga-2021-kernel-anova-decomposition",
  "type": "report",
  "title": "Kernel-based ANOVA decomposition and Shapley effects -- Application to global sensitivity analysis",
  "author": [
    {
      "given": "S\u00e9bastien",
      "family": "Da Veiga"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2101.05487",
  "DOI": "10.48550/arxiv.2101.05487"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2101.05487`, arXiv `2101.05487`, OpenAlex `W3121043521`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `64` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2960443` bytes, SHA-256 `c3f6d44b12add67039a33bee15a678c8cff24e2cbb33dc082c14ece1b49445cd`) and full registry metadata snapshot (SHA-256 `7ae75646a2457b87f2e4eebd9777db7abf5ef01293980313f697b2247bbb1967`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
