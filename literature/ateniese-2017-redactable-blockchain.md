---
title: "Redactable Blockchain – or – Rewriting History in Bitcoin and Friends"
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
reference_key: "ateniese-2017-redactable-blockchain"
---
# Redactable Blockchain – or – Rewriting History in Bitcoin and Friends

This record registers and evaluates *Redactable Blockchain – or – Rewriting History in Bitcoin and Friends* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ateniese, G., Magri, B., Venturi, D., & Andrade, E. R. (2017). *Redactable Blockchain – or – Rewriting History in Bitcoin and Friends*. IEEE European Symposium on Security and Privacy. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/eurosp.2017.37).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ateniese-2017-redactable-blockchain",
  "type": "paper-conference",
  "title": "Redactable Blockchain \u2013 or \u2013 Rewriting History in Bitcoin and Friends",
  "author": [
    {
      "given": "Giuseppe",
      "family": "Ateniese"
    },
    {
      "given": "Bernardo",
      "family": "Magri"
    },
    {
      "given": "Daniele",
      "family": "Venturi"
    },
    {
      "given": "Ewerton R.",
      "family": "Andrade"
    }
  ],
  "container-title": "IEEE European Symposium on Security and Privacy",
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
  "URL": "https://doi.org/10.1109/eurosp.2017.37",
  "DOI": "10.1109/eurosp.2017.37"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/eurosp.2017.37`, OpenAlex `W2724185994`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `530` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ea162a50777c48e7221cd4cdc48e350306a44c9685193f7cf49ec640708981a3`) are staged outside version control under gitignored `literature/downloads/metadata/ateniese-2017-redactable-blockchain.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `23/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
