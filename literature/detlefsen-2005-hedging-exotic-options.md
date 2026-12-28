---
title: "Hedging Exotic Options in Stochastic Volatility and Jump Diffusion Models"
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
reference_key: "detlefsen-2005-hedging-exotic-options"
---
# Hedging Exotic Options in Stochastic Volatility and Jump Diffusion Models

This record registers and evaluates *Hedging Exotic Options in Stochastic Volatility and Jump Diffusion Models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Detlefsen, K. (2005). *Hedging Exotic Options in Stochastic Volatility and Jump Diffusion Models* [Master's thesis, Humboldt-Universität zu Berlin]. Retrieved December 7, 2026, from [primary source](https://doi.org/10.18452/14028).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "detlefsen-2005-hedging-exotic-options",
  "type": "thesis",
  "title": "Hedging Exotic Options in Stochastic Volatility and Jump Diffusion Models",
  "author": [
    {
      "given": "Kai",
      "family": "Detlefsen"
    }
  ],
  "publisher": "Humboldt-Universit\u00e4t zu Berlin",
  "genre": "Master's thesis",
  "issued": {
    "date-parts": [
      [
        2005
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
  "URL": "https://doi.org/10.18452/14028",
  "DOI": "10.18452/14028"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.18452/14028`, OpenAlex `W2284980404`). Inspected abstract and bibliographic scope (671 characters of registry abstract text; `7` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e953759d3e3ed4ad3700401185c1f12b8ef2b0202dbdf83ab0ab27e25e19aa2e`) are staged outside version control under gitignored `literature/downloads/metadata/detlefsen-2005-hedging-exotic-options.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `21/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
