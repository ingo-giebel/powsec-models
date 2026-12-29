---
title: "Everything is a Race and Nakamoto Always Wins"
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
reference_key: "dembo-2020-everything-race-nakamoto"
---
# Everything is a Race and Nakamoto Always Wins

This record registers and evaluates *Everything is a Race and Nakamoto Always Wins* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dembo, A., Kannan, S., Tas, E. N., Tse, D. N. C., Viswanath, P., Wang, X., & Zeitouni, O. (2020). *Everything is a Race and Nakamoto Always Wins*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3372297.3417290).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "dembo-2020-everything-race-nakamoto",
  "type": "paper-conference",
  "title": "Everything is a Race and Nakamoto Always Wins",
  "author": [
    {
      "given": "Amir",
      "family": "Dembo"
    },
    {
      "given": "Sreeram",
      "family": "Kannan"
    },
    {
      "given": "Ertem Nusret",
      "family": "Tas"
    },
    {
      "given": "David N. C.",
      "family": "Tse"
    },
    {
      "given": "Pramod",
      "family": "Viswanath"
    },
    {
      "given": "Xuechao",
      "family": "Wang"
    },
    {
      "given": "Ofer",
      "family": "Zeitouni"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1145/3372297.3417290",
  "DOI": "10.1145/3372297.3417290"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3372297.3417290`, arXiv `2005.10484`, OpenAlex `W3027304148`). Inspected abstract and bibliographic scope (835 characters of registry abstract text; `153` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `787ed3409c3c1a230b48e848cae95045515a1264cf9a2b1de9b27a21daf7aa3a`) are staged outside version control under gitignored `literature/downloads/metadata/dembo-2020-everything-race-nakamoto.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `98/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Dembo et al. CCS'20 exact race-analysis security bounds for Nakamoto consensus. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
