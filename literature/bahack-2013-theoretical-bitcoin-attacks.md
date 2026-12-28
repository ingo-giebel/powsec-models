---
title: "Theoretical Bitcoin Attacks with less than Half of the Computational Power (draft)"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bahack-2013-theoretical-bitcoin-attacks"
---
# Theoretical Bitcoin Attacks with less than Half of the Computational Power (draft)

This record registers and evaluates *Theoretical Bitcoin Attacks with less than Half of the Computational Power (draft)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bahack, L. (2013). *Theoretical Bitcoin Attacks with less than Half of the Computational Power (draft)*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1312.7013).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bahack-2013-theoretical-bitcoin-attacks",
  "type": "report",
  "title": "Theoretical Bitcoin Attacks with less than Half of the Computational Power (draft)",
  "author": [
    {
      "given": "Lear",
      "family": "Bahack"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.48550/arxiv.1312.7013",
  "DOI": "10.48550/arxiv.1312.7013"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1312.7013`, arXiv `1312.7013`, OpenAlex `W2098000533`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `148` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `205096` bytes, SHA-256 `8ebe7852bd4cc0902108c5f9203ac8d077232c2de9b770400a0fd0f4d8543bd6`) and full registry metadata snapshot (SHA-256 `6ad5871eccb425d90f96e1bfc66146a37b48cf66d8c84b4fc665130b269150f9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Bahack (2013) theoretical difficulty-raising and selfish-mining generalizations under retargeting. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
