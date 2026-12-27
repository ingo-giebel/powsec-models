---
title: "A Stochastic Volatility Model With Realized Measures for Option Pricing"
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
reference_key: "bormetti-2019-stochastic-volatility-model"
---
# A Stochastic Volatility Model With Realized Measures for Option Pricing

This record registers and evaluates *A Stochastic Volatility Model With Realized Measures for Option Pricing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bormetti, G., Casarin, R., Corsi, F., & Livieri, G. (2019). *A Stochastic Volatility Model With Realized Measures for Option Pricing*. Journal of Business and Economic Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/07350015.2019.1604371).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bormetti-2019-stochastic-volatility-model",
  "type": "article-journal",
  "title": "A Stochastic Volatility Model With Realized Measures for Option Pricing",
  "author": [
    {
      "given": "Giacomo",
      "family": "Bormetti"
    },
    {
      "given": "Roberto",
      "family": "Casarin"
    },
    {
      "given": "Fulvio",
      "family": "Corsi"
    },
    {
      "given": "Giulia",
      "family": "Livieri"
    }
  ],
  "container-title": "Journal of Business and Economic Statistics",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1080/07350015.2019.1604371",
  "DOI": "10.1080/07350015.2019.1604371"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/07350015.2019.1604371`, OpenAlex `W2939489631`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `21` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1357583` bytes, SHA-256 `d4f064413f691ff7f9fc10ae1ec43ea867a2b1f0914bfacaa4b47b76e73c7a27`) and full registry metadata snapshot (SHA-256 `3482dbc5766da750fab2576b3a9aba0ae88866af440b822cce29efe1e5793f63`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
