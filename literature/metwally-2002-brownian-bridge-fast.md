---
title: "Using Brownian Bridge for Fast Simulation of Jump-Diffusion Processes and Barrier Options"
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
reference_key: "metwally-2002-brownian-bridge-fast"
---
# Using Brownian Bridge for Fast Simulation of Jump-Diffusion Processes and Barrier Options

This record registers and evaluates *Using Brownian Bridge for Fast Simulation of Jump-Diffusion Processes and Barrier Options* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Metwally, S. A. K., & Atiya, A. F. (2002). *Using Brownian Bridge for Fast Simulation of Jump-Diffusion Processes and Barrier Options*. The Journal of Derivatives. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3905/jod.2002.319189).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "metwally-2002-brownian-bridge-fast",
  "type": "article-journal",
  "title": "Using Brownian Bridge for Fast Simulation of Jump-Diffusion Processes and Barrier Options",
  "author": [
    {
      "given": "Steve A. K.",
      "family": "Metwally"
    },
    {
      "given": "Amir F.",
      "family": "Atiya"
    }
  ],
  "container-title": "The Journal of Derivatives",
  "issued": {
    "date-parts": [
      [
        2002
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
  "URL": "https://doi.org/10.3905/jod.2002.319189",
  "DOI": "10.3905/jod.2002.319189"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3905/jod.2002.319189`, OpenAlex `W1967579607`). Inspected abstract and bibliographic scope (840 characters of registry abstract text; `122` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `5e27794b4da9182f182f9f36e8e57b6b68faa6c8e61caaa5bd14e6a214480a04`) are staged outside version control under gitignored `literature/downloads/metadata/metwally-2002-brownian-bridge-fast.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Metwally & Atiya (2002) Brownian-bridge algorithm conditioning strictly between sampled finite-activity jump instants for barrier crossing simulation. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
