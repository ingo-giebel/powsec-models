---
title: "Option Pricing under the Double Exponential Jump-Diffusion Model with Stochastic Volatility and Interest Rate"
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
reference_key: "chen-2017-option-pricing-double"
---
# Option Pricing under the Double Exponential Jump-Diffusion Model with Stochastic Volatility and Interest Rate

This record registers and evaluates *Option Pricing under the Double Exponential Jump-Diffusion Model with Stochastic Volatility and Interest Rate* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, R., Li, Z., Zeng, L., Yu, L., Lin, Q., & Liu, J. (2017). *Option Pricing under the Double Exponential Jump-Diffusion Model with Stochastic Volatility and Interest Rate*. Journal of Management Science and Engineering. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3724/sp.j.1383.204012).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2017-option-pricing-double",
  "type": "article-journal",
  "title": "Option Pricing under the Double Exponential Jump-Diffusion Model with Stochastic Volatility and Interest Rate",
  "author": [
    {
      "given": "Rongda",
      "family": "Chen"
    },
    {
      "given": "Zexi",
      "family": "Li"
    },
    {
      "given": "LiYuan",
      "family": "Zeng"
    },
    {
      "given": "Lean",
      "family": "Yu"
    },
    {
      "given": "Qi",
      "family": "Lin"
    },
    {
      "given": "Jia",
      "family": "Liu"
    }
  ],
  "container-title": "Journal of Management Science and Engineering",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.3724/sp.j.1383.204012",
  "DOI": "10.3724/sp.j.1383.204012"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3724/sp.j.1383.204012`, OpenAlex `W2779735730`). Inspected abstract and bibliographic scope (1087 characters of registry abstract text; `11` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `b7f03e382953cb821a61ecc32236d18b95919300aa111c1c6b466e528b11b30c`) are staged outside version control under gitignored `literature/downloads/metadata/chen-2017-option-pricing-double.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
