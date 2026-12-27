---
title: "A Jump-Diffusion Model for Option Pricing"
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
reference_key: "kou-2002-jump-diffusion-model"
---
# A Jump-Diffusion Model for Option Pricing

This record registers and evaluates *A Jump-Diffusion Model for Option Pricing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kou, S. (2002). *A Jump-Diffusion Model for Option Pricing*. Management Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/mnsc.48.8.1086.166).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kou-2002-jump-diffusion-model",
  "type": "article-journal",
  "title": "A Jump-Diffusion Model for Option Pricing",
  "author": [
    {
      "given": "Steven",
      "family": "Kou"
    }
  ],
  "container-title": "Management Science",
  "issued": {
    "date-parts": [
      [
        2002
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
  "URL": "https://doi.org/10.1287/mnsc.48.8.1086.166",
  "DOI": "10.1287/mnsc.48.8.1086.166"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/mnsc.48.8.1086.166`, OpenAlex `W3122167020`). Inspected abstract and bibliographic scope (912 characters of registry abstract text; `2305` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `eaaa4801fdfc76d23897c6cce43c3a9338dc0172670620b41c7cace6b6f8c4ec`) are staged outside version control under gitignored `literature/downloads/metadata/kou-2002-jump-diffusion-model.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Kou (2002) double-exponential asymmetric jump-diffusion tail comparison benchmark. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
