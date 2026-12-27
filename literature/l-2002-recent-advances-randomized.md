---
title: "Recent Advances in Randomized Quasi-Monte Carlo Methods"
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
reference_key: "l-2002-recent-advances-randomized"
---
# Recent Advances in Randomized Quasi-Monte Carlo Methods

This record registers and evaluates *Recent Advances in Randomized Quasi-Monte Carlo Methods* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

L’Ecuyer, P., & Lemieux, C. (2002). *Recent Advances in Randomized Quasi-Monte Carlo Methods*. International series in management science/operations research/International series in operations research & management science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/0-306-48102-2_20).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "l-2002-recent-advances-randomized",
  "type": "chapter",
  "title": "Recent Advances in Randomized Quasi-Monte Carlo Methods",
  "author": [
    {
      "given": "Pierre",
      "family": "L\u2019Ecuyer"
    },
    {
      "given": "Christiane",
      "family": "Lemieux"
    }
  ],
  "container-title": "International series in management science/operations research/International series in operations research & management science",
  "issued": {
    "date-parts": [
      [
        2002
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
  "URL": "https://doi.org/10.1007/0-306-48102-2_20",
  "DOI": "10.1007/0-306-48102-2_20"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/0-306-48102-2_20`, OpenAlex `W2228579993`). Inspected registry bibliographic record, venue classification, and citation metadata (`322` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3d707715532f853ce3fdf8234bd9408332af55ebe462ec4d37cac5feee0b369c`) are staged outside version control under gitignored `literature/downloads/metadata/l-2002-recent-advances-randomized.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: L'Ecuyer & Lemieux (2002) recent advances in randomized quasi-Monte Carlo integration. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
