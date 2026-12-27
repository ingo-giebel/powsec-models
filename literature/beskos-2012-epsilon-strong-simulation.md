---
title: "Epsilon-Strong Simulation of the Brownian Path"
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
reference_key: "beskos-2012-epsilon-strong-simulation"
---
# Epsilon-Strong Simulation of the Brownian Path

This record registers and evaluates *Epsilon-Strong Simulation of the Brownian Path* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Beskos, A., Peluchetti, S., & Roberts, G. O. (2012). *Epsilon-Strong Simulation of the Brownian Path*. Bernoulli. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3150/11-bej383).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "beskos-2012-epsilon-strong-simulation",
  "type": "article-journal",
  "title": "Epsilon-Strong Simulation of the Brownian Path",
  "author": [
    {
      "given": "Alexandros",
      "family": "Beskos"
    },
    {
      "given": "Stefano",
      "family": "Peluchetti"
    },
    {
      "given": "Gareth O.",
      "family": "Roberts"
    }
  ],
  "container-title": "Bernoulli",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://doi.org/10.3150/11-bej383",
  "DOI": "10.3150/11-bej383"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3150/11-bej383`, arXiv `1110.0110`, OpenAlex `W2072883253`). Inspected abstract and bibliographic scope (1070 characters of registry abstract text; `20` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `500377` bytes, SHA-256 `e219e0affb0dddcd59c725b0ebc6fd6cd3e0c99230107b603b7631ad1132727e`) and full registry metadata snapshot (SHA-256 `137f15e783049362428b8301eeada3cb37cb1cf4d5455439259133b8054a4ecf`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Beskos, Peluchetti, & Roberts (2012) epsilon-strong Brownian path simulation bounding intrastep extrema under general diffusion dynamics. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
