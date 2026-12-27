---
title: "Quantifying Crypto Portfolio Risk: A Simulation-Based Framework Integrating Volatility, Hedging, Contagion, and Monte Carlo Modeling"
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
reference_key: "firouzi-2026-quantifying-crypto-portfolio"
---
# Quantifying Crypto Portfolio Risk: A Simulation-Based Framework Integrating Volatility, Hedging, Contagion, and Monte Carlo Modeling

This record registers and evaluates *Quantifying Crypto Portfolio Risk: A Simulation-Based Framework Integrating Volatility, Hedging, Contagion, and Monte Carlo Modeling* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Firouzi, K. (2026). *Quantifying Crypto Portfolio Risk: A Simulation-Based Framework Integrating Volatility, Hedging, Contagion, and Monte Carlo Modeling*. Statistics Optimization & Information Computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.19139/soic-2310-5070-3107).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "firouzi-2026-quantifying-crypto-portfolio",
  "type": "article-journal",
  "title": "Quantifying Crypto Portfolio Risk: A Simulation-Based Framework Integrating Volatility, Hedging, Contagion, and Monte Carlo Modeling",
  "author": [
    {
      "given": "Kiarash",
      "family": "Firouzi"
    }
  ],
  "container-title": "Statistics Optimization & Information Computing",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.19139/soic-2310-5070-3107",
  "DOI": "10.19139/soic-2310-5070-3107"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.19139/soic-2310-5070-3107`, arXiv `2507.08915`, OpenAlex `W4414688565`). Inspected abstract and bibliographic scope (1158 characters of registry abstract text; `3` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `868f155ec7d2d59209786f51ee08c424dad21ba1ff66cf25c45a4ee42bb20cc7`) are staged outside version control under gitignored `literature/downloads/metadata/firouzi-2026-quantifying-crypto-portfolio.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
