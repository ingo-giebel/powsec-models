---
title: "Analytical valuation of a general form of barrier option with stochastic interest rate and jumps"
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
reference_key: "guillaume-2025-analytical-valuation-form"
---
# Analytical valuation of a general form of barrier option with stochastic interest rate and jumps

This record registers and evaluates *Analytical valuation of a general form of barrier option with stochastic interest rate and jumps* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Guillaume, T. (2025). *Analytical valuation of a general form of barrier option with stochastic interest rate and jumps*. Review of Derivatives Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s11147-025-09215-6).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "guillaume-2025-analytical-valuation-form",
  "type": "article-journal",
  "title": "Analytical valuation of a general form of barrier option with stochastic interest rate and jumps",
  "author": [
    {
      "given": "Tristan",
      "family": "Guillaume"
    }
  ],
  "container-title": "Review of Derivatives Research",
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
  "URL": "https://doi.org/10.1007/s11147-025-09215-6",
  "DOI": "10.1007/s11147-025-09215-6"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s11147-025-09215-6`, OpenAlex `W4411236530`). Inspected abstract and bibliographic scope (500 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2821693` bytes, SHA-256 `0450b8433e28897ad182a35bc553dc3fbaab6511c2383b43d35a0a617fa15b45`) and full registry metadata snapshot (SHA-256 `f8bf5cfa67e8a683a9e810c950d47d0b4fdbef16df0545e2fc4bd28357620367`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
