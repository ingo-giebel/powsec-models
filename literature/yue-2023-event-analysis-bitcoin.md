---
title: "An Event Analysis of Bitcoin Based on a Novel DRE Methods"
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
reference_key: "yue-2023-event-analysis-bitcoin"
---
# An Event Analysis of Bitcoin Based on a Novel DRE Methods

This record registers and evaluates *An Event Analysis of Bitcoin Based on a Novel DRE Methods* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yue, Y., Sun, Y., Yang, K., & Wang, S. (2023). *An Event Analysis of Bitcoin Based on a Novel DRE Methods*. 系统科学与信息学报(英文). Retrieved December 7, 2026, from [primary source](https://doi.org/10.21078/jssi-2023-139-21).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "yue-2023-event-analysis-bitcoin",
  "type": "article-journal",
  "title": "An Event Analysis of Bitcoin Based on a Novel DRE Methods",
  "author": [
    {
      "given": "Yao",
      "family": "Yue"
    },
    {
      "given": "Yuying",
      "family": "Sun"
    },
    {
      "given": "Kuo",
      "family": "Yang"
    },
    {
      "given": "Shouyang",
      "family": "Wang"
    }
  ],
  "container-title": "\u7cfb\u7edf\u79d1\u5b66\u4e0e\u4fe1\u606f\u5b66\u62a5(\u82f1\u6587)",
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
  "URL": "https://doi.org/10.21078/jssi-2023-139-21",
  "DOI": "10.21078/jssi-2023-139-21"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21078/jssi-2023-139-21`, OpenAlex `W4385195214`). Inspected abstract and bibliographic scope (1199 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `05dd9cc467c8eac24a463d43904b12294041ebca01e92a6913c1cf1abd1718a8`) are staged outside version control under gitignored `literature/downloads/metadata/yue-2023-event-analysis-bitcoin.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
