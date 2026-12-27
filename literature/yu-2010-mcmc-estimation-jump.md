---
title: "MCMC ESTIMATION OF LÉVY JUMP MODELS USING STOCK AND OPTION PRICES"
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
reference_key: "yu-2010-mcmc-estimation-jump"
---
# MCMC ESTIMATION OF LÉVY JUMP MODELS USING STOCK AND OPTION PRICES

This record registers and evaluates *MCMC ESTIMATION OF LÉVY JUMP MODELS USING STOCK AND OPTION PRICES* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yu, C. L., Li, H., & Wells, M. T. (2010). *MCMC ESTIMATION OF LÉVY JUMP MODELS USING STOCK AND OPTION PRICES*. Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1467-9965.2010.00439.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "yu-2010-mcmc-estimation-jump",
  "type": "article-journal",
  "title": "MCMC ESTIMATION OF L\u00c9VY JUMP MODELS USING STOCK AND OPTION PRICES",
  "author": [
    {
      "given": "Cindy Long",
      "family": "Yu"
    },
    {
      "given": "Haitao",
      "family": "Li"
    },
    {
      "given": "Martin T.",
      "family": "Wells"
    }
  ],
  "container-title": "Mathematical Finance",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.1111/j.1467-9965.2010.00439.x",
  "DOI": "10.1111/j.1467-9965.2010.00439.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1467-9965.2010.00439.x`, OpenAlex `W1909638435`). Inspected abstract and bibliographic scope (766 characters of registry abstract text; `53` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0e3636075c618fdf8ce07739a5f7e5a13c34293e967641c8eafd8fb5c61f5401`) are staged outside version control under gitignored `literature/downloads/metadata/yu-2010-mcmc-estimation-jump.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
