---
title: "Equilibrium Pricing of Bitcoin Options With Stochastic Volatility, Jumps, and Liquidity Risk"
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
reference_key: "li-2025-equilibrium-pricing-bitcoin"
---
# Equilibrium Pricing of Bitcoin Options With Stochastic Volatility, Jumps, and Liquidity Risk

This record registers and evaluates *Equilibrium Pricing of Bitcoin Options With Stochastic Volatility, Jumps, and Liquidity Risk* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Li, J. (2025). *Equilibrium Pricing of Bitcoin Options With Stochastic Volatility, Jumps, and Liquidity Risk*. Journal of Futures Markets. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/fut.70058).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "li-2025-equilibrium-pricing-bitcoin",
  "type": "article-journal",
  "title": "Equilibrium Pricing of Bitcoin Options With Stochastic Volatility, Jumps, and Liquidity Risk",
  "author": [
    {
      "given": "Jingrui",
      "family": "Li"
    }
  ],
  "container-title": "Journal of Futures Markets",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1002/fut.70058",
  "DOI": "10.1002/fut.70058"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/fut.70058`, OpenAlex `W4415650501`). Inspected abstract and bibliographic scope (1070 characters of registry abstract text; `3` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a7887eb218b54cfbbd711393b3d97b64852a0886185fc52d94af5a3fad6ad7b9`) are staged outside version control under gitignored `literature/downloads/metadata/li-2025-equilibrium-pricing-bitcoin.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `22/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
