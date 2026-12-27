---
title: "Multi‐step reflection principle and barrier options"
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
reference_key: "lee-2022-multi-step-reflection"
---
# Multi‐step reflection principle and barrier options

This record registers and evaluates *Multi‐step reflection principle and barrier options* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lee, H., Lee, G., & Song, S. (2022). *Multi‐step reflection principle and barrier options*. Journal of Futures Markets. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/fut.22306).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lee-2022-multi-step-reflection",
  "type": "article-journal",
  "title": "Multi\u2010step reflection principle and barrier options",
  "author": [
    {
      "given": "Hangsuck",
      "family": "Lee"
    },
    {
      "given": "Gaeun",
      "family": "Lee"
    },
    {
      "given": "Seongjoo",
      "family": "Song"
    }
  ],
  "container-title": "Journal of Futures Markets",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1002/fut.22306",
  "DOI": "10.1002/fut.22306"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/fut.22306`, arXiv `2105.15008`, OpenAlex `W3184465446`). Inspected abstract and bibliographic scope (618 characters of registry abstract text; `19` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1445288` bytes, SHA-256 `c4dfa9adb2eb15018d39ffb46d1fc1d7299fdc719877a76fe5b9bcbf4c2dddcb`) and full registry metadata snapshot (SHA-256 `4d2fb5af7ce7d27bf1d2f770091daed1681c9117a427ba7540cfa06b62208012`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
