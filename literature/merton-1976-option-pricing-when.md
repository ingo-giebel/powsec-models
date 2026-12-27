---
title: "Option pricing when underlying stock returns are discontinuous"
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
reference_key: "merton-1976-option-pricing-when"
---
# Option pricing when underlying stock returns are discontinuous

This record registers and evaluates *Option pricing when underlying stock returns are discontinuous* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Merton, R. C. (1976). *Option pricing when underlying stock returns are discontinuous*. Journal of Financial Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/0304-405x(76)90022-2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "merton-1976-option-pricing-when",
  "type": "article-journal",
  "title": "Option pricing when underlying stock returns are discontinuous",
  "author": [
    {
      "given": "Robert C.",
      "family": "Merton"
    }
  ],
  "container-title": "Journal of Financial Economics",
  "issued": {
    "date-parts": [
      [
        1976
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
  "URL": "https://doi.org/10.1016/0304-405x(76)90022-2",
  "DOI": "10.1016/0304-405x(76)90022-2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/0304-405x(76)90022-2`, OpenAlex `W2151065060`). Inspected registry bibliographic record, venue classification, and citation metadata (`7081` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f64199dd355d15c80998e51ad42ecd9169b0a9e2d9f5e83d2479426132f457e8`) are staged outside version control under gitignored `literature/downloads/metadata/merton-1976-option-pricing-when.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Merton (1976) foundational Poisson-Gaussian jump-diffusion return process. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
