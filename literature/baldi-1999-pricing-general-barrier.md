---
title: "Pricing General Barrier Options: A Numerical Approach Using Sharp Large Deviations"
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
reference_key: "baldi-1999-pricing-general-barrier"
---
# Pricing General Barrier Options: A Numerical Approach Using Sharp Large Deviations

This record registers and evaluates *Pricing General Barrier Options: A Numerical Approach Using Sharp Large Deviations* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Baldi, P., Caramellino, L., & Iovino, M. G. (1999). *Pricing General Barrier Options: A Numerical Approach Using Sharp Large Deviations*. Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/1467-9965.t01-1-00071).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "baldi-1999-pricing-general-barrier",
  "type": "article-journal",
  "title": "Pricing General Barrier Options: A Numerical Approach Using Sharp Large Deviations",
  "author": [
    {
      "given": "Paolo",
      "family": "Baldi"
    },
    {
      "given": "Lucia",
      "family": "Caramellino"
    },
    {
      "given": "Maria Gabriella",
      "family": "Iovino"
    }
  ],
  "container-title": "Mathematical Finance",
  "issued": {
    "date-parts": [
      [
        1999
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
  "URL": "https://doi.org/10.1111/1467-9965.t01-1-00071",
  "DOI": "10.1111/1467-9965.t01-1-00071"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/1467-9965.t01-1-00071`, OpenAlex `W2034029549`). Inspected abstract and bibliographic scope (331 characters of registry abstract text; `84` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `bfc8f522afcf7e63f1b20e3b697a906c709acb6642f50de07b93412913ad4e54`) are staged outside version control under gitignored `literature/downloads/metadata/baldi-1999-pricing-general-barrier.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Baldi, Caramellino, & Iovino (1999) sharp large-deviations intrastep barrier crossing approximation benchmark. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
