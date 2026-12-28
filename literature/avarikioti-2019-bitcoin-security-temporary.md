---
title: "Bitcoin Security under Temporary Dishonest Majority"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "avarikioti-2019-bitcoin-security-temporary"
---
# Bitcoin Security under Temporary Dishonest Majority

This record registers and evaluates *Bitcoin Security under Temporary Dishonest Majority* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Avarikioti, Z., Kaeppeli, L., Wang, Y., & Wattenhofer, R. P. (2019). *Bitcoin Security under Temporary Dishonest Majority*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1908.00427).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "avarikioti-2019-bitcoin-security-temporary",
  "type": "report",
  "title": "Bitcoin Security under Temporary Dishonest Majority",
  "author": [
    {
      "given": "Zeta",
      "family": "Avarikioti"
    },
    {
      "given": "Lukas",
      "family": "Kaeppeli"
    },
    {
      "given": "Yuyi",
      "family": "Wang"
    },
    {
      "given": "Roger P.",
      "family": "Wattenhofer"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.1908.00427",
  "DOI": "10.48550/arxiv.1908.00427"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1908.00427`, arXiv `1908.00427`, OpenAlex `W2966855322`). Inspected abstract and bibliographic scope (566 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `287574` bytes, SHA-256 `fed1e2adec3d23f28103b927c083c6b8cda656053e5d8a98b367c44efa84a0b3`) and full registry metadata snapshot (SHA-256 `d140d87f12b8164bffb5f0b451cea0aaedfba61d336bd3040aa608f65a36953a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `62/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
