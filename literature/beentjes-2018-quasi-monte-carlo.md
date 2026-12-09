---
title: "Quasi-Monte Carlo Methods Applied to Tau-Leaping in Stochastic Biological Systems"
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
reference_key: "beentjes-2018-quasi-monte-carlo"
---
# Quasi-Monte Carlo Methods Applied to Tau-Leaping in Stochastic Biological Systems

This record registers and evaluates *Quasi-Monte Carlo Methods Applied to Tau-Leaping in Stochastic Biological Systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Beentjes, C. H. L., & Baker, R. E. (2018). *Quasi-Monte Carlo Methods Applied to Tau-Leaping in Stochastic Biological Systems*. Bulletin of Mathematical Biology. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s11538-018-0442-2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "beentjes-2018-quasi-monte-carlo",
  "type": "article-journal",
  "title": "Quasi-Monte Carlo Methods Applied to Tau-Leaping in Stochastic Biological Systems",
  "author": [
    {
      "given": "Casper H. L.",
      "family": "Beentjes"
    },
    {
      "given": "Ruth E.",
      "family": "Baker"
    }
  ],
  "container-title": "Bulletin of Mathematical Biology",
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
  "URL": "https://doi.org/10.1007/s11538-018-0442-2",
  "DOI": "10.1007/s11538-018-0442-2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s11538-018-0442-2`, arXiv `1802.01211`, OpenAlex `W2786235546`). Inspected abstract and bibliographic scope (1199 characters of registry abstract text; `20` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1572754` bytes, SHA-256 `6966b59d5c25daaacaa0cad39bb812d3c680a7e50e18a4524b06cab97862a902`) and full registry metadata snapshot (SHA-256 `7edad8c00fb76c74f010bca8db986b50f4d0f2b5f447dbc94fc0411824f13e78`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
