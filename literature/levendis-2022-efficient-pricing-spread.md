---
title: "Efficient Pricing of Spread Options with Stochastic Rates and Stochastic Volatility"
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
reference_key: "levendis-2022-efficient-pricing-spread"
---
# Efficient Pricing of Spread Options with Stochastic Rates and Stochastic Volatility

This record registers and evaluates *Efficient Pricing of Spread Options with Stochastic Rates and Stochastic Volatility* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Levendis, A., & Maré, E. (2022). *Efficient Pricing of Spread Options with Stochastic Rates and Stochastic Volatility*. Journal of risk and financial management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/jrfm15110504).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "levendis-2022-efficient-pricing-spread",
  "type": "article-journal",
  "title": "Efficient Pricing of Spread Options with Stochastic Rates and Stochastic Volatility",
  "author": [
    {
      "given": "Alexis",
      "family": "Levendis"
    },
    {
      "given": "Eben",
      "family": "Mar\u00e9"
    }
  ],
  "container-title": "Journal of risk and financial management",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.3390/jrfm15110504",
  "DOI": "10.3390/jrfm15110504"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/jrfm15110504`, OpenAlex `W4308122994`). Inspected abstract and bibliographic scope (820 characters of registry abstract text; `6` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c3ba066381deddc97b57bfde6188f9b41f61bf87fd27e25215816b7577880f9c`) are staged outside version control under gitignored `literature/downloads/metadata/levendis-2022-efficient-pricing-spread.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
