---
title: "Pricing American options under stochastic volatility and stochastic interest rates"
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
reference_key: "medvedev-2010-pricing-american-options"
---
# Pricing American options under stochastic volatility and stochastic interest rates

This record registers and evaluates *Pricing American options under stochastic volatility and stochastic interest rates* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Medvedev, A., & Scaillet, O. (2010). *Pricing American options under stochastic volatility and stochastic interest rates*. Journal of Financial Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jfineco.2010.03.017).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "medvedev-2010-pricing-american-options",
  "type": "article-journal",
  "title": "Pricing American options under stochastic volatility and stochastic interest rates",
  "author": [
    {
      "given": "Alexey",
      "family": "Medvedev"
    },
    {
      "given": "Olivier",
      "family": "Scaillet"
    }
  ],
  "container-title": "Journal of Financial Economics",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.1016/j.jfineco.2010.03.017",
  "DOI": "10.1016/j.jfineco.2010.03.017"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jfineco.2010.03.017`, OpenAlex `W3126045478`). Inspected registry bibliographic record, venue classification, and citation metadata (`105` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0ea2b6bd53940149c2fd7e7623a51189f13202b0207e1d4b474f8a13dcbb1ef8`) are staged outside version control under gitignored `literature/downloads/metadata/medvedev-2010-pricing-american-options.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
