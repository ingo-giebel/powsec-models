---
title: "Enhancing Bitcoin Security and Performance with Strong Consistency via Collective Signing"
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
reference_key: "kokoris-2016-enhancing-bitcoin-security"
---
# Enhancing Bitcoin Security and Performance with Strong Consistency via Collective Signing

This record registers and evaluates *Enhancing Bitcoin Security and Performance with Strong Consistency via Collective Signing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kokoris-Kogias, E., Jovanovic, P., Gailly, N., Khoffi, I., Gasser, L., & Ford, B. (2016). *Enhancing Bitcoin Security and Performance with Strong Consistency via Collective Signing*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1602.06997).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kokoris-2016-enhancing-bitcoin-security",
  "type": "report",
  "title": "Enhancing Bitcoin Security and Performance with Strong Consistency via Collective Signing",
  "author": [
    {
      "given": "Eleftherios",
      "family": "Kokoris-Kogias"
    },
    {
      "given": "Philipp",
      "family": "Jovanovic"
    },
    {
      "given": "Nicolas",
      "family": "Gailly"
    },
    {
      "given": "Ismail",
      "family": "Khoffi"
    },
    {
      "given": "Linus",
      "family": "Gasser"
    },
    {
      "given": "Bryan",
      "family": "Ford"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.48550/arxiv.1602.06997",
  "DOI": "10.48550/arxiv.1602.06997"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1602.06997`, arXiv `1602.06997`, OpenAlex `W2281208003`). Inspected abstract and bibliographic scope (1158 characters of registry abstract text; `423` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `572985` bytes, SHA-256 `53646e777cd1f62ca33143b899d846f4abf229fae8905cfecc698c0551c2d4a7`) and full registry metadata snapshot (SHA-256 `412f8f52e42d4a96e53231d82ea1c259ce15a56c3359ebf0707ea02e5b4b4035`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
