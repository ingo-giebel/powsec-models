---
title: "Transaction flows and holding time scaling laws of bitcoin"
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
reference_key: "sornette-2024-transaction-flows-holding"
---
# Transaction flows and holding time scaling laws of bitcoin

This record registers and evaluates *Transaction flows and holding time scaling laws of bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sornette, D., & Zhang, Y. (2024). *Transaction flows and holding time scaling laws of bitcoin*. Physica A Statistical Mechanics and its Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.physa.2024.130294).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sornette-2024-transaction-flows-holding",
  "type": "article-journal",
  "title": "Transaction flows and holding time scaling laws of bitcoin",
  "author": [
    {
      "given": "Didier",
      "family": "Sornette"
    },
    {
      "given": "Yu",
      "family": "Zhang"
    }
  ],
  "container-title": "Physica A Statistical Mechanics and its Applications",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1016/j.physa.2024.130294",
  "DOI": "10.1016/j.physa.2024.130294"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.physa.2024.130294`, arXiv `2401.04702`, OpenAlex `W4405316242`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `12` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `24ab457be4814a333b929bc39f67650fd48d8a8babc4741b01f2e62a47415af3`) are staged outside version control under gitignored `literature/downloads/metadata/sornette-2024-transaction-flows-holding.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
