---
title: "Volatility dynamics for the S&P 500: Further evidence from non-affine, multi-factor jump diffusions"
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
reference_key: "kaeck-2012-volatility-dynamics-500"
---
# Volatility dynamics for the S&P 500: Further evidence from non-affine, multi-factor jump diffusions

This record registers and evaluates *Volatility dynamics for the S&P 500: Further evidence from non-affine, multi-factor jump diffusions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kaeck, A., & Alexander, C. (2012). *Volatility dynamics for the S&P 500: Further evidence from non-affine, multi-factor jump diffusions*. Journal of Banking & Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jbankfin.2012.07.012).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kaeck-2012-volatility-dynamics-500",
  "type": "article-journal",
  "title": "Volatility dynamics for the S&P 500: Further evidence from non-affine, multi-factor jump diffusions",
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
  "container-title": "Journal of Banking & Finance",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://doi.org/10.1016/j.jbankfin.2012.07.012",
  "DOI": "10.1016/j.jbankfin.2012.07.012"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jbankfin.2012.07.012`, OpenAlex `W2043297682`). Inspected registry bibliographic record, venue classification, and citation metadata (`93` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8081b183f4ea16395076940c9f978191cbba02bbc22acc5d6e37138927b4170a`) are staged outside version control under gitignored `literature/downloads/metadata/kaeck-2012-volatility-dynamics-500.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
