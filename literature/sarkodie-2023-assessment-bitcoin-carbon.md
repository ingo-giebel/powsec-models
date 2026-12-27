---
title: "Assessment of Bitcoin carbon footprint"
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
reference_key: "sarkodie-2023-assessment-bitcoin-carbon"
---
# Assessment of Bitcoin carbon footprint

This record registers and evaluates *Assessment of Bitcoin carbon footprint* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sarkodie, S. A., Amani, M. A., Ahmed, M. Y., & Owusu, P. A. (2023). *Assessment of Bitcoin carbon footprint*. Sustainable Horizons. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.horiz.2023.100060).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sarkodie-2023-assessment-bitcoin-carbon",
  "type": "article-journal",
  "title": "Assessment of Bitcoin carbon footprint",
  "author": [
    {
      "given": "Samuel Asumadu",
      "family": "Sarkodie"
    },
    {
      "given": "Mohammad Amin",
      "family": "Amani"
    },
    {
      "given": "Maruf Yakubu",
      "family": "Ahmed"
    },
    {
      "given": "Phebe Asantewaa",
      "family": "Owusu"
    }
  ],
  "container-title": "Sustainable Horizons",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1016/j.horiz.2023.100060",
  "DOI": "10.1016/j.horiz.2023.100060"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.horiz.2023.100060`, OpenAlex `W4380987788`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `49` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f3e7e628b91cbc1c0e61370dd2420d6b2517ff664b34380f2343290d2a048433`) are staged outside version control under gitignored `literature/downloads/metadata/sarkodie-2023-assessment-bitcoin-carbon.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `86/100`: methodological rigor `21/25`, coupled-model relevance `22/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
