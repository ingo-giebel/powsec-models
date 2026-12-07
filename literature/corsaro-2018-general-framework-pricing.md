---
title: "A general framework for pricing Asian options under stochastic volatility on parallel architectures"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "corsaro-2018-general-framework-pricing"
---
# A general framework for pricing Asian options under stochastic volatility on parallel architectures

This record registers and evaluates *A general framework for pricing Asian options under stochastic volatility on parallel architectures* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Corsaro, S., Kyriakou, I., Marazzina, D., & Marino, Z. (2018). *A general framework for pricing Asian options under stochastic volatility on parallel architectures*. European Journal of Operational Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ejor.2018.07.017).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "corsaro-2018-general-framework-pricing",
  "type": "article-journal",
  "title": "A general framework for pricing Asian options under stochastic volatility on parallel architectures",
  "author": [
    {
      "given": "Stefania",
      "family": "Corsaro"
    },
    {
      "given": "Ioannis",
      "family": "Kyriakou"
    },
    {
      "given": "Daniele",
      "family": "Marazzina"
    },
    {
      "given": "Zelda",
      "family": "Marino"
    }
  ],
  "container-title": "European Journal of Operational Research",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1016/j.ejor.2018.07.017",
  "DOI": "10.1016/j.ejor.2018.07.017"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ejor.2018.07.017`, OpenAlex `W2885076443`). Inspected registry bibliographic record, venue classification, and citation metadata (`27` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3d43fcbe946dd6fca27bc74593aff821278104fb370a235a847ee1e2062edf0f`) are staged outside version control under gitignored `literature/downloads/metadata/corsaro-2018-general-framework-pricing.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
