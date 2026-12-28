---
title: "Monte Carlo estimators of first-and total-orders Sobol' indices"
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
reference_key: "azzini-2020-monte-carlo-estimators"
---
# Monte Carlo estimators of first-and total-orders Sobol' indices

This record registers and evaluates *Monte Carlo estimators of first-and total-orders Sobol' indices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Azzini, I., Mara, T. A., & Rosati, R. (2020). *Monte Carlo estimators of first-and total-orders Sobol' indices*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2006.08232).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "azzini-2020-monte-carlo-estimators",
  "type": "report",
  "title": "Monte Carlo estimators of first-and total-orders Sobol' indices",
  "author": [
    {
      "given": "Ivano",
      "family": "Azzini"
    },
    {
      "given": "Thierry A.",
      "family": "Mara"
    },
    {
      "given": "Rossana",
      "family": "Rosati"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.48550/arxiv.2006.08232",
  "DOI": "10.48550/arxiv.2006.08232"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2006.08232`, arXiv `2006.08232`, OpenAlex `W3034317233`). Inspected abstract and bibliographic scope (832 characters of registry abstract text; `20` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `389099` bytes, SHA-256 `f859b09b1c000a880d9547c47ed8956565271e94b4adee57bc4534fbe1c24466`) and full registry metadata snapshot (SHA-256 `c1178d30b724e7742239647a3d074a73a62386ae935d44542c15bc26b6d59e8c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
