---
title: "Sensitivity analysis using Sobol 'variance-based method on the Haverkamp constitutive functions implemented in Richards' water flow equation."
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
reference_key: "giap-2014-sensitivity-analysis-sobol"
---
# Sensitivity analysis using Sobol 'variance-based method on the Haverkamp constitutive functions implemented in Richards' water flow equation.

This record registers and evaluates *Sensitivity analysis using Sobol 'variance-based method on the Haverkamp constitutive functions implemented in Richards' water flow equation.* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Giap, S. G. E., & Kosuke, N. (2014). *Sensitivity analysis using Sobol 'variance-based method on the Haverkamp constitutive functions implemented in Richards' water flow equation.*. Scholarly Publication. Retrieved December 7, 2026, from [primary source](http://www.msss.com.my/mjss/Full%20Text/vol18/2_Goh.pdf).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "giap-2014-sensitivity-analysis-sobol",
  "type": "article-journal",
  "title": "Sensitivity analysis using Sobol 'variance-based method on the Haverkamp constitutive functions implemented in Richards' water flow equation.",
  "author": [
    {
      "given": "Sunny Goh Eng",
      "family": "Giap"
    },
    {
      "given": "Noborio",
      "family": "Kosuke"
    }
  ],
  "container-title": "Scholarly Publication",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "http://www.msss.com.my/mjss/Full%20Text/vol18/2_Goh.pdf"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W2182896927`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `29` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `819788` bytes, SHA-256 `2dc917c0a55ef4c6ecff888c796b99f8a5899d3aad6924d2656c53e106419e28`) and full registry metadata snapshot (SHA-256 `0f6b87ebc279ee74d9d4ccdfb88b17fff7fc590666fd3c4f46fed92b47f8598d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `12/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
