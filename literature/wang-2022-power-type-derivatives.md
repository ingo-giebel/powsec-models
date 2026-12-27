---
title: "Power‐type derivatives for rough volatility with jumps"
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
reference_key: "wang-2022-power-type-derivatives"
---
# Power‐type derivatives for rough volatility with jumps

This record registers and evaluates *Power‐type derivatives for rough volatility with jumps* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wang, L., & Xia, W. (2022). *Power‐type derivatives for rough volatility with jumps*. Journal of Futures Markets. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/fut.22337).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wang-2022-power-type-derivatives",
  "type": "article-journal",
  "title": "Power\u2010type derivatives for rough volatility with jumps",
  "author": [
    {
      "given": "Liang",
      "family": "Wang"
    },
    {
      "given": "Weixuan",
      "family": "Xia"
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
  "URL": "https://doi.org/10.1002/fut.22337",
  "DOI": "10.1002/fut.22337"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/fut.22337`, arXiv `2008.10184`, OpenAlex `W3080437743`). Inspected abstract and bibliographic scope (1113 characters of registry abstract text; `15` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `765810` bytes, SHA-256 `37ca3487b82c6b8136b56a2b2409ea8b876c9131010732185e4659c89c254fe0`) and full registry metadata snapshot (SHA-256 `ea50110a0488c74cbba0ebd846dbcec708ab363727c4eb57925fcca4413be76e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
