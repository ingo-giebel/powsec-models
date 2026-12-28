---
title: "A PoW-less Bitcoin with Certified Byzantine Consensus"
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
reference_key: "benedetti-2022-pow-less-bitcoin"
---
# A PoW-less Bitcoin with Certified Byzantine Consensus

This record registers and evaluates *A PoW-less Bitcoin with Certified Byzantine Consensus* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Benedetti, M., De Sclavis, F., Favorito, M., Galano, G., Giammusso, S., Muci, A., & Nardelli, M. (2022). *A PoW-less Bitcoin with Certified Byzantine Consensus*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2207.06870).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "benedetti-2022-pow-less-bitcoin",
  "type": "report",
  "title": "A PoW-less Bitcoin with Certified Byzantine Consensus",
  "author": [
    {
      "given": "Marco",
      "family": "Benedetti"
    },
    {
      "given": "Francesco",
      "family": "De Sclavis"
    },
    {
      "given": "Marco",
      "family": "Favorito"
    },
    {
      "given": "Giuseppe",
      "family": "Galano"
    },
    {
      "given": "Sara",
      "family": "Giammusso"
    },
    {
      "given": "Antonio",
      "family": "Muci"
    },
    {
      "given": "Matteo",
      "family": "Nardelli"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2207.06870",
  "DOI": "10.48550/arxiv.2207.06870"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2207.06870`, arXiv `2207.06870`, OpenAlex `W4285596389`). Inspected abstract and bibliographic scope (720 characters of registry abstract text; `7` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1183374` bytes, SHA-256 `d867a7e3144f7d339c573555ad48ae88f48eaf8b022de6f2b065f2f4d65dd67f`) and full registry metadata snapshot (SHA-256 `666dce1fc10f1378d384cdc4bc6586191fd6503e2de2e2eb8fd8bd5eaa6c9a8d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
