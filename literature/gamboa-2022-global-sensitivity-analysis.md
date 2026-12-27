---
title: "Global sensitivity analysis: A novel generation of mighty estimators based on rank statistics"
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
reference_key: "gamboa-2022-global-sensitivity-analysis"
---
# Global sensitivity analysis: A novel generation of mighty estimators based on rank statistics

This record registers and evaluates *Global sensitivity analysis: A novel generation of mighty estimators based on rank statistics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gamboa, F., Gremaud, P. A., Klein, T., & Lagnoux, A. (2022). *Global sensitivity analysis: A novel generation of mighty estimators based on rank statistics*. Bernoulli. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3150/21-bej1421).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gamboa-2022-global-sensitivity-analysis",
  "type": "article-journal",
  "title": "Global sensitivity analysis: A novel generation of mighty estimators based on rank statistics",
  "author": [
    {
      "given": "Fabrice",
      "family": "Gamboa"
    },
    {
      "given": "Pierre A.",
      "family": "Gremaud"
    },
    {
      "given": "Thierry",
      "family": "Klein"
    },
    {
      "given": "Agn\u00e8s",
      "family": "Lagnoux"
    }
  ],
  "container-title": "Bernoulli",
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
  "URL": "https://doi.org/10.3150/21-bej1421",
  "DOI": "10.3150/21-bej1421"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3150/21-bej1421`, arXiv `2003.01772`, OpenAlex `W4293490277`). Inspected abstract and bibliographic scope (749 characters of registry abstract text; `81` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `709700` bytes, SHA-256 `1604ffa41310d9c02d9252ae3747e861053391988afded22f1b45c55d1219a0e`) and full registry metadata snapshot (SHA-256 `ed640c26d612eb72e17f9cf640e73f4899876489245337fa715d05fa9f9bcab7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
