---
title: "Valuation of barrier options using sequential Monte Carlo"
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
reference_key: "shevchenko-2016-valuation-barrier-options"
---
# Valuation of barrier options using sequential Monte Carlo

This record registers and evaluates *Valuation of barrier options using sequential Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Shevchenko, P. V., & Del Moral, P. (2016). *Valuation of barrier options using sequential Monte Carlo*. The Journal of Computational Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21314/jcf.2016.324).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "shevchenko-2016-valuation-barrier-options",
  "type": "article-journal",
  "title": "Valuation of barrier options using sequential Monte Carlo",
  "author": [
    {
      "given": "Pavel V.",
      "family": "Shevchenko"
    },
    {
      "given": "Pierre",
      "family": "Del Moral"
    }
  ],
  "container-title": "The Journal of Computational Finance",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.21314/jcf.2016.324",
  "DOI": "10.21314/jcf.2016.324"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21314/jcf.2016.324`, arXiv `1405.5294`, OpenAlex `W3105258611`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `14` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `459890` bytes, SHA-256 `1a569f83bdb3b250153bf2790ce1ba8ebae1b5743963144c7959f34ccca12478`) and full registry metadata snapshot (SHA-256 `9641fd0d39d73ab278576d559464f1bb910743b0c93b2443cca00e88ff491070`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
