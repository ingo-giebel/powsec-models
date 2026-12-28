---
title: "Pricing Security in Proof-of-Work Systems"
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
reference_key: "bissias-2020-pricing-security-proof"
---
# Pricing Security in Proof-of-Work Systems

This record registers and evaluates *Pricing Security in Proof-of-Work Systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bissias, G. D., Böhme, R., Thibodeau, D., & Levine, B. N. (2020). *Pricing Security in Proof-of-Work Systems*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2012.03706).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bissias-2020-pricing-security-proof",
  "type": "report",
  "title": "Pricing Security in Proof-of-Work Systems",
  "author": [
    {
      "given": "George Dean",
      "family": "Bissias"
    },
    {
      "given": "Rainer",
      "family": "B\u00f6hme"
    },
    {
      "given": "David",
      "family": "Thibodeau"
    },
    {
      "given": "Brian Neil",
      "family": "Levine"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.48550/arxiv.2012.03706",
  "DOI": "10.48550/arxiv.2012.03706"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2012.03706`, arXiv `2012.03706`, OpenAlex `W3115318028`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1698100` bytes, SHA-256 `bc1cc8134fac70f101ba95df9c6241e52502fb5597b1a0b8ea6c46206e533c08`) and full registry metadata snapshot (SHA-256 `b42be406656ab4c99b29f43d3e69454d539eb82a0590b177d8f91dc1fae3eebf`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
