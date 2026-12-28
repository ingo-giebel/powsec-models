---
title: "An IMEX-Scheme for Pricing Options under Stochastic Volatility Models with Jumps"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "salmi-2014-imex-scheme-pricing"
---
# An IMEX-Scheme for Pricing Options under Stochastic Volatility Models with Jumps

This record registers and evaluates *An IMEX-Scheme for Pricing Options under Stochastic Volatility Models with Jumps* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Salmi, S., Toivanen, J., & von Sydow, L. (2014). *An IMEX-Scheme for Pricing Options under Stochastic Volatility Models with Jumps*. SIAM Journal on Scientific Computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/130924905).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "salmi-2014-imex-scheme-pricing",
  "type": "article-journal",
  "title": "An IMEX-Scheme for Pricing Options under Stochastic Volatility Models with Jumps",
  "author": [
    {
      "given": "Santtu",
      "family": "Salmi"
    },
    {
      "given": "Jari",
      "family": "Toivanen"
    },
    {
      "given": "Lina",
      "family": "von Sydow"
    }
  ],
  "container-title": "SIAM Journal on Scientific Computing",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.1137/130924905",
  "DOI": "10.1137/130924905"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/130924905`, OpenAlex `W1971954987`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `86` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8f78138a3d095cba2dd44828f1c8ca18a6f087789ebcbea80beb01df2f76197e`) are staged outside version control under gitignored `literature/downloads/metadata/salmi-2014-imex-scheme-pricing.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
