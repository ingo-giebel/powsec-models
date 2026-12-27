---
title: "Jumps and stochastic volatility in oil prices: Time series evidence"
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
reference_key: "larsson-2011-jumps-stochastic-volatility"
---
# Jumps and stochastic volatility in oil prices: Time series evidence

This record registers and evaluates *Jumps and stochastic volatility in oil prices: Time series evidence* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Larsson, K., & Nossman, M. (2011). *Jumps and stochastic volatility in oil prices: Time series evidence*. Energy Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.eneco.2010.12.016).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "larsson-2011-jumps-stochastic-volatility",
  "type": "article-journal",
  "title": "Jumps and stochastic volatility in oil prices: Time series evidence",
  "author": [
    {
      "given": "Karl",
      "family": "Larsson"
    },
    {
      "given": "Marcus",
      "family": "Nossman"
    }
  ],
  "container-title": "Energy Economics",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://doi.org/10.1016/j.eneco.2010.12.016",
  "DOI": "10.1016/j.eneco.2010.12.016"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.eneco.2010.12.016`, OpenAlex `W3124746870`). Inspected registry bibliographic record, venue classification, and citation metadata (`114` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `4a1c2dab1cc2640e43946747ec437158dd8f4c71790152defdc617e170e3183e`) are staged outside version control under gitignored `literature/downloads/metadata/larsson-2011-jumps-stochastic-volatility.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
