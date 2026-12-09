---
title: "Uncertainty quantification and global sensitivity analysis of the Los Alamos sea ice model"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "urrego-2016-uncertainty-quantification-los"
---
# Uncertainty quantification and global sensitivity analysis of the Los Alamos sea ice model

This record registers and evaluates *Uncertainty quantification and global sensitivity analysis of the Los Alamos sea ice model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Urrego‐Blanco, J., Urban, N. M., Hunke, E., Turner, A. K., & Jeffery, N. (2016). *Uncertainty quantification and global sensitivity analysis of the Los Alamos sea ice model*. Journal of Geophysical Research Oceans. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/2015jc011558).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "urrego-2016-uncertainty-quantification-los",
  "type": "article-journal",
  "title": "Uncertainty quantification and global sensitivity analysis of the Los Alamos sea ice model",
  "author": [
    {
      "given": "Jorge",
      "family": "Urrego\u2010Blanco"
    },
    {
      "given": "Nathan M.",
      "family": "Urban"
    },
    {
      "given": "Elizabeth",
      "family": "Hunke"
    },
    {
      "given": "Adrian K.",
      "family": "Turner"
    },
    {
      "given": "Nicole",
      "family": "Jeffery"
    }
  ],
  "container-title": "Journal of Geophysical Research Oceans",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1002/2015jc011558",
  "DOI": "10.1002/2015jc011558"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/2015jc011558`, OpenAlex `W2310986833`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `84` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `cbe32cf66c5b4eb0ead8313e98ad8e84a944b5f6a432d018aa1acbdde006f695`) are staged outside version control under gitignored `literature/downloads/metadata/urrego-2016-uncertainty-quantification-los.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
