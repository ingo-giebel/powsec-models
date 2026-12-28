---
title: "A Survey on Volatility Fluctuations in the Decentralized Cryptocurrency Financial Assets"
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
reference_key: "kyriazis-2021-survey-volatility-financial"
---
# A Survey on Volatility Fluctuations in the Decentralized Cryptocurrency Financial Assets

This record registers and evaluates *A Survey on Volatility Fluctuations in the Decentralized Cryptocurrency Financial Assets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kyriazis, N. A. (2021). *A Survey on Volatility Fluctuations in the Decentralized Cryptocurrency Financial Assets*. Journal of risk and financial management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/jrfm14070293).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kyriazis-2021-survey-volatility-financial",
  "type": "article-journal",
  "title": "A Survey on Volatility Fluctuations in the Decentralized Cryptocurrency Financial Assets",
  "author": [
    {
      "given": "Nikolaos A.",
      "family": "Kyriazis"
    }
  ],
  "container-title": "Journal of risk and financial management",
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
  "URL": "https://doi.org/10.3390/jrfm14070293",
  "DOI": "10.3390/jrfm14070293"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/jrfm14070293`, OpenAlex `W3173926795`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `70` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `7bd0e3f2d277d7fbbc88d12781736daee7960c8c69a9648808edabe9b2d534e2`) are staged outside version control under gitignored `literature/downloads/metadata/kyriazis-2021-survey-volatility-financial.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
