---
title: "ZeroBlock: Timestamp-Free Prevention of Block-Withholding Attack in Bitcoin"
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
reference_key: "solat-2016-zeroblock-timestamp-free"
---
# ZeroBlock: Timestamp-Free Prevention of Block-Withholding Attack in Bitcoin

This record registers and evaluates *ZeroBlock: Timestamp-Free Prevention of Block-Withholding Attack in Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Solat, S., & Potop-Butucaru, M. (2016). *ZeroBlock: Timestamp-Free Prevention of Block-Withholding Attack in Bitcoin*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1605.02435).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "solat-2016-zeroblock-timestamp-free",
  "type": "report",
  "title": "ZeroBlock: Timestamp-Free Prevention of Block-Withholding Attack in Bitcoin",
  "author": [
    {
      "given": "Siamak",
      "family": "Solat"
    },
    {
      "given": "Maria",
      "family": "Potop-Butucaru"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.48550/arxiv.1605.02435",
  "DOI": "10.48550/arxiv.1605.02435"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1605.02435`, arXiv `1605.02435`, OpenAlex `W2553353335`). Inspected abstract and bibliographic scope (1090 characters of registry abstract text; `108` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `461999` bytes, SHA-256 `23a4374dfeeefe4aa705c0d9fa35b2c47dc5af4fae73f413378ffd7fc4f11497`) and full registry metadata snapshot (SHA-256 `b486537e5dae7e9276d6149254b105f22e877ca97ee02a3ea8256261647177a7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
