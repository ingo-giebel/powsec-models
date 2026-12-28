---
title: "Alternative models for FX, arbitrage opportunities and efficient pricing of double barrier options in Lévy models"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "boyarchenko-2023-alternative-models-double"
---
# Alternative models for FX, arbitrage opportunities and efficient pricing of double barrier options in Lévy models

This record registers and evaluates *Alternative models for FX, arbitrage opportunities and efficient pricing of double barrier options in Lévy models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Boyarchenko, S., & Levendorskii, S. (2023). *Alternative models for FX, arbitrage opportunities and efficient pricing of double barrier options in Lévy models*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2312.03915), DOI [10.48550/arxiv.2312.03915](https://doi.org/10.48550/arxiv.2312.03915).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "boyarchenko-2023-alternative-models-double",
  "type": "report",
  "title": "Alternative models for FX, arbitrage opportunities and efficient pricing of double barrier options in L\u00e9vy models",
  "author": [
    {
      "given": "Svetlana",
      "family": "Boyarchenko"
    },
    {
      "given": "Sergei",
      "family": "Levendorskii"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2312.03915",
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
  "URL": "https://arxiv.org/abs/2312.03915",
  "DOI": "10.48550/arxiv.2312.03915"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2312.03915`, arXiv `2312.03915`). Inspected abstract and bibliographic scope (1148 characters of registry abstract text; `1` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `648203` bytes, SHA-256 `619714024a6bc76c09f62fcfac26bfc8fe469736bd12ef9194cc15fe3a2ff1ed`) and full registry metadata snapshot (SHA-256 `a11a45b9243e71e9c07434d284de6375141557d7728789599147b801e91aadc3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
