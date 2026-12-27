---
title: "Stochastic Volatility Jump‐Diffusions for European Equity Index Dynamics"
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
reference_key: "kaeck-2013-stochastic-volatility-jump"
---
# Stochastic Volatility Jump‐Diffusions for European Equity Index Dynamics

This record registers and evaluates *Stochastic Volatility Jump‐Diffusions for European Equity Index Dynamics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kaeck, A., & Alexander, C. (2013). *Stochastic Volatility Jump‐Diffusions for European Equity Index Dynamics*. European Financial Management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1468-036x.2010.00613.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kaeck-2013-stochastic-volatility-jump",
  "type": "article-journal",
  "title": "Stochastic Volatility Jump\u2010Diffusions for European Equity Index Dynamics",
  "author": [
    {
      "given": "Andreas",
      "family": "Kaeck"
    },
    {
      "given": "Carol",
      "family": "Alexander"
    }
  ],
  "container-title": "European Financial Management",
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
  "URL": "https://doi.org/10.1111/j.1468-036x.2010.00613.x",
  "DOI": "10.1111/j.1468-036x.2010.00613.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1468-036x.2010.00613.x`, OpenAlex `W2131873228`). Inspected abstract and bibliographic scope (563 characters of registry abstract text; `35` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d109a0bc4a9f4e454e8ce882fb2ee78eef8d76f0abba9b8cdc59d9bf498a0619`) are staged outside version control under gitignored `literature/downloads/metadata/kaeck-2013-stochastic-volatility-jump.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
