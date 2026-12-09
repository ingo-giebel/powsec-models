---
title: "Bridging scales in disordered porous media by mapping molecular dynamics onto intermittent Brownian motion"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bousige-2021-bridging-scales-disordered"
---
# Bridging scales in disordered porous media by mapping molecular dynamics onto intermittent Brownian motion

This record registers and evaluates *Bridging scales in disordered porous media by mapping molecular dynamics onto intermittent Brownian motion* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bousige, C., Levitz, P., & Coasne, B. (2021). *Bridging scales in disordered porous media by mapping molecular dynamics onto intermittent Brownian motion*. Nature Communications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1038/s41467-021-21252-x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bousige-2021-bridging-scales-disordered",
  "type": "article-journal",
  "title": "Bridging scales in disordered porous media by mapping molecular dynamics onto intermittent Brownian motion",
  "author": [
    {
      "given": "Colin",
      "family": "Bousige"
    },
    {
      "given": "Pierre",
      "family": "Levitz"
    },
    {
      "given": "Beno\u00eet",
      "family": "Coasne"
    }
  ],
  "container-title": "Nature Communications",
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
  "URL": "https://doi.org/10.1038/s41467-021-21252-x",
  "DOI": "10.1038/s41467-021-21252-x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1038/s41467-021-21252-x`, OpenAlex `W3130407102`). Inspected abstract and bibliographic scope (1131 characters of registry abstract text; `55` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1610661` bytes, SHA-256 `b1d84347e7e5fdeb876b7d688ed7a4186bfa649be2f3e4e1df0988aa81cdd141`) and full registry metadata snapshot (SHA-256 `88b829cecf3346e61df6892d988049c6a45ff66729434046b8d7e1aba4681e4a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
