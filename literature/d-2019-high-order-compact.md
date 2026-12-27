---
title: "High-order compact finite difference scheme for option pricing in stochastic volatility jump models"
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
reference_key: "d-2019-high-order-compact"
---
# High-order compact finite difference scheme for option pricing in stochastic volatility jump models

This record registers and evaluates *High-order compact finite difference scheme for option pricing in stochastic volatility jump models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Düring, B., & Pitkin, A. (2019). *High-order compact finite difference scheme for option pricing in stochastic volatility jump models*. Journal of Computational and Applied Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.cam.2019.01.043).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "d-2019-high-order-compact",
  "type": "article-journal",
  "title": "High-order compact finite difference scheme for option pricing in stochastic volatility jump models",
  "author": [
    {
      "given": "Bertram",
      "family": "D\u00fcring"
    },
    {
      "given": "Alexander",
      "family": "Pitkin"
    }
  ],
  "container-title": "Journal of Computational and Applied Mathematics",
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
  "URL": "https://doi.org/10.1016/j.cam.2019.01.043",
  "DOI": "10.1016/j.cam.2019.01.043"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.cam.2019.01.043`, arXiv `1704.05308`, OpenAlex `W4246011329`). Inspected registry bibliographic record, venue classification, and citation metadata (`24` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `166da4137f1abb5b06e7016174957e769ed22101e702d8f99b82808a5525c93f`) are staged outside version control under gitignored `literature/downloads/metadata/d-2019-high-order-compact.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
