---
title: "Analysis of pricing biases and tail risk in non-standard (cryptocurrency) options"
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
reference_key: "wu-2026-analysis-pricing-biases"
---
# Analysis of pricing biases and tail risk in non-standard (cryptocurrency) options

This record registers and evaluates *Analysis of pricing biases and tail risk in non-standard (cryptocurrency) options* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wu, Z. (2026). *Analysis of pricing biases and tail risk in non-standard (cryptocurrency) options*. Journal of Fintech and Business Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.54254/3049-5768/2026.34563).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wu-2026-analysis-pricing-biases",
  "type": "article-journal",
  "title": "Analysis of pricing biases and tail risk in non-standard (cryptocurrency) options",
  "author": [
    {
      "given": "Zaixuan",
      "family": "Wu"
    }
  ],
  "container-title": "Journal of Fintech and Business Analysis",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.54254/3049-5768/2026.34563",
  "DOI": "10.54254/3049-5768/2026.34563"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.54254/3049-5768/2026.34563`, OpenAlex `W7165484237`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `862335` bytes, SHA-256 `5d6241dae3739ba8771b01b2aae9f0afc7ec6e686c2bf280dbbf2a381528c563`) and full registry metadata snapshot (SHA-256 `cc92dd6d080e5256b2b382d9a05f003d3bfc1c560daed998ee624799d830f81d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
