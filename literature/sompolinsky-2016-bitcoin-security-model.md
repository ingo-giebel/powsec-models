---
title: "Bitcoin's Security Model Revisited"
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
reference_key: "sompolinsky-2016-bitcoin-security-model"
---
# Bitcoin's Security Model Revisited

This record registers and evaluates *Bitcoin's Security Model Revisited* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sompolinsky, Y., & Zohar, A. (2016). *Bitcoin's Security Model Revisited*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1605.09193).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sompolinsky-2016-bitcoin-security-model",
  "type": "report",
  "title": "Bitcoin's Security Model Revisited",
  "author": [
    {
      "given": "Yonatan",
      "family": "Sompolinsky"
    },
    {
      "given": "Aviv",
      "family": "Zohar"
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
  "URL": "https://doi.org/10.48550/arxiv.1605.09193",
  "DOI": "10.48550/arxiv.1605.09193"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1605.09193`, arXiv `1605.09193`, OpenAlex `W2413522668`). Inspected abstract and bibliographic scope (1183 characters of registry abstract text; `93` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `364506` bytes, SHA-256 `db839b2deff249b7ba9a8b4ebd192c35a6394907a0fc54bfb7be864f25213c4e`) and full registry metadata snapshot (SHA-256 `7491ec4a5a5b48d05ca5b0436bb96acecd80f6f1df2cdcc4a7e6a0a5ccc8ea9a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
