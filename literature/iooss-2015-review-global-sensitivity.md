---
title: "A Review on Global Sensitivity Analysis Methods"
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
reference_key: "iooss-2015-review-global-sensitivity"
---
# A Review on Global Sensitivity Analysis Methods

This record registers and evaluates *A Review on Global Sensitivity Analysis Methods* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Iooss, B., & Lemaître, P. (2015). *A Review on Global Sensitivity Analysis Methods*. Operations research, computer science. Interface series. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-1-4899-7547-8_5).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "iooss-2015-review-global-sensitivity",
  "type": "chapter",
  "title": "A Review on Global Sensitivity Analysis Methods",
  "author": [
    {
      "given": "Bertrand",
      "family": "Iooss"
    },
    {
      "given": "Paul",
      "family": "Lema\u00eetre"
    }
  ],
  "container-title": "Operations research, computer science. Interface series",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.1007/978-1-4899-7547-8_5",
  "DOI": "10.1007/978-1-4899-7547-8_5"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-1-4899-7547-8_5`, arXiv `1404.2405`, OpenAlex `W1911106672`). Inspected registry bibliographic record, venue classification, and citation metadata (`1582` recorded citations at verification). A verified local artifact (`application/pdf`, `3168671` bytes, SHA-256 `40944574724d67f8088fd22405430921c7244005667a9f97bf229a1a0c37e1ff`) and full registry metadata snapshot (SHA-256 `023da4578571dbf617258f1e9a2d60b54c87a674d298db02dcc5d3e672b58839`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `25/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
