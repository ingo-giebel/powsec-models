---
title: "On the pricing of double barrier options under stochastic volatility models: A probabilistic approach"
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
reference_key: "detemple-2025-pricing-double-barrier"
---
# On the pricing of double barrier options under stochastic volatility models: A probabilistic approach

This record registers and evaluates *On the pricing of double barrier options under stochastic volatility models: A probabilistic approach* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Detemple, J. B., Kitapbayev, Y., & Shabalin, D. (2025). *On the pricing of double barrier options under stochastic volatility models: A probabilistic approach*. AIMS Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3934/math.20251007).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "detemple-2025-pricing-double-barrier",
  "type": "article-journal",
  "title": "On the pricing of double barrier options under stochastic volatility models: A probabilistic approach",
  "author": [
    {
      "given": "Jerome B.",
      "family": "Detemple"
    },
    {
      "given": "Yerkin",
      "family": "Kitapbayev"
    },
    {
      "given": "Danila",
      "family": "Shabalin"
    }
  ],
  "container-title": "AIMS Mathematics",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.3934/math.20251007",
  "DOI": "10.3934/math.20251007"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3934/math.20251007`, OpenAlex `W4414611398`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `670291` bytes, SHA-256 `654a1922fee2777af1be4ba9efd2d34633dae1d12c855e3a224c0376789e8757`) and full registry metadata snapshot (SHA-256 `fc3c4bd9bf18326ef655ef1ef2e9a8935d144de8ef414b3db31ef4e4711241b9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
