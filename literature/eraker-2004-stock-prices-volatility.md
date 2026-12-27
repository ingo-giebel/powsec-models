---
title: "Do Stock Prices and Volatility Jump? Reconciling Evidence from Spot and Option Prices"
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
reference_key: "eraker-2004-stock-prices-volatility"
---
# Do Stock Prices and Volatility Jump? Reconciling Evidence from Spot and Option Prices

This record registers and evaluates *Do Stock Prices and Volatility Jump? Reconciling Evidence from Spot and Option Prices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Eraker, B. (2004). *Do Stock Prices and Volatility Jump? Reconciling Evidence from Spot and Option Prices*. The Journal of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1540-6261.2004.00666.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "eraker-2004-stock-prices-volatility",
  "type": "article-journal",
  "title": "Do Stock Prices and Volatility Jump? Reconciling Evidence from Spot and Option Prices",
  "author": [
    {
      "given": "Bj\u00f8rn",
      "family": "Eraker"
    }
  ],
  "container-title": "The Journal of Finance",
  "issued": {
    "date-parts": [
      [
        2004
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
  "URL": "https://doi.org/10.1111/j.1540-6261.2004.00666.x",
  "DOI": "10.1111/j.1540-6261.2004.00666.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1540-6261.2004.00666.x`, OpenAlex `W2166536772`). Inspected abstract and bibliographic scope (637 characters of registry abstract text; `1148` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `dc295d753de5e27c7e1c319279a46d879a35ed8a823ca78014956e1f80e8153c`) are staged outside version control under gitignored `literature/downloads/metadata/eraker-2004-stock-prices-volatility.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `23/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
