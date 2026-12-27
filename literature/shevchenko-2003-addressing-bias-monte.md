---
title: "Addressing the bias in Monte Carlo pricing of multi-asset options with multiple barriers through discrete sampling"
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
reference_key: "shevchenko-2003-addressing-bias-monte"
---
# Addressing the bias in Monte Carlo pricing of multi-asset options with multiple barriers through discrete sampling

This record registers and evaluates *Addressing the bias in Monte Carlo pricing of multi-asset options with multiple barriers through discrete sampling* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Shevchenko, P. V. (2003). *Addressing the bias in Monte Carlo pricing of multi-asset options with multiple barriers through discrete sampling*. The Journal of Computational Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21314/jcf.2003.104).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "shevchenko-2003-addressing-bias-monte",
  "type": "article-journal",
  "title": "Addressing the bias in Monte Carlo pricing of multi-asset options with multiple barriers through discrete sampling",
  "author": [
    {
      "given": "Pavel V.",
      "family": "Shevchenko"
    }
  ],
  "container-title": "The Journal of Computational Finance",
  "issued": {
    "date-parts": [
      [
        2003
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
  "URL": "https://doi.org/10.21314/jcf.2003.104",
  "DOI": "10.21314/jcf.2003.104"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21314/jcf.2003.104`, arXiv `0904.1157`, OpenAlex `W2952058382`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `25` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `338030` bytes, SHA-256 `5eda1a0f547ba1fbf40439e616142b3bd1f137d843178895100ac0a688dd5bd4`) and full registry metadata snapshot (SHA-256 `5f1cba4eff1a97f9b20a7ea3d869d810b8e2b6f9d0738130c3c13dd3d23793aa`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Shevchenko (2003) discrete-sampling bias analysis for multi-asset and multi-barrier Monte Carlo engines, barring naive multiplication of marginal hit probabilities. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
