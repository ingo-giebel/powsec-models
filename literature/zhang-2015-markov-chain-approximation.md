---
title: "Markov Chain Approximation Method for Pricing Barrier Options with Stochastic Volatility and Jump"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "zhang-2015-markov-chain-approximation"
---
# Markov Chain Approximation Method for Pricing Barrier Options with Stochastic Volatility and Jump

This record registers and evaluates *Markov Chain Approximation Method for Pricing Barrier Options with Stochastic Volatility and Jump* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, S. (2015). *Markov Chain Approximation Method for Pricing Barrier Options with Stochastic Volatility and Jump*. International Conference on Management, Computer and Education Informatization. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2991/mcei-15.2015.33).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2015-markov-chain-approximation",
  "type": "paper-conference",
  "title": "Markov Chain Approximation Method for Pricing Barrier Options with Stochastic Volatility and Jump",
  "author": [
    {
      "given": "Sumei",
      "family": "Zhang"
    }
  ],
  "container-title": "International Conference on Management, Computer and Education Informatization",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.2991/mcei-15.2015.33",
  "DOI": "10.2991/mcei-15.2015.33"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2991/mcei-15.2015.33`, OpenAlex `W2321695725`). Inspected abstract and bibliographic scope (810 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1693571` bytes, SHA-256 `6a0461f014058b4cfb4efc5384efedcfadec96fab35f0a3442f7c61d633fa6ce`) and full registry metadata snapshot (SHA-256 `abfc798be715a0ccf36152bf2dc8235758331ff70ca9ded7f7ceba653564afe7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
