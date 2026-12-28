---
title: "High-frequency dynamics of Bitcoin futures: An examination of market microstructure"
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
reference_key: "pinto-2025-high-frequency-dynamics"
---
# High-frequency dynamics of Bitcoin futures: An examination of market microstructure

This record registers and evaluates *High-frequency dynamics of Bitcoin futures: An examination of market microstructure* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gonzalez de Freitas Pinto, M. (2025). *High-frequency dynamics of Bitcoin futures: An examination of market microstructure*. Borsa Istanbul Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.bir.2025.07.016).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pinto-2025-high-frequency-dynamics",
  "type": "article-journal",
  "title": "High-frequency dynamics of Bitcoin futures: An examination of market microstructure",
  "author": [
    {
      "given": "Mateus",
      "family": "Gonzalez de Freitas Pinto"
    }
  ],
  "container-title": "Borsa Istanbul Review",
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
  "URL": "https://doi.org/10.1016/j.bir.2025.07.016",
  "DOI": "10.1016/j.bir.2025.07.016"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.bir.2025.07.016`, OpenAlex `W4413042459`). Inspected abstract and bibliographic scope (666 characters of registry abstract text; `8` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e743cfe197878ad625ef89a3801a25ab5de01172545920803f284bb19433f1dc`) are staged outside version control under gitignored `literature/downloads/metadata/pinto-2025-high-frequency-dynamics.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
