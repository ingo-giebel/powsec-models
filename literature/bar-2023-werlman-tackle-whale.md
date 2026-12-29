---
title: "WeRLman: To Tackle Whale (Transactions), Go Deep (RL)"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bar-2023-werlman-tackle-whale"
---
# WeRLman: To Tackle Whale (Transactions), Go Deep (RL)

This record registers and evaluates *WeRLman: To Tackle Whale (Transactions), Go Deep (RL)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bar-Zur, R., Abu-Hanna, A., Eyal, I., & Tamar, A. (2023). *WeRLman: To Tackle Whale (Transactions), Go Deep (RL)*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp46215.2023.10179444).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bar-2023-werlman-tackle-whale",
  "type": "paper-conference",
  "title": "WeRLman: To Tackle Whale (Transactions), Go Deep (RL)",
  "author": [
    {
      "given": "Roi",
      "family": "Bar-Zur"
    },
    {
      "given": "Ameer",
      "family": "Abu-Hanna"
    },
    {
      "given": "Ittay",
      "family": "Eyal"
    },
    {
      "given": "Aviv",
      "family": "Tamar"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1109/sp46215.2023.10179444",
  "DOI": "10.1109/sp46215.2023.10179444"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp46215.2023.10179444`, OpenAlex `W4384948671`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `15` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `b9e2357bc51a0b4ae8204c498cb6a195b5c9f3a7357f8ded3a1e84fbd1ee4374`) are staged outside version control under gitignored `literature/downloads/metadata/bar-2023-werlman-tackle-whale.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Bar-Zur et al. S&P'23 WeRLman whale-transaction fee-sniping threshold optimization. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
