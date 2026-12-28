---
title: "Bitcoin Beacon"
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
reference_key: "bentov-2016-bitcoin-beacon"
---
# Bitcoin Beacon

This record registers and evaluates *Bitcoin Beacon* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bentov, I., Gabizon, A., & Zuckerman, D. (2016). *Bitcoin Beacon*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1605.04559).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bentov-2016-bitcoin-beacon",
  "type": "report",
  "title": "Bitcoin Beacon",
  "author": [
    {
      "given": "Iddo",
      "family": "Bentov"
    },
    {
      "given": "Ariel",
      "family": "Gabizon"
    },
    {
      "given": "David",
      "family": "Zuckerman"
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
  "URL": "https://doi.org/10.48550/arxiv.1605.04559",
  "DOI": "10.48550/arxiv.1605.04559"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1605.04559`, arXiv `1605.04559`, OpenAlex `W4394669279`). Inspected abstract and bibliographic scope (755 characters of registry abstract text; `46` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `361340` bytes, SHA-256 `6a258d02f7fe8aa68478a523afbf7e7bc03433f32c19db3989b0f9414144a5b7`) and full registry metadata snapshot (SHA-256 `87424e92fffcb2f8df93d89a1b69d657968f10728eebb4f295f660e108f86227`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
