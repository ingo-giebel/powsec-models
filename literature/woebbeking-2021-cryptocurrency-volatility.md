---
title: "Cryptocurrency volatility markets"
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
reference_key: "woebbeking-2021-cryptocurrency-volatility"
---
# Cryptocurrency volatility markets

This record registers and evaluates *Cryptocurrency volatility markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Woebbeking, F. (2021). *Cryptocurrency volatility markets*. Digital Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s42521-021-00037-3).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "woebbeking-2021-cryptocurrency-volatility",
  "type": "article-journal",
  "title": "Cryptocurrency volatility markets",
  "author": [
    {
      "given": "Fabian",
      "family": "Woebbeking"
    }
  ],
  "container-title": "Digital Finance",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1007/s42521-021-00037-3",
  "DOI": "10.1007/s42521-021-00037-3"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s42521-021-00037-3`, OpenAlex `W3187731129`). Inspected abstract and bibliographic scope (931 characters of registry abstract text; `58` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3130667` bytes, SHA-256 `d5fabc76c7ed32d697c70e3470e8e7cc49012e2f3a6a1b29f884c3d689156f47`) and full registry metadata snapshot (SHA-256 `b35058b2e2950dc2f9e7e0811957ac7f37b6ca441f2f7585e63c0188e3786774`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
