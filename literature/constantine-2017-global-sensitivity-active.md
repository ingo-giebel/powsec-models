---
title: "Global sensitivity metrics from active subspaces"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "constantine-2017-global-sensitivity-active"
---
# Global sensitivity metrics from active subspaces

This record registers and evaluates *Global sensitivity metrics from active subspaces* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Constantine, P. G., & Diaz, P. (2017). *Global sensitivity metrics from active subspaces*. Reliability Engineering & System Safety. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ress.2017.01.013).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "constantine-2017-global-sensitivity-active",
  "type": "article-journal",
  "title": "Global sensitivity metrics from active subspaces",
  "author": [
    {
      "given": "Paul G.",
      "family": "Constantine"
    },
    {
      "given": "Paul",
      "family": "Diaz"
    }
  ],
  "container-title": "Reliability Engineering & System Safety",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1016/j.ress.2017.01.013",
  "DOI": "10.1016/j.ress.2017.01.013"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ress.2017.01.013`, arXiv `1510.04361`, OpenAlex `W2213466539`). Inspected registry bibliographic record, venue classification, and citation metadata (`185` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `7cc14918c79960e63391dbfc86d38bd102eccf5a76ea3852838b63e01f5a5407`) are staged outside version control under gitignored `literature/downloads/metadata/constantine-2017-global-sensitivity-active.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `19/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
