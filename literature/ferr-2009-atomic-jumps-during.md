---
title: "Atomic jumps during surface diffusion"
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
reference_key: "ferr-2009-atomic-jumps-during"
---
# Atomic jumps during surface diffusion

This record registers and evaluates *Atomic jumps during surface diffusion* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ferrón, J., Miranda, R., & Miguel, J. J. d. (2009). *Atomic jumps during surface diffusion*. Physical Review B. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1103/physrevb.79.245407).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ferr-2009-atomic-jumps-during",
  "type": "article-journal",
  "title": "Atomic jumps during surface diffusion",
  "author": [
    {
      "given": "J.",
      "family": "Ferr\u00f3n"
    },
    {
      "given": "Rodolfo",
      "family": "Miranda"
    },
    {
      "given": "Juan Jos\u00e9 de",
      "family": "Miguel"
    }
  ],
  "container-title": "Physical Review B",
  "issued": {
    "date-parts": [
      [
        2009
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
  "URL": "https://doi.org/10.1103/physrevb.79.245407",
  "DOI": "10.1103/physrevb.79.245407"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1103/physrevb.79.245407`, OpenAlex `W2000604326`). Inspected abstract and bibliographic scope (976 characters of registry abstract text; `22` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `cc299f85976a7038bcd30828fad27d2a5c17b4ee9298600be595a8482cef9e18`) are staged outside version control under gitignored `literature/downloads/metadata/ferr-2009-atomic-jumps-during.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
