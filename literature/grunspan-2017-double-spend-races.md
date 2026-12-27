---
title: "Double spend races"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "grunspan-2017-double-spend-races"
---
# Double spend races

This record registers and evaluates *Double spend races* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Grunspan, C., & Pérez-Marco, R. (2018). *Double spend races*. International Journal of Theoretical and Applied Finance, *21*(8), 1850053. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1702.02867), DOI [10.1142/s021902491850053x](https://doi.org/10.1142/s021902491850053x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "grunspan-2017-double-spend-races",
  "type": "article-journal",
  "title": "Double spend races",
  "author": [
    {
      "given": "Cyril",
      "family": "Grunspan"
    },
    {
      "given": "Ricardo",
      "family": "Pérez-Marco"
    }
  ],
  "container-title": "International Journal of Theoretical and Applied Finance",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://arxiv.org/abs/1702.02867",
  "DOI": "10.1142/s021902491850053x",
  "volume": "21",
  "issue": "8",
  "page": "1850053"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.1142/s021902491850053x`, arXiv `1702.02867`). Inspected abstract and bibliographic scope (591 characters of registry abstract text; `90` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `851549` bytes, SHA-256 `f1072a95fd30c43be32705e42bbb98672f0604a228bb438b3155919556ee44c1`) and full registry metadata snapshot (SHA-256 `ca350ddd16e7e20d5214b56f199b317c5f79b2de8ff7220ee97af975e57ec5b2`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Grunspan & Perez-Marco (2017) exact incomplete-beta closed forms for PoW double-spend races. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
