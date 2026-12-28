---
title: "Cryptocurrency risk management using Lévy processes and time-varying volatility"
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
reference_key: "wu-2025-cryptocurrency-risk-management"
---
# Cryptocurrency risk management using Lévy processes and time-varying volatility

This record registers and evaluates *Cryptocurrency risk management using Lévy processes and time-varying volatility* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wu, H.-T., & Yueh, M.-L. (2025). *Cryptocurrency risk management using Lévy processes and time-varying volatility*. Review of Quantitative Finance and Accounting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s11156-025-01393-6).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wu-2025-cryptocurrency-risk-management",
  "type": "article-journal",
  "title": "Cryptocurrency risk management using L\u00e9vy processes and time-varying volatility",
  "author": [
    {
      "given": "Hai-Tang",
      "family": "Wu"
    },
    {
      "given": "Meng\u2010Lan",
      "family": "Yueh"
    }
  ],
  "container-title": "Review of Quantitative Finance and Accounting",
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
  "URL": "https://doi.org/10.1007/s11156-025-01393-6",
  "DOI": "10.1007/s11156-025-01393-6"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s11156-025-01393-6`, OpenAlex `W4408144803`). Inspected abstract and bibliographic scope (597 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1849018` bytes, SHA-256 `ec86433c12b27ee9fd94914f2c7d466049efcf26223b2f2add3464de3c923717`) and full registry metadata snapshot (SHA-256 `397e74f5d3f350309ffea66b462df1a8b79240084e777568f0efb05c1370ba14`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
