---
title: "Pricing barrier options by a regime switching model"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "henriksen-2010-pricing-barrier-options"
---
# Pricing barrier options by a regime switching model

This record registers and evaluates *Pricing barrier options by a regime switching model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Henriksen, P. N. (2010). *Pricing barrier options by a regime switching model*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697680903567160).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "henriksen-2010-pricing-barrier-options",
  "type": "article-journal",
  "title": "Pricing barrier options by a regime switching model",
  "author": [
    {
      "given": "P\u00e5l Nicolai",
      "family": "Henriksen"
    }
  ],
  "container-title": "Quantitative Finance",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.1080/14697680903567160",
  "DOI": "10.1080/14697680903567160"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697680903567160`, OpenAlex `W2142631455`). Inspected abstract and bibliographic scope (649 characters of registry abstract text; `20` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f336e247171e3f907f4ed5cdc8a5860d2f3d83062afa801602051bdb2fe0781d`) are staged outside version control under gitignored `literature/downloads/metadata/henriksen-2010-pricing-barrier-options.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
