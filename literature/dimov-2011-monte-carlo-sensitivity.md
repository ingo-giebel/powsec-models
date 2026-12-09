---
title: "Monte Carlo sensitivity analysis of an Eulerian large-scale air pollution model"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "dimov-2011-monte-carlo-sensitivity"
---
# Monte Carlo sensitivity analysis of an Eulerian large-scale air pollution model

This record registers and evaluates *Monte Carlo sensitivity analysis of an Eulerian large-scale air pollution model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dimov, I., Georgieva, R., & Ostromsky, T. (2011). *Monte Carlo sensitivity analysis of an Eulerian large-scale air pollution model*. Reliability Engineering & System Safety. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ress.2011.06.007).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "dimov-2011-monte-carlo-sensitivity",
  "type": "article-journal",
  "title": "Monte Carlo sensitivity analysis of an Eulerian large-scale air pollution model",
  "author": [
    {
      "given": "Ivan",
      "family": "Dimov"
    },
    {
      "given": "Rayna",
      "family": "Georgieva"
    },
    {
      "given": "Tzvetan",
      "family": "Ostromsky"
    }
  ],
  "container-title": "Reliability Engineering & System Safety",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://doi.org/10.1016/j.ress.2011.06.007",
  "DOI": "10.1016/j.ress.2011.06.007"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ress.2011.06.007`, OpenAlex `W2071710661`). Inspected registry bibliographic record, venue classification, and citation metadata (`19` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `5ae358c06a9c7e22050396e4fa99c92ac69286690f34301a52188a0d7800aaeb`) are staged outside version control under gitignored `literature/downloads/metadata/dimov-2011-monte-carlo-sensitivity.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `88/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Kucherenko et al. (2012) generalization of Sobol global sensitivity indices for dependent inputs. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
