---
title: "Quasi-Monte Carlo Methods: What, Why, and How?"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "hickernell-2026-quasi-monte-carlo"
---
# Quasi-Monte Carlo Methods: What, Why, and How?

This record registers and evaluates *Quasi-Monte Carlo Methods: What, Why, and How?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hickernell, F. J., Kirk, N., & Sorokin, A. G. (2026). *Quasi-Monte Carlo Methods: What, Why, and How?*. Springer proceedings in mathematics & statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-032-10590-5_1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hickernell-2026-quasi-monte-carlo",
  "type": "paper-conference",
  "title": "Quasi-Monte Carlo Methods: What, Why, and How?",
  "author": [
    {
      "given": "Fred J.",
      "family": "Hickernell"
    },
    {
      "given": "Nathan",
      "family": "Kirk"
    },
    {
      "given": "Aleksei G.",
      "family": "Sorokin"
    }
  ],
  "container-title": "Springer proceedings in mathematics & statistics",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1007/978-3-032-10590-5_1",
  "DOI": "10.1007/978-3-032-10590-5_1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-032-10590-5_1`, arXiv `2502.03644`, OpenAlex `W4407244597`). Inspected registry bibliographic record, venue classification, and citation metadata (`12` recorded citations at verification). A verified local artifact (`application/pdf`, `1281262` bytes, SHA-256 `e20df9469ce8a89363f05c3f3148219ae88a9bf288db9e05198f95cbf504ce78`) and full registry metadata snapshot (SHA-256 `09d9f4b35e759c7c77c78b3b9c6f0b3e0ab6d58826dab8250b0d14625b30eeb0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
