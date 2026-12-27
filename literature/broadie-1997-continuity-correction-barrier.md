---
title: "A Continuity Correction for Discrete Barrier Options"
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
reference_key: "broadie-1997-continuity-correction-barrier"
---
# A Continuity Correction for Discrete Barrier Options

This record registers and evaluates *A Continuity Correction for Discrete Barrier Options* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Broadie, M. N., Glasserman, P., & Kou, S. (1997). *A Continuity Correction for Discrete Barrier Options*. Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/1467-9965.00035).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "broadie-1997-continuity-correction-barrier",
  "type": "article-journal",
  "title": "A Continuity Correction for Discrete Barrier Options",
  "author": [
    {
      "given": "Mark N.",
      "family": "Broadie"
    },
    {
      "given": "Paul",
      "family": "Glasserman"
    },
    {
      "given": "Steven",
      "family": "Kou"
    }
  ],
  "container-title": "Mathematical Finance",
  "issued": {
    "date-parts": [
      [
        1997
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
  "URL": "https://doi.org/10.1111/1467-9965.00035",
  "DOI": "10.1111/1467-9965.00035"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/1467-9965.00035`, OpenAlex `W2168954579`). Inspected abstract and bibliographic scope (956 characters of registry abstract text; `420` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a50a405c0498925d34676cf33ffbbc274855b9207a2887ef8ee43439ccfd18bb`) are staged outside version control under gitignored `literature/downloads/metadata/broadie-1997-continuity-correction-barrier.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `23/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Broadie-Glasserman-Kou (1997) discrete vs. continuous barrier monitoring continuity correction. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
