---
title: "51% Attack via Difficulty Increase with a Small Quantum Miner"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "bailey-2024-attack-via-difficulty"
---
# 51% Attack via Difficulty Increase with a Small Quantum Miner

This record registers and evaluates *51% Attack via Difficulty Increase with a Small Quantum Miner* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bailey, B., & Sattath, O. (2024). *51% Attack via Difficulty Increase with a Small Quantum Miner*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2403.08023), DOI [10.48550/arxiv.2403.08023](https://doi.org/10.48550/arxiv.2403.08023).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bailey-2024-attack-via-difficulty",
  "type": "report",
  "title": "51% Attack via Difficulty Increase with a Small Quantum Miner",
  "author": [
    {
      "given": "Bolton",
      "family": "Bailey"
    },
    {
      "given": "Or",
      "family": "Sattath"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2403.08023",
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
  "URL": "https://arxiv.org/abs/2403.08023",
  "DOI": "10.48550/arxiv.2403.08023"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2403.08023`, arXiv `2403.08023`). Inspected abstract and bibliographic scope (1026 characters of registry abstract text; `3` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `566485` bytes, SHA-256 `25db00735e6f4e91bb1c094950fd77cce0105a8a2c657319dc20594f7afbb70a`) and full registry metadata snapshot (SHA-256 `9b6d171d2ffc9f55f3eb714e4788371c90978fdb015e84820195585923e01669`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `66/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
