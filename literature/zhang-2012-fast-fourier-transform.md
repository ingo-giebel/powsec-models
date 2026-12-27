---
title: "A Fast Fourier Transform Technique for Pricing European Options with Stochastic Volatility and Jump Risk"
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
reference_key: "zhang-2012-fast-fourier-transform"
---
# A Fast Fourier Transform Technique for Pricing European Options with Stochastic Volatility and Jump Risk

This record registers and evaluates *A Fast Fourier Transform Technique for Pricing European Options with Stochastic Volatility and Jump Risk* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, S., & Wang, L. (2012). *A Fast Fourier Transform Technique for Pricing European Options with Stochastic Volatility and Jump Risk*. Mathematical Problems in Engineering. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1155/2012/761637).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2012-fast-fourier-transform",
  "type": "article-journal",
  "title": "A Fast Fourier Transform Technique for Pricing European Options with Stochastic Volatility and Jump Risk",
  "author": [
    {
      "given": "Sumei",
      "family": "Zhang"
    },
    {
      "given": "Li-he",
      "family": "Wang"
    }
  ],
  "container-title": "Mathematical Problems in Engineering",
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
  "URL": "https://doi.org/10.1155/2012/761637",
  "DOI": "10.1155/2012/761637"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1155/2012/761637`, OpenAlex `W1981198136`). Inspected abstract and bibliographic scope (850 characters of registry abstract text; `16` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `bf0cac7c6f7f13ea32d7e06c718a8c519facb46e96ed1575e6fb08149fb9682d`) are staged outside version control under gitignored `literature/downloads/metadata/zhang-2012-fast-fourier-transform.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
