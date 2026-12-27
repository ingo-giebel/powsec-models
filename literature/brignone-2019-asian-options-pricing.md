---
title: "Asian options pricing in Hawkes-type jump-diffusion models"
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
reference_key: "brignone-2019-asian-options-pricing"
---
# Asian options pricing in Hawkes-type jump-diffusion models

This record registers and evaluates *Asian options pricing in Hawkes-type jump-diffusion models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brignone, R., & Sgarra, C. (2019). *Asian options pricing in Hawkes-type jump-diffusion models*. Annals of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10436-019-00352-1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brignone-2019-asian-options-pricing",
  "type": "article-journal",
  "title": "Asian options pricing in Hawkes-type jump-diffusion models",
  "author": [
    {
      "given": "Riccardo",
      "family": "Brignone"
    },
    {
      "given": "Carlo",
      "family": "Sgarra"
    }
  ],
  "container-title": "Annals of Finance",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1007/s10436-019-00352-1",
  "DOI": "10.1007/s10436-019-00352-1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10436-019-00352-1`, OpenAlex `W2971148889`). Inspected registry bibliographic record, venue classification, and citation metadata (`28` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d11ac6bd45235436ee072f1d9dd4535e0ef2626194ff5f27f3aa3f1cf7b6cafb`) are staged outside version control under gitignored `literature/downloads/metadata/brignone-2019-asian-options-pricing.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
