---
title: "Perfectly equidistributed Quasi-Monte Carlo sequences from Artin-Schreier polynomials"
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
reference_key: "bonneel-2026-perfectly-equidistributed"
---
# Perfectly equidistributed Quasi-Monte Carlo sequences from Artin-Schreier polynomials

This record registers and evaluates *Perfectly equidistributed Quasi-Monte Carlo sequences from Artin-Schreier polynomials* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bonneel, N., Cœurjolly, D., & Ostromoukhov, V. (2026). *Perfectly equidistributed Quasi-Monte Carlo sequences from Artin-Schreier polynomials*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2607.15141).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bonneel-2026-perfectly-equidistributed",
  "type": "report",
  "title": "Perfectly equidistributed Quasi-Monte Carlo sequences from Artin-Schreier polynomials",
  "author": [
    {
      "given": "Nicolas",
      "family": "Bonneel"
    },
    {
      "given": "David",
      "family": "C\u0153urjolly"
    },
    {
      "given": "Victor",
      "family": "Ostromoukhov"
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
  "URL": "https://doi.org/10.48550/arxiv.2607.15141",
  "DOI": "10.48550/arxiv.2607.15141"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2607.15141`, arXiv `2607.15141`, OpenAlex `W7169615501`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `11854834` bytes, SHA-256 `e4ed3e2bada5b2718d4d9c1b4d2465d7da588b495046c68d2f58067e1baa7cd1`) and full registry metadata snapshot (SHA-256 `fb15924aee8d09f28161498f838cdecb1b0a1c1db887a598515a4f6e1fc3a786`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `63/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
