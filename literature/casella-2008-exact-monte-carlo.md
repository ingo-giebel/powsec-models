---
title: "Exact Monte Carlo simulation of killed diffusions"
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
reference_key: "casella-2008-exact-monte-carlo"
---
# Exact Monte Carlo simulation of killed diffusions

This record registers and evaluates *Exact Monte Carlo simulation of killed diffusions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Casella, B., & Roberts, G. O. (2008). *Exact Monte Carlo simulation of killed diffusions*. Advances in Applied Probability. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1239/aap/1208358896).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "casella-2008-exact-monte-carlo",
  "type": "article-journal",
  "title": "Exact Monte Carlo simulation of killed diffusions",
  "author": [
    {
      "given": "Bruno",
      "family": "Casella"
    },
    {
      "given": "Gareth O.",
      "family": "Roberts"
    }
  ],
  "container-title": "Advances in Applied Probability",
  "issued": {
    "date-parts": [
      [
        2008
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
  "URL": "https://doi.org/10.1239/aap/1208358896",
  "DOI": "10.1239/aap/1208358896"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1239/aap/1208358896`, OpenAlex `W2092098347`). Inspected abstract and bibliographic scope (575 characters of registry abstract text; `24` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `183059` bytes, SHA-256 `e21c7e3a386813c0ec0e5160989fcb92611da459bb529a87ca2b74f02113e756`) and full registry metadata snapshot (SHA-256 `bb72812edddcab89cd579d5f165ea93cd7b9adb8ec9aa0997e1fb7f8dd709855`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
