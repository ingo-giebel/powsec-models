---
title: "Pricing Cryptocurrency Options: The Case of CRIX and Bitcoin"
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
reference_key: "chen-2018-pricing-cryptocurrency-options"
---
# Pricing Cryptocurrency Options: The Case of CRIX and Bitcoin

This record registers and evaluates *Pricing Cryptocurrency Options: The Case of CRIX and Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, C. Y.-H., Härdle, W. K., Hou, A. J., & Wang, W. (2018). *Pricing Cryptocurrency Options: The Case of CRIX and Bitcoin*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.3159130).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2018-pricing-cryptocurrency-options",
  "type": "report",
  "title": "Pricing Cryptocurrency Options: The Case of CRIX and Bitcoin",
  "author": [
    {
      "given": "Cathy Yi\u2010Hsuan",
      "family": "Chen"
    },
    {
      "given": "Wolfgang K.",
      "family": "H\u00e4rdle"
    },
    {
      "given": "Ai Jun",
      "family": "Hou"
    },
    {
      "given": "Weining",
      "family": "Wang"
    }
  ],
  "publisher": "SSRN",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.2139/ssrn.3159130",
  "DOI": "10.2139/ssrn.3159130"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.3159130`, OpenAlex `W2901838701`). Inspected registry bibliographic record, venue classification, and citation metadata (`48` recorded citations at verification). A verified local artifact (`application/pdf`, `3685670` bytes, SHA-256 `7ec9332950cf96cd34916e3c32f6e0404ea1b8d4b18556d26fe8eabdf32d8b5f`) and full registry metadata snapshot (SHA-256 `20590eeb3a9e0fd62a717b79397a31bd164ed2bd2ef8191f185b8ab4ff033aca`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `15/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
