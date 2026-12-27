---
title: "Better estimation of small sobol' sensitivity indices"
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
reference_key: "owen-2013-better-estimation-small"
---
# Better estimation of small sobol' sensitivity indices

This record registers and evaluates *Better estimation of small sobol' sensitivity indices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Owen, A. B. (2013). *Better estimation of small sobol' sensitivity indices*. ACM Transactions on Modeling and Computer Simulation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/2457459.2457460).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "owen-2013-better-estimation-small",
  "type": "article-journal",
  "title": "Better estimation of small sobol' sensitivity indices",
  "author": [
    {
      "given": "Art B.",
      "family": "Owen"
    }
  ],
  "container-title": "ACM Transactions on Modeling and Computer Simulation",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1145/2457459.2457460",
  "DOI": "10.1145/2457459.2457460"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/2457459.2457460`, arXiv `1204.4763`, OpenAlex `W1980609382`). Inspected abstract and bibliographic scope (500 characters of registry abstract text; `156` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `136397` bytes, SHA-256 `c8316f9a52d1fb662b5b9e24be30a72602604f51932b41a00e022770ad882dd7`) and full registry metadata snapshot (SHA-256 `4f68930232b66deef4ac854ba34077bb7ff56f404695ef94e3f5e4812e13d37f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Owen (2013) TOMACS improved estimators for small Sobol sensitivity indices in rare-event tail regimes. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
