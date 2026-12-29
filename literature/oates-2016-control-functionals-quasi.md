---
title: "Control Functionals for Quasi-Monte Carlo Integration"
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
reference_key: "oates-2016-control-functionals-quasi"
---
# Control Functionals for Quasi-Monte Carlo Integration

This record registers and evaluates *Control Functionals for Quasi-Monte Carlo Integration* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Oates, C. J., & Girolami, M. (2016). *Control Functionals for Quasi-Monte Carlo Integration*. International Conference on Artificial Intelligence and Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.25405/ncl.34311417).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "oates-2016-control-functionals-quasi",
  "type": "paper-conference",
  "title": "Control Functionals for Quasi-Monte Carlo Integration",
  "author": [
    {
      "given": "Chris J.",
      "family": "Oates"
    },
    {
      "given": "Mark",
      "family": "Girolami"
    }
  ],
  "container-title": "International Conference on Artificial Intelligence and Statistics",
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
  "URL": "https://doi.org/10.25405/ncl.34311417",
  "DOI": "10.25405/ncl.34311417"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.25405/ncl.34311417`, OpenAlex `W2963249850`). Inspected abstract and bibliographic scope (874 characters of registry abstract text; `20` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `549631` bytes, SHA-256 `9b0dc009282acb4c5007cb69be3653e82e65454d691b3436a9401a692cf35cb7`) and full registry metadata snapshot (SHA-256 `0bb1927c396536955a997a14c7c920976003375e8109d92c38fb85175628f5ff`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
