---
title: "Targeted Nakamoto: A Bitcoin Protocol to Balance Network Security and Carbon Emissions"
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
reference_key: "aronoff-2024-targeted-nakamoto-bitcoin"
---
# Targeted Nakamoto: A Bitcoin Protocol to Balance Network Security and Carbon Emissions

This record registers and evaluates *Targeted Nakamoto: A Bitcoin Protocol to Balance Network Security and Carbon Emissions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Aronoff, D. (2024). *Targeted Nakamoto: A Bitcoin Protocol to Balance Network Security and Carbon Emissions*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2405.15089).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "aronoff-2024-targeted-nakamoto-bitcoin",
  "type": "report",
  "title": "Targeted Nakamoto: A Bitcoin Protocol to Balance Network Security and Carbon Emissions",
  "author": [
    {
      "given": "Daniel",
      "family": "Aronoff"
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
  "URL": "https://doi.org/10.48550/arxiv.2405.15089",
  "DOI": "10.48550/arxiv.2405.15089"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2405.15089`, arXiv `2405.15089`, OpenAlex `W4399061834`). Inspected abstract and bibliographic scope (1074 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `870691` bytes, SHA-256 `49a948993d219b66e07d6381988952709af81fe96d3dee28629b013ce2cc715a`) and full registry metadata snapshot (SHA-256 `4d16e8000aa4f5dc2da06bdc7c85ccc6fd8d84c463edc2041d3db74e18232100`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
