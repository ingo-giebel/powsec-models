---
title: "Static and semi-static hedging as contrarian or conformist bets"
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
reference_key: "boyarchenko-2019-static-semi-static"
---
# Static and semi-static hedging as contrarian or conformist bets

This record registers and evaluates *Static and semi-static hedging as contrarian or conformist bets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Boyarchenko, S., & Levendorskii, S. (2019). *Static and semi-static hedging as contrarian or conformist bets*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1902.02854), DOI [10.48550/arxiv.1902.02854](https://doi.org/10.48550/arxiv.1902.02854).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "boyarchenko-2019-static-semi-static",
  "type": "report",
  "title": "Static and semi-static hedging as contrarian or conformist bets",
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
  "number": "arXiv:1902.02854",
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
  "URL": "https://arxiv.org/abs/1902.02854",
  "DOI": "10.48550/arxiv.1902.02854"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1902.02854`, arXiv `1902.02854`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `43` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `1164531` bytes, SHA-256 `7e1a8b90713410dada37d64386fd8b412c9db4380f1fe1655dd0e52902d79dba`) and full registry metadata snapshot (SHA-256 `522c0f07e9ac8d9b87fd8b9cc5c382086a9dab84a0ddd1c41ab59f4668fb6c44`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `63/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
