---
title: "Bitcoin and Blockchain: Security and Privacy"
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
reference_key: "zaghloul-2020-bitcoin-blockchain-security"
---
# Bitcoin and Blockchain: Security and Privacy

This record registers and evaluates *Bitcoin and Blockchain: Security and Privacy* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zaghloul, E., Li, T., Mutka, M. W., & Ren, J. (2020). *Bitcoin and Blockchain: Security and Privacy*. IEEE Internet of Things Journal. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/jiot.2020.3004273).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zaghloul-2020-bitcoin-blockchain-security",
  "type": "article-journal",
  "title": "Bitcoin and Blockchain: Security and Privacy",
  "author": [
    {
      "given": "Ehab",
      "family": "Zaghloul"
    },
    {
      "given": "Tongtong",
      "family": "Li"
    },
    {
      "given": "Matt W.",
      "family": "Mutka"
    },
    {
      "given": "Jian",
      "family": "Ren"
    }
  ],
  "container-title": "IEEE Internet of Things Journal",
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
  "URL": "https://doi.org/10.1109/jiot.2020.3004273",
  "DOI": "10.1109/jiot.2020.3004273"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/jiot.2020.3004273`, arXiv `1904.11435`, OpenAlex `W3036587696`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `231` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `941529` bytes, SHA-256 `80c14ae174fccdc2ddf0d6ddee352ec190cae607604c22c8f3f8f7564fd52f6d`) and full registry metadata snapshot (SHA-256 `b3569915a26ca3778104ef9577b595ef5cc43b938b83eb002d1ae186f2d2b10a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
