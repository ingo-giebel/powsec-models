---
title: "A Closed-Form Solution for Options with Stochastic Volatility with Applications to Bond and Currency Options"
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
reference_key: "heston-1993-closed-form-solution"
---
# A Closed-Form Solution for Options with Stochastic Volatility with Applications to Bond and Currency Options

This record registers and evaluates *A Closed-Form Solution for Options with Stochastic Volatility with Applications to Bond and Currency Options* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Heston, S. L. (1993). *A Closed-Form Solution for Options with Stochastic Volatility with Applications to Bond and Currency Options*. Review of Financial Studies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rfs/6.2.327).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "heston-1993-closed-form-solution",
  "type": "article-journal",
  "title": "A Closed-Form Solution for Options with Stochastic Volatility with Applications to Bond and Currency Options",
  "author": [
    {
      "given": "Steven L.",
      "family": "Heston"
    }
  ],
  "container-title": "Review of Financial Studies",
  "issued": {
    "date-parts": [
      [
        1993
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
  "URL": "https://doi.org/10.1093/rfs/6.2.327",
  "DOI": "10.1093/rfs/6.2.327"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rfs/6.2.327`, OpenAlex `W2064978316`). Inspected abstract and bibliographic scope (612 characters of registry abstract text; `10485` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `99b7c2036a7cfa39682b78eaa8c130ce2226719b69ea028fa18574bd301d36cc`) are staged outside version control under gitignored `literature/downloads/metadata/heston-1993-closed-form-solution.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Heston (1993) square-root affine stochastic-volatility baseline. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
