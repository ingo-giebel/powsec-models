---
title: "Comparison of Efficient Path Generation and Variance Reduction Strategies in Asian Option Pricing: Based on Sobol Sequences and Control Variates"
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
reference_key: "cai-2026-comparison-efficient-path"
---
# Comparison of Efficient Path Generation and Variance Reduction Strategies in Asian Option Pricing: Based on Sobol Sequences and Control Variates

This record registers and evaluates *Comparison of Efficient Path Generation and Variance Reduction Strategies in Asian Option Pricing: Based on Sobol Sequences and Control Variates* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Cai, H. (2026). *Comparison of Efficient Path Generation and Variance Reduction Strategies in Asian Option Pricing: Based on Sobol Sequences and Control Variates*. Theoretical and Natural Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.54254/2753-8818/2026.pu35279).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "cai-2026-comparison-efficient-path",
  "type": "article-journal",
  "title": "Comparison of Efficient Path Generation and Variance Reduction Strategies in Asian Option Pricing: Based on Sobol Sequences and Control Variates",
  "author": [
    {
      "given": "Haochen",
      "family": "Cai"
    }
  ],
  "container-title": "Theoretical and Natural Science",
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
  "URL": "https://doi.org/10.54254/2753-8818/2026.pu35279",
  "DOI": "10.54254/2753-8818/2026.pu35279"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.54254/2753-8818/2026.pu35279`, OpenAlex `W7168214887`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `367ad8007d60f13f1dd6d8a434a176d7874bfe7c9dcf720ac3691c45a7de4623`) are staged outside version control under gitignored `literature/downloads/metadata/cai-2026-comparison-efficient-path.json`; unauthenticated publisher HTTP retrieval returned a landing, redirect, or anti-bot challenge shell rather than verifiable primary full text, so no local full-text artifact is claimed.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
