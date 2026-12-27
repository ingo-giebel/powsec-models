---
title: "Multifractality and sample size influence on Bitcoin volatility patterns"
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
reference_key: "takaishi-2024-multifractality-sample-size"
---
# Multifractality and sample size influence on Bitcoin volatility patterns

This record registers and evaluates *Multifractality and sample size influence on Bitcoin volatility patterns* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Takaishi, T. (2024). *Multifractality and sample size influence on Bitcoin volatility patterns*. Finance research letters. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.frl.2024.106683).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "takaishi-2024-multifractality-sample-size",
  "type": "article-journal",
  "title": "Multifractality and sample size influence on Bitcoin volatility patterns",
  "author": [
    {
      "given": "Tetsuya",
      "family": "Takaishi"
    }
  ],
  "container-title": "Finance research letters",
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
  "URL": "https://doi.org/10.1016/j.frl.2024.106683",
  "DOI": "10.1016/j.frl.2024.106683"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.frl.2024.106683`, arXiv `2511.03314`, OpenAlex `W4405905294`). Inspected registry bibliographic record, venue classification, and citation metadata (`10` recorded citations at verification). A verified local artifact (`application/pdf`, `202800` bytes, SHA-256 `37f3630559470418f313b5c9b3dba217c6f35ca2f93bd73938d6343de8336d31`) and full registry metadata snapshot (SHA-256 `e7d1e2ded81c37dd78c77738fb13f0eec4d06075abcbebfcaca312b2c60ff85d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
