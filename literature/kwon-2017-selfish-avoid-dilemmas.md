---
title: "Be Selfish and Avoid Dilemmas: Fork After Withholding (FAW) Attacks on Bitcoin"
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
reference_key: "kwon-2017-selfish-avoid-dilemmas"
---
# Be Selfish and Avoid Dilemmas: Fork After Withholding (FAW) Attacks on Bitcoin

This record registers and evaluates *Be Selfish and Avoid Dilemmas: Fork After Withholding (FAW) Attacks on Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kwon, Y., Kim, D., Son, Y., Vasserman, E., & Kim, Y. (2017). *Be Selfish and Avoid Dilemmas: Fork After Withholding (FAW) Attacks on Bitcoin*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1708.09790), DOI [10.1145/3133956.3134019](https://doi.org/10.1145/3133956.3134019).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kwon-2017-selfish-avoid-dilemmas",
  "type": "paper-conference",
  "title": "Be Selfish and Avoid Dilemmas: Fork After Withholding (FAW) Attacks on Bitcoin",
  "author": [
    {
      "given": "Yujin",
      "family": "Kwon"
    },
    {
      "given": "Dohyun",
      "family": "Kim"
    },
    {
      "given": "Yunmok",
      "family": "Son"
    },
    {
      "given": "Eugene",
      "family": "Vasserman"
    },
    {
      "given": "Yongdae",
      "family": "Kim"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
  "publisher": "Association for Computing Machinery",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://arxiv.org/abs/1708.09790",
  "DOI": "10.1145/3133956.3134019"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.1145/3133956.3134019`, arXiv `1708.09790`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `291` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `2128235` bytes, SHA-256 `b5bfd85110f9d704e2a8dc33b5a5fb37abe9acb486b8847824f7af0b58893b3f`) and full registry metadata snapshot (SHA-256 `d3aa4e1697333ce6034217454d7a1b34352db6013ddb16c41f6c5ceb683e706a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Kwon et al. CCS'17 fork-after-withholding (FAW) cross-pool infiltration equilibrium. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
