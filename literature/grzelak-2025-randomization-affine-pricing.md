---
title: "On randomization of affine diffusion processes with application to pricing of options on VIX and S&P 500"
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
reference_key: "grzelak-2025-randomization-affine-pricing"
---
# On randomization of affine diffusion processes with application to pricing of options on VIX and S&P 500

This record registers and evaluates *On randomization of affine diffusion processes with application to pricing of options on VIX and S&P 500* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Grzelak, L. A. (2025). *On randomization of affine diffusion processes with application to pricing of options on VIX and S&P 500*. Applied Mathematics and Computation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.amc.2025.129598).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "grzelak-2025-randomization-affine-pricing",
  "type": "article-journal",
  "title": "On randomization of affine diffusion processes with application to pricing of options on VIX and S&P 500",
  "author": [
    {
      "given": "Lech Aleksander",
      "family": "Grzelak"
    }
  ],
  "container-title": "Applied Mathematics and Computation",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1016/j.amc.2025.129598",
  "DOI": "10.1016/j.amc.2025.129598"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.amc.2025.129598`, arXiv `2208.12518`, OpenAlex `W4411557967`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `14` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0e6acee2be136206ce2d38f22b8f9cefc686b0a0e2f44f2d52491e7918c04e8b`) are staged outside version control under gitignored `literature/downloads/metadata/grzelak-2025-randomization-affine-pricing.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
