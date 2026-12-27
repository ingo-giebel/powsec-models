---
title: "On the exact and $/varepsilon$-strong simulation of (jump) diffusions"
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
reference_key: "pollock-2015-exact-varepsilon-strong"
---
# On the exact and $/varepsilon$-strong simulation of (jump) diffusions

This record registers and evaluates *On the exact and $/varepsilon$-strong simulation of (jump) diffusions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pollock, M., Johansen, A. M., & Roberts, G. O. (2015). *On the exact and $/varepsilon$-strong simulation of (jump) diffusions*. Bernoulli. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3150/14-bej676).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pollock-2015-exact-varepsilon-strong",
  "type": "article-journal",
  "title": "On the exact and $/varepsilon$-strong simulation of (jump) diffusions",
  "author": [
    {
      "given": "Murray",
      "family": "Pollock"
    },
    {
      "given": "Adam Michael",
      "family": "Johansen"
    },
    {
      "given": "Gareth O.",
      "family": "Roberts"
    }
  ],
  "container-title": "Bernoulli",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.3150/14-bej676",
  "DOI": "10.3150/14-bej676"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3150/14-bej676`, arXiv `1302.6964`, OpenAlex `W2101270680`). Inspected abstract and bibliographic scope (900 characters of registry abstract text; `51` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `27d726753a1b42b73f653b5d9da09fa5c8668cf77dd439a3cedb6d48cf11e4c6`) are staged outside version control under gitignored `literature/downloads/metadata/pollock-2015-exact-varepsilon-strong.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
