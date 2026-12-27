---
title: "Tail spillover effects between cryptocurrencies and uncertainty in the gold, oil, and stock markets"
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
reference_key: "mensi-2023-tail-spillover-effects"
---
# Tail spillover effects between cryptocurrencies and uncertainty in the gold, oil, and stock markets

This record registers and evaluates *Tail spillover effects between cryptocurrencies and uncertainty in the gold, oil, and stock markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mensi, W., Gubareva, M., Ko, H., Vo, X. V., & Kang, S. H. (2023). *Tail spillover effects between cryptocurrencies and uncertainty in the gold, oil, and stock markets*. Financial Innovation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1186/s40854-023-00498-y).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mensi-2023-tail-spillover-effects",
  "type": "article-journal",
  "title": "Tail spillover effects between cryptocurrencies and uncertainty in the gold, oil, and stock markets",
  "author": [
    {
      "given": "Walid",
      "family": "Mensi"
    },
    {
      "given": "Mariya",
      "family": "Gubareva"
    },
    {
      "given": "Hee-Un",
      "family": "Ko"
    },
    {
      "given": "Xuan Vinh",
      "family": "Vo"
    },
    {
      "given": "Sang Hoon",
      "family": "Kang"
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
  "URL": "https://doi.org/10.1186/s40854-023-00498-y",
  "DOI": "10.1186/s40854-023-00498-y"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1186/s40854-023-00498-y`, OpenAlex `W4367844556`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `127` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8de944bbb6ccb429738718224c79e4b4fef06c6d43915af26198b13f5f6209b5`) are staged outside version control under gitignored `literature/downloads/metadata/mensi-2023-tail-spillover-effects.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
