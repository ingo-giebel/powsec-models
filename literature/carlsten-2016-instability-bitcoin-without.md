---
title: "On the Instability of Bitcoin Without the Block Reward"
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
reference_key: "carlsten-2016-instability-bitcoin-without"
---
# On the Instability of Bitcoin Without the Block Reward

This record registers and evaluates *On the Instability of Bitcoin Without the Block Reward* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Carlsten, M., Kalodner, H., Weinberg, S. M., & Narayanan, A. (2016). *On the Instability of Bitcoin Without the Block Reward*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/2976749.2978408).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "carlsten-2016-instability-bitcoin-without",
  "type": "paper-conference",
  "title": "On the Instability of Bitcoin Without the Block Reward",
  "author": [
    {
      "given": "Miles",
      "family": "Carlsten"
    },
    {
      "given": "Harry",
      "family": "Kalodner"
    },
    {
      "given": "Seth Matthew",
      "family": "Weinberg"
    },
    {
      "given": "Arvind",
      "family": "Narayanan"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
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
  "URL": "https://doi.org/10.1145/2976749.2978408",
  "DOI": "10.1145/2976749.2978408"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/2976749.2978408`, OpenAlex `W2535029869`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `460` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `9b86efe53c4b88b0d642575b334d6e10323158ffc565a7e7f18e4b8d4e4bb5c7`) are staged outside version control under gitignored `literature/downloads/metadata/carlsten-2016-instability-bitcoin-without.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Carlsten et al. (2016) seminal proof of zero-subsidy fee-only PoW undercutting and fork instability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
