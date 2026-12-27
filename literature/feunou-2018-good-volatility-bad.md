---
title: "Good Volatility, Bad Volatility, and Option Pricing"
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
reference_key: "feunou-2018-good-volatility-bad"
---
# Good Volatility, Bad Volatility, and Option Pricing

This record registers and evaluates *Good Volatility, Bad Volatility, and Option Pricing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Feunou, B., & Okou, C. (2018). *Good Volatility, Bad Volatility, and Option Pricing*. Journal of Financial and Quantitative Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1017/s0022109018000777).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "feunou-2018-good-volatility-bad",
  "type": "article-journal",
  "title": "Good Volatility, Bad Volatility, and Option Pricing",
  "author": [
    {
      "given": "Bruno",
      "family": "Feunou"
    },
    {
      "given": "C\u00e9dric",
      "family": "Okou"
    }
  ],
  "container-title": "Journal of Financial and Quantitative Analysis",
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
  "URL": "https://doi.org/10.1017/s0022109018000777",
  "DOI": "10.1017/s0022109018000777"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1017/s0022109018000777`, OpenAlex `W3122719261`). Inspected abstract and bibliographic scope (732 characters of registry abstract text; `64` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f4a25e2d4cfdb18639ae8f068d8a759ab99292a7a31fad4fc9c18078ff2b2eda`) are staged outside version control under gitignored `literature/downloads/metadata/feunou-2018-good-volatility-bad.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
