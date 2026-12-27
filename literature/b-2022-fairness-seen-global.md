---
title: "Fairness seen as global sensitivity analysis"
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
reference_key: "b-2022-fairness-seen-global"
---
# Fairness seen as global sensitivity analysis

This record registers and evaluates *Fairness seen as global sensitivity analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bénesse, C., Gamboa, F., Loubes, J., & Boissin, T. (2022). *Fairness seen as global sensitivity analysis*. Machine Learning. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10994-022-06202-y).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "b-2022-fairness-seen-global",
  "type": "article-journal",
  "title": "Fairness seen as global sensitivity analysis",
  "author": [
    {
      "given": "Cl\u00e9ment",
      "family": "B\u00e9nesse"
    },
    {
      "given": "Fabrice",
      "family": "Gamboa"
    },
    {
      "given": "Jean\u2013Michel",
      "family": "Loubes"
    },
    {
      "given": "Thibaut",
      "family": "Boissin"
    }
  ],
  "container-title": "Machine Learning",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1007/s10994-022-06202-y",
  "DOI": "10.1007/s10994-022-06202-y"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10994-022-06202-y`, arXiv `2103.04613`, OpenAlex `W3134369314`). Inspected registry bibliographic record, venue classification, and citation metadata (`33` recorded citations at verification). A verified local artifact (`application/pdf`, `2198416` bytes, SHA-256 `0e1a6ced7bbc3ef2e841eb77705895c10e2b004b189c84963cfa424cb4e65c58`) and full registry metadata snapshot (SHA-256 `07a535dc40a33de2b47603ca3b60c0ed4a5871d92b70f2a6a170068bc117cdb7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
