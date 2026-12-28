---
title: "Bonded Mining: Difficulty Adjustment by Miner Commitment"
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
reference_key: "bissias-2019-bonded-mining-difficulty"
---
# Bonded Mining: Difficulty Adjustment by Miner Commitment

This record registers and evaluates *Bonded Mining: Difficulty Adjustment by Miner Commitment* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bissias, G., Thibodeau, D., & Levine, B. N. (2019). *Bonded Mining: Difficulty Adjustment by Miner Commitment*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1907.00302), DOI [10.48550/arxiv.1907.00302](https://doi.org/10.48550/arxiv.1907.00302).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bissias-2019-bonded-mining-difficulty",
  "type": "report",
  "title": "Bonded Mining: Difficulty Adjustment by Miner Commitment",
  "author": [
    {
      "given": "George",
      "family": "Bissias"
    },
    {
      "given": "David",
      "family": "Thibodeau"
    },
    {
      "given": "Brian N.",
      "family": "Levine"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1907.00302",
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
  "URL": "https://arxiv.org/abs/1907.00302",
  "DOI": "10.48550/arxiv.1907.00302"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1907.00302`, arXiv `1907.00302`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `11` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `742674` bytes, SHA-256 `8833920f848b0728d114007ee8e82611a9a2b08bb4a08cf870cd37b364c93307`) and full registry metadata snapshot (SHA-256 `ad794e92ae730684aff96ae56abc0e309f57a524be16028cc4f57888819dc7d7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
