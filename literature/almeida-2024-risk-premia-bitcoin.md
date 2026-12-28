---
title: "Risk Premia in the Bitcoin Market"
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
reference_key: "almeida-2024-risk-premia-bitcoin"
---
# Risk Premia in the Bitcoin Market

This record registers and evaluates *Risk Premia in the Bitcoin Market* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Almeida, C. I. R. D., Grith, M., Miftachov, R., & Wang, Z. (2024). *Risk Premia in the Bitcoin Market*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2410.15195).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "almeida-2024-risk-premia-bitcoin",
  "type": "report",
  "title": "Risk Premia in the Bitcoin Market",
  "author": [
    {
      "given": "Caio Ibsen Rodrigues De",
      "family": "Almeida"
    },
    {
      "given": "Maria",
      "family": "Grith"
    },
    {
      "given": "Ratmir",
      "family": "Miftachov"
    },
    {
      "given": "Zijin",
      "family": "Wang"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.48550/arxiv.2410.15195",
  "DOI": "10.48550/arxiv.2410.15195"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2410.15195`, arXiv `2410.15195`, OpenAlex `W4404088447`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `11` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1306580` bytes, SHA-256 `a609d29d837377fd661c2fbee13f514d4e3973e6e0414bc2f17dc136f59a8ba5`) and full registry metadata snapshot (SHA-256 `07f279c1c1c2e56e5274004347781797068a7b34652343de8e7027f60fb6fdff`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
