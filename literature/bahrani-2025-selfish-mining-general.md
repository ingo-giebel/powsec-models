---
title: "Selfish Mining Under General Stochastic Rewards"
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
reference_key: "bahrani-2025-selfish-mining-general"
---
# Selfish Mining Under General Stochastic Rewards

This record registers and evaluates *Selfish Mining Under General Stochastic Rewards* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bahrani, M., Neuder, M., & Weinberg, S. M. (2025). *Selfish Mining Under General Stochastic Rewards*. In *7th Conference on Advances in Financial Technologies (AFT 2025), LIPIcs, Volume 354* (pp. 20:1-20:23). Schloss Dagstuhl – Leibniz-Zentrum für Informatik. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2025.20).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bahrani-2025-selfish-mining-general",
  "type": "paper-conference",
  "title": "Selfish Mining Under General Stochastic Rewards",
  "author": [
    {
      "given": "Maryam",
      "family": "Bahrani"
    },
    {
      "given": "Michael",
      "family": "Neuder"
    },
    {
      "given": "Seth Matthew",
      "family": "Weinberg"
    }
  ],
  "container-title": "7th Conference on Advances in Financial Technologies (AFT 2025), LIPIcs, Volume 354",
  "publisher": "Schloss Dagstuhl \u2013 Leibniz-Zentrum f\u00fcr Informatik",
  "volume": "354",
  "page": "20:1-20:23",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.4230/lipics.aft.2025.20",
  "DOI": "10.4230/lipics.aft.2025.20"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2025.20`, arXiv `2502.20360`, OpenAlex `W7110230378`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1297155` bytes, SHA-256 `f7d82f07f6e2f24e8e81fe95c341af61ffe4adb064379ae2580120c6284f8137`) and full registry metadata snapshot (SHA-256 `ad460c71193599f68fd7189c8b1af357dee28c70ecef0da49e2b0f67716be022`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Publication type, conference proceedings title (`7th Conference on Advances in Financial Technologies (AFT 2025), LIPIcs, Volume 354`), page span (`20:1-20:23`), and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`) were reconciled on `2026-12-29` against the DataCite DOI registry.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
