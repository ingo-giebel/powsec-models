---
title: "Decentralization is Vulnerable Under the Gap Game"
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
reference_key: "liu-2019-decentralization-vulnerable-gap"
---
# Decentralization is Vulnerable Under the Gap Game

This record registers and evaluates *Decentralization is Vulnerable Under the Gap Game* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liu, Y., Ke, J., Xu, Q., Jiang, H., & Wang, H. (2019). *Decentralization is Vulnerable Under the Gap Game*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2019.2927257).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liu-2019-decentralization-vulnerable-gap",
  "type": "article-journal",
  "title": "Decentralization is Vulnerable Under the Gap Game",
  "author": [
    {
      "given": "Yiran",
      "family": "Liu"
    },
    {
      "given": "Junming",
      "family": "Ke"
    },
    {
      "given": "Qiuliang",
      "family": "Xu"
    },
    {
      "given": "Han",
      "family": "Jiang"
    },
    {
      "given": "Hao",
      "family": "Wang"
    }
  ],
  "container-title": "IEEE Access",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1109/access.2019.2927257",
  "DOI": "10.1109/access.2019.2927257"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2019.2927257`, OpenAlex `W2956975808`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `12` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3070788` bytes, SHA-256 `ecf1a073a7223e5cf9bc5e8f1a55ce63b18dafdb46326f976d3e81e9f3ed863f`) and full registry metadata snapshot (SHA-256 `8e8e54577415a8838cb71f780724c022ee809c97335e2428a541ec930c1af0a0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
