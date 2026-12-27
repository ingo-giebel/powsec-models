---
title: "Dynamic portfolio choice with uncertain rare-events risk in stock and cryptocurrency markets"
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
reference_key: "lv-2023-dynamic-portfolio-choice"
---
# Dynamic portfolio choice with uncertain rare-events risk in stock and cryptocurrency markets

This record registers and evaluates *Dynamic portfolio choice with uncertain rare-events risk in stock and cryptocurrency markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lv, W., Pang, T., Xia, X., & Yan, J. (2023). *Dynamic portfolio choice with uncertain rare-events risk in stock and cryptocurrency markets*. Financial Innovation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1186/s40854-023-00472-8).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lv-2023-dynamic-portfolio-choice",
  "type": "article-journal",
  "title": "Dynamic portfolio choice with uncertain rare-events risk in stock and cryptocurrency markets",
  "author": [
    {
      "given": "Wujun",
      "family": "Lv"
    },
    {
      "given": "Tao",
      "family": "Pang"
    },
    {
      "given": "Xiaobao",
      "family": "Xia"
    },
    {
      "given": "Jingzhou",
      "family": "Yan"
    }
  ],
  "container-title": "Financial Innovation",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1186/s40854-023-00472-8",
  "DOI": "10.1186/s40854-023-00472-8"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1186/s40854-023-00472-8`, OpenAlex `W4362529330`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `14` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `9f6690dcc50f1183516a35bd3713991f9bca740d2cdc6d3ce170b9171834102f`) are staged outside version control under gitignored `literature/downloads/metadata/lv-2023-dynamic-portfolio-choice.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
