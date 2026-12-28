---
title: "Optical Proof of Work"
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
reference_key: "dubrovsky-2019-optical-proof-work"
---
# Optical Proof of Work

This record registers and evaluates *Optical Proof of Work* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dubrovsky, M., Ball, M., & Penkovsky, B. (2019). *Optical Proof of Work*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1911.05193).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "dubrovsky-2019-optical-proof-work",
  "type": "report",
  "title": "Optical Proof of Work",
  "author": [
    {
      "given": "Michael",
      "family": "Dubrovsky"
    },
    {
      "given": "Marshall",
      "family": "Ball"
    },
    {
      "given": "Bogdan",
      "family": "Penkovsky"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.1911.05193",
  "DOI": "10.48550/arxiv.1911.05193"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1911.05193`, arXiv `1911.05193`, OpenAlex `W2987010677`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `12` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4911286` bytes, SHA-256 `ba32c3a7380c4e0e4897e10f7a507a876e3ad28832ba3e8639b41ca14ecf03d2`) and full registry metadata snapshot (SHA-256 `2fddd6be93a49549fe8ba0586059fe4eab3d92175896d210a5eef8b86926597b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
