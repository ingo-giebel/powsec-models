---
title: "Double-loop randomized quasi-Monte Carlo estimator for nested integration"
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
reference_key: "bartuska-2023-double-loop-randomized"
---
# Double-loop randomized quasi-Monte Carlo estimator for nested integration

This record registers and evaluates *Double-loop randomized quasi-Monte Carlo estimator for nested integration* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bartuska, A., Carlon, A. G., Espath, L., Krumscheid, S., & Tempone, R. F. (2023). *Double-loop randomized quasi-Monte Carlo estimator for nested integration*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2302.14119).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bartuska-2023-double-loop-randomized",
  "type": "report",
  "title": "Double-loop randomized quasi-Monte Carlo estimator for nested integration",
  "author": [
    {
      "given": "Arved",
      "family": "Bartuska"
    },
    {
      "given": "Andr\u00e9 Gustavo",
      "family": "Carlon"
    },
    {
      "given": "Luis",
      "family": "Espath"
    },
    {
      "given": "Sebastian",
      "family": "Krumscheid"
    },
    {
      "given": "Raul F.",
      "family": "Tempone"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.48550/arxiv.2302.14119",
  "DOI": "10.48550/arxiv.2302.14119"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2302.14119`, arXiv `2302.14119`, OpenAlex `W4322759505`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `15` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1622341` bytes, SHA-256 `391b753ef52b8539531d446e89d9cdbdc73e163d2f3bbde4c7b0a8258762d77b`) and full registry metadata snapshot (SHA-256 `9d14d2ddfb771de97630dd1770b04eeb035afcae1a58001f7b63d0f424939f83`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
