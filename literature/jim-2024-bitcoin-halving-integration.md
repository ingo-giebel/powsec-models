---
title: "Bitcoin halving and the integration of cryptocurrency and forex markets: An analysis of the higher-order moment spillovers"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "jim-2024-bitcoin-halving-integration"
---
# Bitcoin halving and the integration of cryptocurrency and forex markets: An analysis of the higher-order moment spillovers

This record registers and evaluates *Bitcoin halving and the integration of cryptocurrency and forex markets: An analysis of the higher-order moment spillovers* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jiménez, I., Mora‐Valencia, A., & Perote, J. (2024). *Bitcoin halving and the integration of cryptocurrency and forex markets: An analysis of the higher-order moment spillovers*. International Review of Economics & Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.iref.2024.02.022).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jim-2024-bitcoin-halving-integration",
  "type": "article-journal",
  "title": "Bitcoin halving and the integration of cryptocurrency and forex markets: An analysis of the higher-order moment spillovers",
  "author": [
    {
      "given": "In\u00e9s",
      "family": "Jim\u00e9nez"
    },
    {
      "given": "Andr\u00e9s",
      "family": "Mora\u2010Valencia"
    },
    {
      "given": "Javier",
      "family": "Perote"
    }
  ],
  "container-title": "International Review of Economics & Finance",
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
  "URL": "https://doi.org/10.1016/j.iref.2024.02.022",
  "DOI": "10.1016/j.iref.2024.02.022"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.iref.2024.02.022`, OpenAlex `W4391782947`). Inspected abstract and bibliographic scope (702 characters of registry abstract text; `34` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `31a69f27f895d3fdb04d10479b80f0632f8325d3b39a0daa9f3aafa0b16dadd6`) are staged outside version control under gitignored `literature/downloads/metadata/jim-2024-bitcoin-halving-integration.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
