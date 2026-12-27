---
title: "Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates"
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
reference_key: "sobol-2001-global-sensitivity-indices"
---
# Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates

This record registers and evaluates *Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sobol, I. M. (2001). *Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates*. Mathematics and Computers in Simulation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/s0378-4754(00)00270-6).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sobol-2001-global-sensitivity-indices",
  "type": "article-journal",
  "title": "Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates",
  "author": [
    {
      "given": "Ilya M.",
      "family": "Sobol"
    }
  ],
  "container-title": "Mathematics and Computers in Simulation",
  "issued": {
    "date-parts": [
      [
        2001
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
  "URL": "https://doi.org/10.1016/s0378-4754(00)00270-6",
  "DOI": "10.1016/s0378-4754(00)00270-6"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/s0378-4754(00)00270-6`, OpenAlex `W2101589741`). Inspected registry bibliographic record, venue classification, and citation metadata (`7923` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `2e74d6481db8372d799bd66b33cfd217085ba6a8e827b3b00b91d2a9acb38b3f`) are staged outside version control under gitignored `literature/downloads/metadata/sobol-2001-global-sensitivity-indices.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Sobol (2001) global variance-based sensitivity indices for nonlinear mathematical models. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
