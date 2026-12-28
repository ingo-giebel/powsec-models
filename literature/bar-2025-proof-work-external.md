---
title: "Proof of Work With External Utilities"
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
reference_key: "bar-2025-proof-work-external"
---
# Proof of Work With External Utilities

This record registers and evaluates *Proof of Work With External Utilities* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bar-On, Y., Komargodski, I., & Weinstein, O. (2025). *Proof of Work With External Utilities*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2505.21685).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bar-2025-proof-work-external",
  "type": "report",
  "title": "Proof of Work With External Utilities",
  "author": [
    {
      "given": "Yogev",
      "family": "Bar-On"
    },
    {
      "given": "Ilan",
      "family": "Komargodski"
    },
    {
      "given": "Omri",
      "family": "Weinstein"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.48550/arxiv.2505.21685",
  "DOI": "10.48550/arxiv.2505.21685"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2505.21685`, arXiv `2505.21685`, OpenAlex `W4416046265`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `4` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `575343` bytes, SHA-256 `ef97153c8ff814a0b517e78c089e25857cb96ebe051dd7e5ad6c5d42f3718e4b`) and full registry metadata snapshot (SHA-256 `53b4d154c6555fa5f3424a098033b4deb3f96b96712fd90db77a9b47b03b58d8`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
