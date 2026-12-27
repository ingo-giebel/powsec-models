---
title: "The Impact of Jumps in Volatility and Returns"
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
reference_key: "eraker-2003-impact-jumps-volatility"
---
# The Impact of Jumps in Volatility and Returns

This record registers and evaluates *The Impact of Jumps in Volatility and Returns* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Eraker, B., Johannes, M. S., & Polson, N. G. (2003). *The Impact of Jumps in Volatility and Returns*. The Journal of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/1540-6261.00566).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "eraker-2003-impact-jumps-volatility",
  "type": "article-journal",
  "title": "The Impact of Jumps in Volatility and Returns",
  "author": [
    {
      "given": "Bj\u00f8rn",
      "family": "Eraker"
    },
    {
      "given": "Michael Slater",
      "family": "Johannes"
    },
    {
      "given": "Nicholas G.",
      "family": "Polson"
    }
  ],
  "container-title": "The Journal of Finance",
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
  "URL": "https://doi.org/10.1111/1540-6261.00566",
  "DOI": "10.1111/1540-6261.00566"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/1540-6261.00566`, OpenAlex `W3124264635`). Inspected abstract and bibliographic scope (667 characters of registry abstract text; `1663` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3bd15e02fc42ffa0ad7318299f3cec8f44cf0b2d0c53626791326f1f056b28fc`) are staged outside version control under gitignored `literature/downloads/metadata/eraker-2003-impact-jumps-volatility.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Eraker-Johannes-Polson (2003) JF empirical identification of return and volatility jumps. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
