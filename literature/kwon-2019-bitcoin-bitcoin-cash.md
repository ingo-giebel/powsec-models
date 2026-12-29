---
title: "Bitcoin vs. Bitcoin Cash: Coexistence or Downfall of Bitcoin Cash?"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "kwon-2019-bitcoin-bitcoin-cash"
---
# Bitcoin vs. Bitcoin Cash: Coexistence or Downfall of Bitcoin Cash?

This record registers and evaluates *Bitcoin vs. Bitcoin Cash: Coexistence or Downfall of Bitcoin Cash?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kwon, Y., Kim, H., Shin, J., & Kim, Y. (2019). *Bitcoin vs. Bitcoin Cash: Coexistence or Downfall of Bitcoin Cash?*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp.2019.00075).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kwon-2019-bitcoin-bitcoin-cash",
  "type": "paper-conference",
  "title": "Bitcoin vs. Bitcoin Cash: Coexistence or Downfall of Bitcoin Cash?",
  "author": [
    {
      "given": "Yujin",
      "family": "Kwon"
    },
    {
      "given": "Hyoungshick",
      "family": "Kim"
    },
    {
      "given": "Jinwoo",
      "family": "Shin"
    },
    {
      "given": "Yongdae",
      "family": "Kim"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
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
  "URL": "https://doi.org/10.1109/sp.2019.00075",
  "DOI": "10.1109/sp.2019.00075"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp.2019.00075`, arXiv `1902.11064`, OpenAlex `W2973945032`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `88` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `714513` bytes, SHA-256 `ae7fb03ed091f15684b7c6c6964476a2d032a7d9cd2b26b2ace175a54e1935ea`) and full registry metadata snapshot (SHA-256 `d573ceb854f04497b945b828297715fedec78577f6f1a05faf31585fc0cccbb4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Kwon-Kim-Shin-Kim S&P'19 fickle mining and oscillatory DAA dynamics across competing BTC/BCH chains. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
