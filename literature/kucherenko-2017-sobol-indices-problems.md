---
title: "Sobol' indices for problems defined in non-rectangular domains"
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
reference_key: "kucherenko-2017-sobol-indices-problems"
---
# Sobol' indices for problems defined in non-rectangular domains

This record registers and evaluates *Sobol' indices for problems defined in non-rectangular domains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kucherenko, S. S., Klymenko, O. V., & Shah, N. (2017). *Sobol' indices for problems defined in non-rectangular domains*. Reliability Engineering & System Safety. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ress.2017.06.001).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kucherenko-2017-sobol-indices-problems",
  "type": "article-journal",
  "title": "Sobol' indices for problems defined in non-rectangular domains",
  "author": [
    {
      "given": "Sergei S.",
      "family": "Kucherenko"
    },
    {
      "given": "Oleksiy V.",
      "family": "Klymenko"
    },
    {
      "given": "Nilay",
      "family": "Shah"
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
  "URL": "https://doi.org/10.1016/j.ress.2017.06.001",
  "DOI": "10.1016/j.ress.2017.06.001"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ress.2017.06.001`, arXiv `1605.05069`, OpenAlex `W2964283529`). Inspected registry bibliographic record, venue classification, and citation metadata (`56` recorded citations at verification). A verified local artifact (`application/pdf`, `2187886` bytes, SHA-256 `8205eb49302fafbcde7c6bdbe8770d017024adb37a9f60f1508bbc02b5c7457d`) and full registry metadata snapshot (SHA-256 `32195df5e84059403e78c1e005613a20bd3e3e361ebc3df480a2e16ed3e4c684`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
