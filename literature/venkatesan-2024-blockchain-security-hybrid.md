---
title: "Blockchain security enhancement: an approach towards hybrid consensus algorithms and machine learning techniques"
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
reference_key: "venkatesan-2024-blockchain-security-hybrid"
---
# Blockchain security enhancement: an approach towards hybrid consensus algorithms and machine learning techniques

This record registers and evaluates *Blockchain security enhancement: an approach towards hybrid consensus algorithms and machine learning techniques* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Venkatesan, K., & Rahayu, S. B. (2024). *Blockchain security enhancement: an approach towards hybrid consensus algorithms and machine learning techniques*. Scientific Reports. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1038/s41598-024-51578-7).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "venkatesan-2024-blockchain-security-hybrid",
  "type": "article-journal",
  "title": "Blockchain security enhancement: an approach towards hybrid consensus algorithms and machine learning techniques",
  "author": [
    {
      "given": "Kavitha",
      "family": "Venkatesan"
    },
    {
      "given": "Syarifah Bahiyah",
      "family": "Rahayu"
    }
  ],
  "container-title": "Scientific Reports",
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
  "URL": "https://doi.org/10.1038/s41598-024-51578-7",
  "DOI": "10.1038/s41598-024-51578-7"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1038/s41598-024-51578-7`, OpenAlex `W4390732526`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `243` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2131199` bytes, SHA-256 `a8d1dff5693108772be9176f6d6e1f7448425339aadd1a31bb412895caf8efa9`) and full registry metadata snapshot (SHA-256 `3a609874e135737e095a3cb7c9c7f980f9be3123e1a674306e7371f9f9667a83`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `87/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
