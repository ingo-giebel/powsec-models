---
title: "A Survey on Blockchain: A Game Theoretical Perspective"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "liu-2019-survey-blockchain-game"
---
# A Survey on Blockchain: A Game Theoretical Perspective

This record registers and evaluates *A Survey on Blockchain: A Game Theoretical Perspective* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liu, Z., Luong, N. C., Wang, W., Niyato, D. T., Wang, P., Liang, Y., & Kim, D. I. (2019). *A Survey on Blockchain: A Game Theoretical Perspective*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2019.2909924).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liu-2019-survey-blockchain-game",
  "type": "article-journal",
  "title": "A Survey on Blockchain: A Game Theoretical Perspective",
  "author": [
    {
      "given": "Ziyao",
      "family": "Liu"
    },
    {
      "given": "Nguyen Cong",
      "family": "Luong"
    },
    {
      "given": "Wenbo",
      "family": "Wang"
    },
    {
      "given": "Dusit Tao",
      "family": "Niyato"
    },
    {
      "given": "Ping",
      "family": "Wang"
    },
    {
      "given": "Ying\u2010Chang",
      "family": "Liang"
    },
    {
      "given": "Dong In",
      "family": "Kim"
    }
  ],
  "container-title": "IEEE Access",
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
  "URL": "https://doi.org/10.1109/access.2019.2909924",
  "DOI": "10.1109/access.2019.2909924"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2019.2909924`, OpenAlex `W2941588664`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `209` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `12684942` bytes, SHA-256 `e94fe7699db13fd36b5d3d292adcac6f2b33f4374839bfda88c28481eb3e1717`) and full registry metadata snapshot (SHA-256 `0cf61f4162b9eeaa854ab9caf5194d2f09438958b1a526b562171432673f150a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
