---
title: "Generic pricing of FX, inflation and stock options under stochastic interest rates and stochastic volatility"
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
reference_key: "haastrecht-2010-generic-pricing-inflation"
---
# Generic pricing of FX, inflation and stock options under stochastic interest rates and stochastic volatility

This record registers and evaluates *Generic pricing of FX, inflation and stock options under stochastic interest rates and stochastic volatility* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

van Haastrecht, A., & Pelsser, A. A. J. (2010). *Generic pricing of FX, inflation and stock options under stochastic interest rates and stochastic volatility*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697688.2010.504734).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "haastrecht-2010-generic-pricing-inflation",
  "type": "article-journal",
  "title": "Generic pricing of FX, inflation and stock options under stochastic interest rates and stochastic volatility",
  "author": [
    {
      "given": "Alexander",
      "family": "van Haastrecht"
    },
    {
      "given": "Antoon A. J.",
      "family": "Pelsser"
    }
  ],
  "container-title": "Quantitative Finance",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.1080/14697688.2010.504734",
  "DOI": "10.1080/14697688.2010.504734"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697688.2010.504734`, OpenAlex `W3124589484`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `56` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `531115` bytes, SHA-256 `67873f4bf4298a3bb58bfaf16c7670481900677f051fb4baca753b425cff392f`) and full registry metadata snapshot (SHA-256 `6b7a1f2dcf1877dace05b3c338c0b7bafd98558d6e2062b566dc2379f859f100`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
