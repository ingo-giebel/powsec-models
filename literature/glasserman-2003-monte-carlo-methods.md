---
title: "Monte Carlo Methods in Financial Engineering"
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
reference_key: "glasserman-2003-monte-carlo-methods"
---
# Monte Carlo Methods in Financial Engineering

This record registers and evaluates *Monte Carlo Methods in Financial Engineering* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Glasserman, P. (2003). *Monte Carlo Methods in Financial Engineering*. Applications of mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-0-387-21617-1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "glasserman-2003-monte-carlo-methods",
  "type": "book",
  "title": "Monte Carlo Methods in Financial Engineering",
  "author": [
    {
      "given": "Paul",
      "family": "Glasserman"
    }
  ],
  "container-title": "Applications of mathematics",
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
  "URL": "https://doi.org/10.1007/978-0-387-21617-1",
  "DOI": "10.1007/978-0-387-21617-1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-0-387-21617-1`, OpenAlex `W1602773783`). Inspected registry bibliographic record, venue classification, and citation metadata (`4315` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `325e92b137eec7254941268f8f57fa180dc4b590c4ded73d013e8eec8a0fe534`) are staged outside version control under gitignored `literature/downloads/metadata/glasserman-2003-monte-carlo-methods.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Glasserman canonical financial Monte Carlo reference governing exact jump-segmented Brownian-bridge barrier crossing and variance reduction. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
