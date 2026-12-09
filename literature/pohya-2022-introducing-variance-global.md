---
title: "Introducing variance-based global sensitivity analysis for uncertainty enabled operational and economic aircraft technology assessment"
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
reference_key: "pohya-2022-introducing-variance-global"
---
# Introducing variance-based global sensitivity analysis for uncertainty enabled operational and economic aircraft technology assessment

This record registers and evaluates *Introducing variance-based global sensitivity analysis for uncertainty enabled operational and economic aircraft technology assessment* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pohya, A. A., Wicke, K., & Kilian, T. (2022). *Introducing variance-based global sensitivity analysis for uncertainty enabled operational and economic aircraft technology assessment*. Aerospace Science and Technology. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ast.2022.107441).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pohya-2022-introducing-variance-global",
  "type": "article-journal",
  "title": "Introducing variance-based global sensitivity analysis for uncertainty enabled operational and economic aircraft technology assessment",
  "author": [
    {
      "given": "Ahmad Ali",
      "family": "Pohya"
    },
    {
      "given": "Kai",
      "family": "Wicke"
    },
    {
      "given": "Thomas",
      "family": "Kilian"
    }
  ],
  "container-title": "Aerospace Science and Technology",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1016/j.ast.2022.107441",
  "DOI": "10.1016/j.ast.2022.107441"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ast.2022.107441`, OpenAlex `W4212792495`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `35` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `405d73266eaa0d2e811c5c80c09a6d1b8e01a4b73e1b3e5740397f75dde7fbe6`) are staged outside version control under gitignored `literature/downloads/metadata/pohya-2022-introducing-variance-global.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
