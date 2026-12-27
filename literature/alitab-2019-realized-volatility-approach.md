---
title: "A realized volatility approach to option pricing with continuous and jump variance components"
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
reference_key: "alitab-2019-realized-volatility-approach"
---
# A realized volatility approach to option pricing with continuous and jump variance components

This record registers and evaluates *A realized volatility approach to option pricing with continuous and jump variance components* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alitab, D., Bormetti, G., Corsi, F., & Majewski, A. (2019). *A realized volatility approach to option pricing with continuous and jump variance components*. Decisions in Economics and Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10203-019-00241-2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alitab-2019-realized-volatility-approach",
  "type": "article-journal",
  "title": "A realized volatility approach to option pricing with continuous and jump variance components",
  "author": [
    {
      "given": "Dario",
      "family": "Alitab"
    },
    {
      "given": "Giacomo",
      "family": "Bormetti"
    },
    {
      "given": "Fulvio",
      "family": "Corsi"
    },
    {
      "given": "Adam",
      "family": "Majewski"
    }
  ],
  "container-title": "Decisions in Economics and Finance",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1007/s10203-019-00241-2",
  "DOI": "10.1007/s10203-019-00241-2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10203-019-00241-2`, OpenAlex `W2924267275`). Inspected registry bibliographic record, venue classification, and citation metadata (`5` recorded citations at verification). A verified local artifact (`application/pdf`, `606905` bytes, SHA-256 `ed69fe9ec06cfafc18b3f844d49f9762c338653f6388d8e70a8fa25d7f9d1a35`) and full registry metadata snapshot (SHA-256 `03bc01f61a64090e344af345ad9303e2b6ea24815f8923edc1d707c8c366a2fd`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `10/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
