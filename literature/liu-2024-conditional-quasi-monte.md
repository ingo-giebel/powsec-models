---
title: "Conditional Quasi-Monte Carlo with Constrained Active Subspaces"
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
reference_key: "liu-2024-conditional-quasi-monte"
---
# Conditional Quasi-Monte Carlo with Constrained Active Subspaces

This record registers and evaluates *Conditional Quasi-Monte Carlo with Constrained Active Subspaces* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liu, S. (2024). *Conditional Quasi-Monte Carlo with Constrained Active Subspaces*. SIAM Journal on Scientific Computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/23m1548918).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liu-2024-conditional-quasi-monte",
  "type": "article-journal",
  "title": "Conditional Quasi-Monte Carlo with Constrained Active Subspaces",
  "author": [
    {
      "given": "Sifan",
      "family": "Liu"
    }
  ],
  "container-title": "SIAM Journal on Scientific Computing",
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
  "URL": "https://doi.org/10.1137/23m1548918",
  "DOI": "10.1137/23m1548918"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/23m1548918`, arXiv `2212.13232`, OpenAlex `W4402751677`). Inspected abstract and bibliographic scope (1121 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `617024` bytes, SHA-256 `03ae24a97490b7c209bff3d966ff1f1e2cfda2e64e75bf2f517d7ef27437b130`) and full registry metadata snapshot (SHA-256 `84fb690d770bd52614123b7ff1d21f457ea8f4220bf8e684eb9c509dc21d3821`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
