---
title: "Quasi-Monte Carlo with Domain Transformation for Efficient Fourier Pricing of Multi-Asset Options"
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
reference_key: "bayer-2024-quasi-monte-carlo"
---
# Quasi-Monte Carlo with Domain Transformation for Efficient Fourier Pricing of Multi-Asset Options

This record registers and evaluates *Quasi-Monte Carlo with Domain Transformation for Efficient Fourier Pricing of Multi-Asset Options* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bayer, C., Ben Hammouda, C., Papapantoleon, A., Samet, M., & Tempone, R. F. (2024). *Quasi-Monte Carlo with Domain Transformation for Efficient Fourier Pricing of Multi-Asset Options*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2403.02832).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bayer-2024-quasi-monte-carlo",
  "type": "report",
  "title": "Quasi-Monte Carlo with Domain Transformation for Efficient Fourier Pricing of Multi-Asset Options",
  "author": [
    {
      "given": "Christian",
      "family": "Bayer"
    },
    {
      "given": "Chiheb",
      "family": "Ben Hammouda"
    },
    {
      "given": "Antonis",
      "family": "Papapantoleon"
    },
    {
      "given": "Michael",
      "family": "Samet"
    },
    {
      "given": "Raul F.",
      "family": "Tempone"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2403.02832",
  "DOI": "10.48550/arxiv.2403.02832"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2403.02832`, arXiv `2403.02832`, OpenAlex `W4392538356`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `13` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `703652` bytes, SHA-256 `09f550f1c2a52cda2960abff2517e1de1412ca16f743d130764cdd2197d6bfbf`) and full registry metadata snapshot (SHA-256 `802a94bdd7df8f9a6a23aaa7906fdc52ca86be132a69ab89e7d255689f2c26a5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
