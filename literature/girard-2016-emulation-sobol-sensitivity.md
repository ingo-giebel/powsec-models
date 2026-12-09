---
title: "Emulation and Sobol' sensitivity analysis of an atmospheric dispersion model applied to the Fukushima nuclear accident"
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
reference_key: "girard-2016-emulation-sobol-sensitivity"
---
# Emulation and Sobol' sensitivity analysis of an atmospheric dispersion model applied to the Fukushima nuclear accident

This record registers and evaluates *Emulation and Sobol' sensitivity analysis of an atmospheric dispersion model applied to the Fukushima nuclear accident* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Girard, S., Mallet, V., Korsakissok, I., & Mathieu, A. (2016). *Emulation and Sobol' sensitivity analysis of an atmospheric dispersion model applied to the Fukushima nuclear accident*. Journal of Geophysical Research Atmospheres. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/2015jd023993).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "girard-2016-emulation-sobol-sensitivity",
  "type": "article-journal",
  "title": "Emulation and Sobol' sensitivity analysis of an atmospheric dispersion model applied to the Fukushima nuclear accident",
  "author": [
    {
      "given": "Sylvain",
      "family": "Girard"
    },
    {
      "given": "Vivien",
      "family": "Mallet"
    },
    {
      "given": "Ir\u00e8ne",
      "family": "Korsakissok"
    },
    {
      "given": "Anne",
      "family": "Mathieu"
    }
  ],
  "container-title": "Journal of Geophysical Research Atmospheres",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1002/2015jd023993",
  "DOI": "10.1002/2015jd023993"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/2015jd023993`, OpenAlex `W2810544203`). Inspected abstract and bibliographic scope (1197 characters of registry abstract text; `70` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `4bdbdeec1d5d8ba517b44a1b71dd2635c7141cc3b2d28f5a243e7ce3fa381d1e`) are staged outside version control under gitignored `literature/downloads/metadata/girard-2016-emulation-sobol-sensitivity.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
