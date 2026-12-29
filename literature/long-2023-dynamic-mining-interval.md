---
title: "Dynamic Mining Interval to Improve Blockchain Throughput"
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
reference_key: "long-2023-dynamic-mining-interval"
---
# Dynamic Mining Interval to Improve Blockchain Throughput

This record registers and evaluates *Dynamic Mining Interval to Improve Blockchain Throughput* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Long, H., Zhao, X., & Si, Y. (2023). *Dynamic Mining Interval to Improve Blockchain Throughput*. IEEE International Conference on Big Data (BigData). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/bigdata59044.2023.10386281).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "long-2023-dynamic-mining-interval",
  "type": "paper-conference",
  "title": "Dynamic Mining Interval to Improve Blockchain Throughput",
  "author": [
    {
      "given": "Hou-Wan",
      "family": "Long"
    },
    {
      "given": "Xiongfei",
      "family": "Zhao"
    },
    {
      "given": "Yain\u2010Whar",
      "family": "Si"
    }
  ],
  "container-title": "IEEE International Conference on Big Data (BigData)",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1109/bigdata59044.2023.10386281",
  "DOI": "10.1109/bigdata59044.2023.10386281"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/bigdata59044.2023.10386281`, arXiv `2312.14038`, OpenAlex `W4391092914`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `6` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `638448` bytes, SHA-256 `49a53d511c8d5f304780bd25823e0fbaf44da8e63dec492d4ae72217b6fa7dda`) and full registry metadata snapshot (SHA-256 `918d3eba0d5e79ee0ff745cfc9af2218552203bba3b482240efa7861b2d5632a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
