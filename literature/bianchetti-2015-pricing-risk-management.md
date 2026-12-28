---
title: "Pricing and Risk Management with High-Dimensional Quasi Monte Carlo and Global Sensitivity Analysis"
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
reference_key: "bianchetti-2015-pricing-risk-management"
---
# Pricing and Risk Management with High-Dimensional Quasi Monte Carlo and Global Sensitivity Analysis

This record registers and evaluates *Pricing and Risk Management with High-Dimensional Quasi Monte Carlo and Global Sensitivity Analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bianchetti, M., Kucherenko, S. S., & Scoleri, S. (2015). *Pricing and Risk Management with High-Dimensional Quasi Monte Carlo and Global Sensitivity Analysis*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1504.02896).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bianchetti-2015-pricing-risk-management",
  "type": "report",
  "title": "Pricing and Risk Management with High-Dimensional Quasi Monte Carlo and Global Sensitivity Analysis",
  "author": [
    {
      "given": "Marco",
      "family": "Bianchetti"
    },
    {
      "given": "Sergei S.",
      "family": "Kucherenko"
    },
    {
      "given": "Stefano",
      "family": "Scoleri"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.48550/arxiv.1504.02896",
  "DOI": "10.48550/arxiv.1504.02896"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1504.02896`, arXiv `1504.02896`, OpenAlex `W2949101674`). Inspected abstract and bibliographic scope (1123 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `702218` bytes, SHA-256 `ee03dcec11a3153a7311f877b6719802b91a0b08e8d6af0162a483ccb6bf606d`) and full registry metadata snapshot (SHA-256 `8cd2f1587eb45fcdbebfee95f0cdb07fbbf25b37b5d0f5928ae55b2d2a7d3711`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `15/25`, coupled-model relevance `19/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
