---
title: "Permacoin: Repurposing Bitcoin Work for Data Preservation"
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
reference_key: "miller-2014-permacoin-repurposing-bitcoin"
---
# Permacoin: Repurposing Bitcoin Work for Data Preservation

This record registers and evaluates *Permacoin: Repurposing Bitcoin Work for Data Preservation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Miller, A. E., Juels, A., Shi, E., Parno, B. J., & Katz, J. I. (2014). *Permacoin: Repurposing Bitcoin Work for Data Preservation*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp.2014.37).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "miller-2014-permacoin-repurposing-bitcoin",
  "type": "paper-conference",
  "title": "Permacoin: Repurposing Bitcoin Work for Data Preservation",
  "author": [
    {
      "given": "Andrew E.",
      "family": "Miller"
    },
    {
      "given": "Ari",
      "family": "Juels"
    },
    {
      "given": "Elaine",
      "family": "Shi"
    },
    {
      "given": "Bryan Jeffery",
      "family": "Parno"
    },
    {
      "given": "Jonathan I.",
      "family": "Katz"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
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
  "URL": "https://doi.org/10.1109/sp.2014.37",
  "DOI": "10.1109/sp.2014.37"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp.2014.37`, OpenAlex `W1978649650`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `352` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `537091` bytes, SHA-256 `9e5fb6a81b03b37708bf02157cf7e40675f9c9b61a7f99bb0c5e2c0cef8580de`) and full registry metadata snapshot (SHA-256 `745fc1fdbd6f46e649d036855dcffff3ad2cf1b922a630018d79d711bfbf76a5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
