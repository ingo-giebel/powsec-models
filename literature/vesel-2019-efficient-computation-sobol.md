---
title: "EFFICIENT COMPUTATION OF SOBOL’ QUASI-RANDOM GENERATOR"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "vesel-2019-efficient-computation-sobol"
---
# EFFICIENT COMPUTATION OF SOBOL’ QUASI-RANDOM GENERATOR

This record registers and evaluates *EFFICIENT COMPUTATION OF SOBOL’ QUASI-RANDOM GENERATOR* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Vesel, T. (2019). *EFFICIENT COMPUTATION OF SOBOL’ QUASI-RANDOM GENERATOR*. International Journal of Students Research in Technology & Management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.18510/ijsrtm.2019.721).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "vesel-2019-efficient-computation-sobol",
  "type": "article-journal",
  "title": "EFFICIENT COMPUTATION OF SOBOL\u2019 QUASI-RANDOM GENERATOR",
  "author": [
    {
      "given": "Timotej",
      "family": "Vesel"
    }
  ],
  "container-title": "International Journal of Students Research in Technology & Management",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.18510/ijsrtm.2019.721",
  "DOI": "10.18510/ijsrtm.2019.721"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.18510/ijsrtm.2019.721`, OpenAlex `W2967545852`). Inspected abstract and bibliographic scope (1033 characters of registry abstract text; `4` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `eeb09029471f7d369202b36b2a09c6b3f2deff41010515f2840493e76831d02b`) are staged outside version control under gitignored `literature/downloads/metadata/vesel-2019-efficient-computation-sobol.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
