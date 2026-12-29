---
title: "Short Paper: Revisiting Difficulty Control for Blockchain Systems"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "meshkov-2017-short-paper-revisiting"
---
# Short Paper: Revisiting Difficulty Control for Blockchain Systems

This record registers and evaluates *Short Paper: Revisiting Difficulty Control for Blockchain Systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Meshkov, D., Chepurnoy, A., & Jansen, M. (2017). *Short Paper: Revisiting Difficulty Control for Blockchain Systems*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-319-67816-0_25).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "meshkov-2017-short-paper-revisiting",
  "type": "paper-conference",
  "title": "Short Paper: Revisiting Difficulty Control for Blockchain Systems",
  "author": [
    {
      "given": "Dmitry",
      "family": "Meshkov"
    },
    {
      "given": "Alexander",
      "family": "Chepurnoy"
    },
    {
      "given": "Marc",
      "family": "Jansen"
    }
  ],
  "container-title": "Lecture notes in computer science",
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
  "URL": "https://doi.org/10.1007/978-3-319-67816-0_25",
  "DOI": "10.1007/978-3-319-67816-0_25"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-319-67816-0_25`, OpenAlex `W2754365028`). Inspected registry bibliographic record, venue classification, and citation metadata (`58` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `de25bb094d8ad58f909f8df94349bc47818418028215eade62ed150404bbcf98`) are staged outside version control under gitignored `literature/downloads/metadata/meshkov-2017-short-paper-revisiting.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `88/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Meshkov, Chepurnoy, & Jansen (ESORICS DPM 2017) coin-hopping and strategic hashrate-oscillation attacks against reactive PoW difficulty control algorithms. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
