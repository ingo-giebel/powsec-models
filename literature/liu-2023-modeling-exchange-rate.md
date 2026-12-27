---
title: "Modeling exchange rate volatility under jump process and application analysis"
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
reference_key: "liu-2023-modeling-exchange-rate"
---
# Modeling exchange rate volatility under jump process and application analysis

This record registers and evaluates *Modeling exchange rate volatility under jump process and application analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liu, G., Zheng, Y., Hu, F., & Du, Z. (2023). *Modeling exchange rate volatility under jump process and application analysis*. AIMS Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3934/math.2023432).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liu-2023-modeling-exchange-rate",
  "type": "article-journal",
  "title": "Modeling exchange rate volatility under jump process and application analysis",
  "author": [
    {
      "given": "Guifang",
      "family": "Liu"
    },
    {
      "given": "Yuhang",
      "family": "Zheng"
    },
    {
      "given": "Fan",
      "family": "Hu"
    },
    {
      "given": "Zhidi",
      "family": "Du"
    }
  ],
  "container-title": "AIMS Mathematics",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.3934/math.2023432",
  "DOI": "10.3934/math.2023432"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3934/math.2023432`, OpenAlex `W4319335264`). Inspected abstract and bibliographic scope (916 characters of registry abstract text; `4` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `852654` bytes, SHA-256 `96553c2e0f20279aae8f1dc648034426e9e5f807b9a47eff04d635fa80100c05`) and full registry metadata snapshot (SHA-256 `1c63dae720d3c346ef027f5799aa68ee7047a05360a0c944c8334d559fe8aa2a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
