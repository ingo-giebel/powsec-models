---
title: "Valuation of European-style vulnerable options under the non-affine stochastic volatility and double exponential jump"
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
reference_key: "huang-2022-valuation-european-style"
---
# Valuation of European-style vulnerable options under the non-affine stochastic volatility and double exponential jump

This record registers and evaluates *Valuation of European-style vulnerable options under the non-affine stochastic volatility and double exponential jump* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Huang, S., & Guo, X. (2022). *Valuation of European-style vulnerable options under the non-affine stochastic volatility and double exponential jump*. Chaos Solitons & Fractals. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.chaos.2022.112003).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "huang-2022-valuation-european-style",
  "type": "article-journal",
  "title": "Valuation of European-style vulnerable options under the non-affine stochastic volatility and double exponential jump",
  "author": [
    {
      "given": "Shoude",
      "family": "Huang"
    },
    {
      "given": "Xunxiang",
      "family": "Guo"
    }
  ],
  "container-title": "Chaos Solitons & Fractals",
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
  "URL": "https://doi.org/10.1016/j.chaos.2022.112003",
  "DOI": "10.1016/j.chaos.2022.112003"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.chaos.2022.112003`, OpenAlex `W4226105490`). Inspected abstract and bibliographic scope (721 characters of registry abstract text; `15` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `db85b67e9416a46cc0749e5d4e2d6d95a3f12208f57d4601b7f12f6b3d32da12`) are staged outside version control under gitignored `literature/downloads/metadata/huang-2022-valuation-european-style.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
