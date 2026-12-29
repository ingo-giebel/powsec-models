---
title: "Catena: Efficient Non-equivocation via Bitcoin"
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
reference_key: "tomescu-2017-catena-efficient-non"
---
# Catena: Efficient Non-equivocation via Bitcoin

This record registers and evaluates *Catena: Efficient Non-equivocation via Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tomescu, A., & Devadas, S. (2017). *Catena: Efficient Non-equivocation via Bitcoin*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp.2017.19).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tomescu-2017-catena-efficient-non",
  "type": "paper-conference",
  "title": "Catena: Efficient Non-equivocation via Bitcoin",
  "author": [
    {
      "given": "Alin",
      "family": "Tomescu"
    },
    {
      "given": "Srinivas",
      "family": "Devadas"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1109/sp.2017.19",
  "DOI": "10.1109/sp.2017.19"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp.2017.19`, OpenAlex `W2671457145`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `164` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `299364df70070ea9de773794179ad2896266dcb8bdb025979533fda5e71cc219`) are staged outside version control under gitignored `literature/downloads/metadata/tomescu-2017-catena-efficient-non.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
