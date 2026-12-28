---
title: "Merged Bitcoin: Proof of Work Blockchains with Multiple Hash Types"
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
reference_key: "blake-2026-merged-bitcoin-proof"
---
# Merged Bitcoin: Proof of Work Blockchains with Multiple Hash Types

This record registers and evaluates *Merged Bitcoin: Proof of Work Blockchains with Multiple Hash Types* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Blake, C., Feng, C., Wang, X., & Yu, Q. (2026). *Merged Bitcoin: Proof of Work Blockchains with Multiple Hash Types*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2601.09090).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "blake-2026-merged-bitcoin-proof",
  "type": "report",
  "title": "Merged Bitcoin: Proof of Work Blockchains with Multiple Hash Types",
  "author": [
    {
      "given": "Christopher",
      "family": "Blake"
    },
    {
      "given": "Chen",
      "family": "Feng"
    },
    {
      "given": "Xuachao",
      "family": "Wang"
    },
    {
      "given": "Qianyu",
      "family": "Yu"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.48550/arxiv.2601.09090",
  "DOI": "10.48550/arxiv.2601.09090"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2601.09090`, arXiv `2601.09090`, OpenAlex `W7124269635`). Inspected abstract and bibliographic scope (874 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `338899` bytes, SHA-256 `d9861c27f46a5122e4af453ac77a7cddf4b49761c6583bf47878fb66a793d2cb`) and full registry metadata snapshot (SHA-256 `983d1a87fa1dd224fcd805f90ab9ee515a4ef91dc02ee43f80ce88daa725a8cb`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
