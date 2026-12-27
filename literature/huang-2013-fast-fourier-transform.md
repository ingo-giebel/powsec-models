---
title: "Fast Fourier Transform Based Power Option Pricing with Stochastic Interest Rate, Volatility, and Jump Intensity"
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
reference_key: "huang-2013-fast-fourier-transform"
---
# Fast Fourier Transform Based Power Option Pricing with Stochastic Interest Rate, Volatility, and Jump Intensity

This record registers and evaluates *Fast Fourier Transform Based Power Option Pricing with Stochastic Interest Rate, Volatility, and Jump Intensity* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Huang, J., Zhu, W., & Ruan, X. (2013). *Fast Fourier Transform Based Power Option Pricing with Stochastic Interest Rate, Volatility, and Jump Intensity*. Journal of Applied Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1155/2013/875606).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "huang-2013-fast-fourier-transform",
  "type": "article-journal",
  "title": "Fast Fourier Transform Based Power Option Pricing with Stochastic Interest Rate, Volatility, and Jump Intensity",
  "author": [
    {
      "given": "Jiexiang",
      "family": "Huang"
    },
    {
      "given": "Wenli",
      "family": "Zhu"
    },
    {
      "given": "Xinfeng",
      "family": "Ruan"
    }
  ],
  "container-title": "Journal of Applied Mathematics",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1155/2013/875606",
  "DOI": "10.1155/2013/875606"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1155/2013/875606`, OpenAlex `W2163451434`). Inspected abstract and bibliographic scope (674 characters of registry abstract text; `6` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c01ab0e08c07202f17108fc228af6cf6b79f23ffd1bde3ce46c618c6c2849427`) are staged outside version control under gitignored `literature/downloads/metadata/huang-2013-fast-fourier-transform.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
