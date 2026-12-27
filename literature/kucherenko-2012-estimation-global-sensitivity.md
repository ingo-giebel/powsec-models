---
title: "Estimation of global sensitivity indices for models with dependent variables"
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
reference_key: "kucherenko-2012-estimation-global-sensitivity"
---
# Estimation of global sensitivity indices for models with dependent variables

This record registers and evaluates *Estimation of global sensitivity indices for models with dependent variables* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kucherenko, S. S., Tarantola, S., & Annoni, P. (2012). *Estimation of global sensitivity indices for models with dependent variables*. Computer Physics Communications, *183*(4), 937-946. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.cpc.2011.12.020).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kucherenko-2012-estimation-global-sensitivity",
  "type": "article-journal",
  "title": "Estimation of global sensitivity indices for models with dependent variables",
  "author": [
    {
      "given": "Sergei S.",
      "family": "Kucherenko"
    },
    {
      "given": "Stefano",
      "family": "Tarantola"
    },
    {
      "given": "Paola",
      "family": "Annoni"
    }
  ],
  "container-title": "Computer Physics Communications",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://doi.org/10.1016/j.cpc.2011.12.020",
  "DOI": "10.1016/j.cpc.2011.12.020",
  "volume": "183",
  "issue": "4",
  "page": "937-946"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.cpc.2011.12.020`, OpenAlex `W2053411831`). Inspected registry bibliographic record, venue classification, and citation metadata (`428` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `207e59982fe1eeb41f7f0f388e394aec68947c44707a2fd7df5b4c3beb276f4a`) are staged outside version control under gitignored `literature/downloads/metadata/kucherenko-2012-estimation-global-sensitivity.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Kucherenko, Tarantola, & Annoni (2012) global variance-based sensitivity indices for correlated economic inputs where independent column swaps create impossible states. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
