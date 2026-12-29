---
title: "Mad-Dag: Protecting Blockchain Consensus From MEV"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bar-2026-mad-dag-protecting"
---
# Mad-Dag: Protecting Blockchain Consensus From MEV

This record registers and evaluates *Mad-Dag: Protecting Blockchain Consensus From MEV* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bar-Zur, R., Eyal, I., & Tamar, A. (2026). *Mad-Dag: Protecting Blockchain Consensus From MEV*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp63933.2026.00176).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bar-2026-mad-dag-protecting",
  "type": "paper-conference",
  "title": "Mad-Dag: Protecting Blockchain Consensus From MEV",
  "author": [
    {
      "given": "Roi",
      "family": "Bar-Zur"
    },
    {
      "given": "Ittay",
      "family": "Eyal"
    },
    {
      "given": "Aviv",
      "family": "Tamar"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1109/sp63933.2026.00176",
  "DOI": "10.1109/sp63933.2026.00176"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp63933.2026.00176`, arXiv `2511.21552`, OpenAlex `W4416791622`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1226738` bytes, SHA-256 `9d976638a002dc601c454ab9a646e645a1bd965a220a7de7af69c9e4e754b6ed`) and full registry metadata snapshot (SHA-256 `1d756405c73f3707ad9df950e80d88f9a626cdc5d08a716570868ed0e3e9793d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
