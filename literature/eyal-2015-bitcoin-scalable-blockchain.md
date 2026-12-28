---
title: "Bitcoin-NG: A Scalable Blockchain Protocol"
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
reference_key: "eyal-2015-bitcoin-scalable-blockchain"
---
# Bitcoin-NG: A Scalable Blockchain Protocol

This record registers and evaluates *Bitcoin-NG: A Scalable Blockchain Protocol* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Eyal, I., Gencer, A. E., Sirer, E. G., & van Renesse, R. (2015). *Bitcoin-NG: A Scalable Blockchain Protocol*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1510.02037).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "eyal-2015-bitcoin-scalable-blockchain",
  "type": "report",
  "title": "Bitcoin-NG: A Scalable Blockchain Protocol",
  "author": [
    {
      "given": "Ittay",
      "family": "Eyal"
    },
    {
      "given": "Adem Efe",
      "family": "Gencer"
    },
    {
      "given": "Emin G\u00fcn",
      "family": "Sirer"
    },
    {
      "given": "Robbert",
      "family": "van Renesse"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.48550/arxiv.1510.02037",
  "DOI": "10.48550/arxiv.1510.02037"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1510.02037`, arXiv `1510.02037`, OpenAlex `W2181397138`). Inspected abstract and bibliographic scope (1134 characters of registry abstract text; `951` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1745116` bytes, SHA-256 `2784750834813f2e8081aaebd536dc19a6d307255631196bcac875563c761ee4`) and full registry metadata snapshot (SHA-256 `7a63a3a2e3b6c88a69c6af731dd6f549a491cf806427833e052fe8cad164b1fe`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
