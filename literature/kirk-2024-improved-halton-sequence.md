---
title: "An Improved Halton Sequence for Implementation in Quasi-Monte Carlo Methods"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "kirk-2024-improved-halton-sequence"
---
# An Improved Halton Sequence for Implementation in Quasi-Monte Carlo Methods

This record registers and evaluates *An Improved Halton Sequence for Implementation in Quasi-Monte Carlo Methods* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kirk, N., & Lemieux, C. (2024). *An Improved Halton Sequence for Implementation in Quasi-Monte Carlo Methods*. Winter Simulation Conference. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/wsc63780.2024.10838773).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kirk-2024-improved-halton-sequence",
  "type": "paper-conference",
  "title": "An Improved Halton Sequence for Implementation in Quasi-Monte Carlo Methods",
  "author": [
    {
      "given": "Nathan",
      "family": "Kirk"
    },
    {
      "given": "Christiane",
      "family": "Lemieux"
    }
  ],
  "container-title": "Winter Simulation Conference",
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
  "URL": "https://doi.org/10.1109/wsc63780.2024.10838773",
  "DOI": "10.1109/wsc63780.2024.10838773"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/wsc63780.2024.10838773`, arXiv `2405.15799`, OpenAlex `W4406612560`). Inspected abstract and bibliographic scope (703 characters of registry abstract text; `11` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `781802` bytes, SHA-256 `f37230b603c0256b0decf7164b23b6de55bc5c4c64bfc17884413a4bde871e98`) and full registry metadata snapshot (SHA-256 `86c4b635693a3241257976d80ab90b5a765f4675e7783c2e569d5ff1923819e3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
