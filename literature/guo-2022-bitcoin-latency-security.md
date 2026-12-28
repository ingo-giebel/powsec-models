---
title: "Bitcoin's Latency--Security Analysis Made Simple"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "guo-2022-bitcoin-latency-security"
---
# Bitcoin's Latency--Security Analysis Made Simple

This record registers and evaluates *Bitcoin's Latency--Security Analysis Made Simple* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Guo, D., & Ren, L. (2022). *Bitcoin's Latency--Security Analysis Made Simple*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2203.06357), DOI [10.48550/arxiv.2203.06357](https://doi.org/10.48550/arxiv.2203.06357).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "guo-2022-bitcoin-latency-security",
  "type": "report",
  "title": "Bitcoin's Latency--Security Analysis Made Simple",
  "author": [
    {
      "given": "Dongning",
      "family": "Guo"
    },
    {
      "given": "Ling",
      "family": "Ren"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2203.06357",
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
  "URL": "https://arxiv.org/abs/2203.06357",
  "DOI": "10.48550/arxiv.2203.06357"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2203.06357`, arXiv `2203.06357`). Inspected abstract and bibliographic scope (665 characters of registry abstract text; `42` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `884822` bytes, SHA-256 `46d5f8ffe7d20e38a959ea25c255253d762c00e4ea34ded0cb460b5ae1df5dce`) and full registry metadata snapshot (SHA-256 `09e85d7954147b8f7e45287277c4342f006839ce5110d2050ce9e621f4b25b82`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Guo & Ren (2022) tight security bounds for Nakamoto consensus under variable mining power. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
