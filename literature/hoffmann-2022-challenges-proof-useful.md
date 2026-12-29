---
title: "Challenges of Proof-of-Useful-Work (PoUW)"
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
reference_key: "hoffmann-2022-challenges-proof-useful"
---
# Challenges of Proof-of-Useful-Work (PoUW)

This record registers and evaluates *Challenges of Proof-of-Useful-Work (PoUW)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hoffmann, F. Z. (2022). *Challenges of Proof-of-Useful-Work (PoUW)*. IEEE Global Emerging Technology Blockchain Forum: Blockchain & Beyond (iGETblockchain). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/igetblockchain56591.2022.10087185).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hoffmann-2022-challenges-proof-useful",
  "type": "paper-conference",
  "title": "Challenges of Proof-of-Useful-Work (PoUW)",
  "author": [
    {
      "given": "Felix Z.",
      "family": "Hoffmann"
    }
  ],
  "container-title": "IEEE Global Emerging Technology Blockchain Forum: Blockchain & Beyond (iGETblockchain)",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1109/igetblockchain56591.2022.10087185",
  "DOI": "10.1109/igetblockchain56591.2022.10087185"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/igetblockchain56591.2022.10087185`, arXiv `2209.03865`, OpenAlex `W4362501973`). Inspected abstract and bibliographic scope (900 characters of registry abstract text; `21` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `110250` bytes, SHA-256 `68b423f26773bb6373b7288fc02f1356950712ece629dddd56c909b3726dd7b2`) and full registry metadata snapshot (SHA-256 `5795ed1a05dfbae7a5804620c74a0d90028a4dcea7dd0b5234dca2d99563e6c2`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
