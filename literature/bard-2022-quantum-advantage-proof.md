---
title: "Quantum advantage on proof of work"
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
reference_key: "bard-2022-quantum-advantage-proof"
---
# Quantum advantage on proof of work

This record registers and evaluates *Quantum advantage on proof of work* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bard, D. A., Kearney, J. J., & Pérez-Delgado, C. A. (2022). *Quantum advantage on proof of work*. Array. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.array.2022.100225).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bard-2022-quantum-advantage-proof",
  "type": "article-journal",
  "title": "Quantum advantage on proof of work",
  "author": [
    {
      "given": "Dan A.",
      "family": "Bard"
    },
    {
      "given": "Joseph J.",
      "family": "Kearney"
    },
    {
      "given": "Carlos A.",
      "family": "P\u00e9rez-Delgado"
    }
  ],
  "container-title": "Array",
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
  "URL": "https://doi.org/10.1016/j.array.2022.100225",
  "DOI": "10.1016/j.array.2022.100225"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.array.2022.100225`, arXiv `2105.01821`, OpenAlex `W3159555269`). Inspected abstract and bibliographic scope (1061 characters of registry abstract text; `39` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `82c328c7b6fcebcfe0f3d1ad3905834a8912e70075cb3499c8e4557e5c54f262`) are staged outside version control under gitignored `literature/downloads/metadata/bard-2022-quantum-advantage-proof.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
