---
title: "Density approximations for multivariate affine jump-diffusion processes"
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
reference_key: "filipovi-2013-density-approximations-jump"
---
# Density approximations for multivariate affine jump-diffusion processes

This record registers and evaluates *Density approximations for multivariate affine jump-diffusion processes* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Filipović, D., Mayerhofer, E., & Schneider, P. G. (2013). *Density approximations for multivariate affine jump-diffusion processes*. Journal of Econometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jeconom.2012.12.003).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "filipovi-2013-density-approximations-jump",
  "type": "article-journal",
  "title": "Density approximations for multivariate affine jump-diffusion processes",
  "author": [
    {
      "given": "Damir",
      "family": "Filipovi\u0107"
    },
    {
      "given": "Eberhard",
      "family": "Mayerhofer"
    },
    {
      "given": "Paul Georg",
      "family": "Schneider"
    }
  ],
  "container-title": "Journal of Econometrics",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1016/j.jeconom.2012.12.003",
  "DOI": "10.1016/j.jeconom.2012.12.003"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jeconom.2012.12.003`, arXiv `1104.5326`, OpenAlex `W2953073153`). Inspected registry bibliographic record, venue classification, and citation metadata (`132` recorded citations at verification). A verified local artifact (`application/pdf`, `577201` bytes, SHA-256 `0af1a6f374f4159002f23f408a5a480f2cd23576424512a2665e24eea0ee2d55`) and full registry metadata snapshot (SHA-256 `e44fdcf18ff9a8a412dbebd8e10399bcf604c2b05a8595725f583089d18d2ed6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
