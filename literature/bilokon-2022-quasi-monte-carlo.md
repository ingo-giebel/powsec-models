---
title: "Quasi-Monte Carlo Methods for Calculating Derivatives Sensitivities on the GPU"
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
reference_key: "bilokon-2022-quasi-monte-carlo"
---
# Quasi-Monte Carlo Methods for Calculating Derivatives Sensitivities on the GPU

This record registers and evaluates *Quasi-Monte Carlo Methods for Calculating Derivatives Sensitivities on the GPU* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bilokon, P., Kucherenko, S. S., & Williams, C. (2022). *Quasi-Monte Carlo Methods for Calculating Derivatives Sensitivities on the GPU*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.4227386).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bilokon-2022-quasi-monte-carlo",
  "type": "report",
  "title": "Quasi-Monte Carlo Methods for Calculating Derivatives Sensitivities on the GPU",
  "author": [
    {
      "given": "Paul",
      "family": "Bilokon"
    },
    {
      "given": "Sergei S.",
      "family": "Kucherenko"
    },
    {
      "given": "Casey",
      "family": "Williams"
    }
  ],
  "publisher": "SSRN",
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
  "URL": "https://doi.org/10.2139/ssrn.4227386",
  "DOI": "10.2139/ssrn.4227386"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.4227386`, arXiv `2209.11337`, OpenAlex `W4312892470`). Inspected registry bibliographic record, venue classification, and citation metadata (`2` recorded citations at verification). A verified local artifact (`application/pdf`, `853925` bytes, SHA-256 `15c5a8933cc45068a0bbbbc29519c5518b313f1ac51970c8465e84e2cbdd9edd`) and full registry metadata snapshot (SHA-256 `d1a2df3a01a399ef3b81ec45df6ca338cb8529656873e3ce6322bf826dc7adc3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `60/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `9/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
