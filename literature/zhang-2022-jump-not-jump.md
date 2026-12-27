---
title: "To jump or not to jump: momentum of jumps in crude oil price volatility prediction"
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
reference_key: "zhang-2022-jump-not-jump"
---
# To jump or not to jump: momentum of jumps in crude oil price volatility prediction

This record registers and evaluates *To jump or not to jump: momentum of jumps in crude oil price volatility prediction* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, Y., Wang, Y., Ma, F., & Wei, Y. (2022). *To jump or not to jump: momentum of jumps in crude oil price volatility prediction*. Financial Innovation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1186/s40854-022-00360-7).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2022-jump-not-jump",
  "type": "article-journal",
  "title": "To jump or not to jump: momentum of jumps in crude oil price volatility prediction",
  "author": [
    {
      "given": "Yaojie",
      "family": "Zhang"
    },
    {
      "given": "Yudong",
      "family": "Wang"
    },
    {
      "given": "Feng",
      "family": "Ma"
    },
    {
      "given": "Yu",
      "family": "Wei"
    }
  ],
  "container-title": "Financial Innovation",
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
  "URL": "https://doi.org/10.1186/s40854-022-00360-7",
  "DOI": "10.1186/s40854-022-00360-7"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1186/s40854-022-00360-7`, OpenAlex `W4281682358`). Inspected abstract and bibliographic scope (1139 characters of registry abstract text; `13` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `776853f4ad201fb6afc0e59a09b2fd37c4c2820502ef99a787b8771ca6f005bc`) are staged outside version control under gitignored `literature/downloads/metadata/zhang-2022-jump-not-jump.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
