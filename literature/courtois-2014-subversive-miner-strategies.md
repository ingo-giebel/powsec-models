---
title: "On Subversive Miner Strategies and Block Withholding Attack in Bitcoin Digital Currency"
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
reference_key: "courtois-2014-subversive-miner-strategies"
---
# On Subversive Miner Strategies and Block Withholding Attack in Bitcoin Digital Currency

This record registers and evaluates *On Subversive Miner Strategies and Block Withholding Attack in Bitcoin Digital Currency* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Courtois, N. T., & Bahack, L. (2014). *On Subversive Miner Strategies and Block Withholding Attack in Bitcoin Digital Currency*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1402.1718).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "courtois-2014-subversive-miner-strategies",
  "type": "report",
  "title": "On Subversive Miner Strategies and Block Withholding Attack in Bitcoin Digital Currency",
  "author": [
    {
      "given": "Nicolas T.",
      "family": "Courtois"
    },
    {
      "given": "Lear",
      "family": "Bahack"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.48550/arxiv.1402.1718",
  "DOI": "10.48550/arxiv.1402.1718"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1402.1718`, arXiv `1402.1718`, OpenAlex `W1851144268`). Inspected abstract and bibliographic scope (1131 characters of registry abstract text; `282` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `475956` bytes, SHA-256 `be9305cfa1c387a6aa6ca4fe453055fd24ddb1d46bcfb4d72160d12585c610fe`) and full registry metadata snapshot (SHA-256 `11bbf55995d094c3c3e731b225e42f2655701d07f2ad0c3192f087920ea8ca67`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
