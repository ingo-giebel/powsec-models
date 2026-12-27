---
title: "Pathwise roughness of Bitcoin realized volatility: Stability across time, sampling and volatility measures"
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
reference_key: "pontiggia-2026-pathwise-roughness-bitcoin"
---
# Pathwise roughness of Bitcoin realized volatility: Stability across time, sampling and volatility measures

This record registers and evaluates *Pathwise roughness of Bitcoin realized volatility: Stability across time, sampling and volatility measures* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pontiggia, M. (2026). *Pathwise roughness of Bitcoin realized volatility: Stability across time, sampling and volatility measures*. International Journal of Modern Physics C. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1142/s012918312750135x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pontiggia-2026-pathwise-roughness-bitcoin",
  "type": "article-journal",
  "title": "Pathwise roughness of Bitcoin realized volatility: Stability across time, sampling and volatility measures",
  "author": [
    {
      "given": "Milan",
      "family": "Pontiggia"
    }
  ],
  "container-title": "International Journal of Modern Physics C",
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
  "URL": "https://doi.org/10.1142/s012918312750135x",
  "DOI": "10.1142/s012918312750135x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1142/s012918312750135x`, arXiv `2507.00575`, OpenAlex `W7201830353`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1297589` bytes, SHA-256 `dac9b25c4c0796ced03cf0fe03a98171af39b0811db423b6f6c9264312e864f1`) and full registry metadata snapshot (SHA-256 `43f63ddaf60a3fc146148b5939ca664835e220f98e10480cc37772da922e5be1`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
