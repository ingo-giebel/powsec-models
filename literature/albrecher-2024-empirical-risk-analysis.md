---
title: "Empirical risk analysis of mining a Proof-of-Work blockchain"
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
reference_key: "albrecher-2024-empirical-risk-analysis"
---
# Empirical risk analysis of mining a Proof-of-Work blockchain

This record registers and evaluates *Empirical risk analysis of mining a Proof-of-Work blockchain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Albrecher, H., Finger, D., & Goffard, P. (2024). *Empirical risk analysis of mining a Proof-of-Work blockchain*. Decisions in Economics and Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10203-024-00458-w).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "albrecher-2024-empirical-risk-analysis",
  "type": "article-journal",
  "title": "Empirical risk analysis of mining a Proof-of-Work blockchain",
  "author": [
    {
      "given": "Hansj\u00f6rg",
      "family": "Albrecher"
    },
    {
      "given": "Dina",
      "family": "Finger"
    },
    {
      "given": "Pierre-Olivier",
      "family": "Goffard"
    }
  ],
  "container-title": "Decisions in Economics and Finance",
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
  "URL": "https://doi.org/10.1007/s10203-024-00458-w",
  "DOI": "10.1007/s10203-024-00458-w"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10203-024-00458-w`, OpenAlex `W4390881672`). Inspected abstract and bibliographic scope (858 characters of registry abstract text; `6` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3364979` bytes, SHA-256 `f0b65a5793104747e7a8247eb149942198499a484074efa00e0e8b4025c314f3`) and full registry metadata snapshot (SHA-256 `dbe8a4089db73ec029f4c05e117ec8dac4838dd7c6e177a9477e95b42838bed5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
