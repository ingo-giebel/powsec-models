---
title: "On the Intraday Behavior of Bitcoin"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "nicola-2021-intraday-behavior-bitcoin"
---
# On the Intraday Behavior of Bitcoin

This record registers and evaluates *On the Intraday Behavior of Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Nicola, G. D. (2021). *On the Intraday Behavior of Bitcoin*. Ledger. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5195/ledger.2021.213).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "nicola-2021-intraday-behavior-bitcoin",
  "type": "article-journal",
  "title": "On the Intraday Behavior of Bitcoin",
  "author": [
    {
      "given": "Giacomo De",
      "family": "Nicola"
    }
  ],
  "container-title": "Ledger",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.5195/ledger.2021.213",
  "DOI": "10.5195/ledger.2021.213"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5195/ledger.2021.213`, OpenAlex `W3177670158`). Inspected abstract and bibliographic scope (957 characters of registry abstract text; `3` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ede87ab8ab1a448e511ef0d020f3a055423ef26dfec3225d1aabae50fe95bcb7`) are staged outside version control under gitignored `literature/downloads/metadata/nicola-2021-intraday-behavior-bitcoin.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
