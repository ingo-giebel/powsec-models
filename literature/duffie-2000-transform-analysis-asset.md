---
title: "Transform Analysis and Asset Pricing for Affine Jump-diffusions"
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
reference_key: "duffie-2000-transform-analysis-asset"
---
# Transform Analysis and Asset Pricing for Affine Jump-diffusions

This record registers and evaluates *Transform Analysis and Asset Pricing for Affine Jump-diffusions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Duffie, D., Pan, J., & Singleton, K. J. (2000). *Transform Analysis and Asset Pricing for Affine Jump-diffusions*. Econometrica. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/1468-0262.00164).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "duffie-2000-transform-analysis-asset",
  "type": "article-journal",
  "title": "Transform Analysis and Asset Pricing for Affine Jump-diffusions",
  "author": [
    {
      "given": "Darrell",
      "family": "Duffie"
    },
    {
      "given": "Jun",
      "family": "Pan"
    },
    {
      "given": "Kenneth J.",
      "family": "Singleton"
    }
  ],
  "container-title": "Econometrica",
  "issued": {
    "date-parts": [
      [
        2000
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
  "URL": "https://doi.org/10.1111/1468-0262.00164",
  "DOI": "10.1111/1468-0262.00164"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/1468-0262.00164`, OpenAlex `W3123321876`). Inspected abstract and bibliographic scope (748 characters of registry abstract text; `3332` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f369f517c2d220d045bd623c01307a60422a0ba00f1bc112bee97c57485e342d`) are staged outside version control under gitignored `literature/downloads/metadata/duffie-2000-transform-analysis-asset.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Duffie-Pan-Singleton (2000) Econometrica affine jump-diffusion transform analysis. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
