---
title: "Unspanned Stochastic Volatility and the Pricing of Commodity Derivatives"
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
reference_key: "trolle-2009-unspanned-stochastic-pricing"
---
# Unspanned Stochastic Volatility and the Pricing of Commodity Derivatives

This record registers and evaluates *Unspanned Stochastic Volatility and the Pricing of Commodity Derivatives* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Trolle, A. B., & Schwartz, E. S. (2009). *Unspanned Stochastic Volatility and the Pricing of Commodity Derivatives*. Review of Financial Studies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rfs/hhp036).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "trolle-2009-unspanned-stochastic-pricing",
  "type": "article-journal",
  "title": "Unspanned Stochastic Volatility and the Pricing of Commodity Derivatives",
  "author": [
    {
      "given": "Anders B.",
      "family": "Trolle"
    },
    {
      "given": "Eduardo S.",
      "family": "Schwartz"
    }
  ],
  "container-title": "Review of Financial Studies",
  "issued": {
    "date-parts": [
      [
        2009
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
  "URL": "https://doi.org/10.1093/rfs/hhp036",
  "DOI": "10.1093/rfs/hhp036"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rfs/hhp036`, OpenAlex `W3125515276`). Inspected abstract and bibliographic scope (628 characters of registry abstract text; `361` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f1f834b2eef49c4084a6aeda05e37f7fef2a7bb28f5b3f197983f3a0c783f1fd`) are staged outside version control under gitignored `literature/downloads/metadata/trolle-2009-unspanned-stochastic-pricing.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
