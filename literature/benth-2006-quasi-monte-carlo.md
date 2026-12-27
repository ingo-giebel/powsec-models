---
title: "A QUASI-MONTE CARLO ALGORITHM FOR THE NORMAL INVERSE GAUSSIAN DISTRIBUTION AND VALUATION OF FINANCIAL DERIVATIVES"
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
reference_key: "benth-2006-quasi-monte-carlo"
---
# A QUASI-MONTE CARLO ALGORITHM FOR THE NORMAL INVERSE GAUSSIAN DISTRIBUTION AND VALUATION OF FINANCIAL DERIVATIVES

This record registers and evaluates *A QUASI-MONTE CARLO ALGORITHM FOR THE NORMAL INVERSE GAUSSIAN DISTRIBUTION AND VALUATION OF FINANCIAL DERIVATIVES* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Benth, F. E., Groth, M., & Kettler, P. C. (2006). *A QUASI-MONTE CARLO ALGORITHM FOR THE NORMAL INVERSE GAUSSIAN DISTRIBUTION AND VALUATION OF FINANCIAL DERIVATIVES*. International Journal of Theoretical and Applied Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1142/s0219024906003810).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "benth-2006-quasi-monte-carlo",
  "type": "article-journal",
  "title": "A QUASI-MONTE CARLO ALGORITHM FOR THE NORMAL INVERSE GAUSSIAN DISTRIBUTION AND VALUATION OF FINANCIAL DERIVATIVES",
  "author": [
    {
      "given": "Fred Espen",
      "family": "Benth"
    },
    {
      "given": "Martin",
      "family": "Groth"
    },
    {
      "given": "Paul Carlisle",
      "family": "Kettler"
    }
  ],
  "container-title": "International Journal of Theoretical and Applied Finance",
  "issued": {
    "date-parts": [
      [
        2006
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
  "URL": "https://doi.org/10.1142/s0219024906003810",
  "DOI": "10.1142/s0219024906003810"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1142/s0219024906003810`, OpenAlex `W1996697006`). Inspected abstract and bibliographic scope (936 characters of registry abstract text; `22` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `7a8073f450efa6408b171c887f1a8c9a299b5f58c8bbd593774e008fda13d4d5`) are staged outside version control under gitignored `literature/downloads/metadata/benth-2006-quasi-monte-carlo.json`; unauthenticated publisher HTTP retrieval returned a landing, redirect, or anti-bot challenge shell rather than verifiable primary full text, so no local full-text artifact is claimed.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
