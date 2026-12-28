---
title: "Global sensitivity analysis with dependence measures"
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
reference_key: "veiga-2014-global-sensitivity-analysis"
---
# Global sensitivity analysis with dependence measures

This record registers and evaluates *Global sensitivity analysis with dependence measures* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Da Veiga, S. (2014). *Global sensitivity analysis with dependence measures*. Journal of Statistical Computation and Simulation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/00949655.2014.945932).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "veiga-2014-global-sensitivity-analysis",
  "type": "article-journal",
  "title": "Global sensitivity analysis with dependence measures",
  "author": [
    {
      "given": "S\u00e9bastien",
      "family": "Da Veiga"
    }
  ],
  "container-title": "Journal of Statistical Computation and Simulation",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.1080/00949655.2014.945932",
  "DOI": "10.1080/00949655.2014.945932"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/00949655.2014.945932`, arXiv `1311.2483`, OpenAlex `W2008870058`). Inspected abstract and bibliographic scope (1058 characters of registry abstract text; `305` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2254216` bytes, SHA-256 `e2b10060e3ca98f4ab175c23856e1f783f5f25bc37f39930b0a5f9f9264d5aca`) and full registry metadata snapshot (SHA-256 `8889f550c8b2543a02a2868cc144ccc5c82d9ce7b54d94c133db30225562d46d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
