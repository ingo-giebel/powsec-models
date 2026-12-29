---
title: "MAD-HTLC: Because HTLC is Crazy-Cheap to Attack"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "tsabary-2021-mad-htlc-because"
---
# MAD-HTLC: Because HTLC is Crazy-Cheap to Attack

This record registers and evaluates *MAD-HTLC: Because HTLC is Crazy-Cheap to Attack* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tsabary, I., Yechieli, M., Manuskin, A., & Eyal, I. (2021). *MAD-HTLC: Because HTLC is Crazy-Cheap to Attack*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp40001.2021.00080).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tsabary-2021-mad-htlc-because",
  "type": "paper-conference",
  "title": "MAD-HTLC: Because HTLC is Crazy-Cheap to Attack",
  "author": [
    {
      "given": "Itay",
      "family": "Tsabary"
    },
    {
      "given": "Matan",
      "family": "Yechieli"
    },
    {
      "given": "Alex",
      "family": "Manuskin"
    },
    {
      "given": "Ittay",
      "family": "Eyal"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1109/sp40001.2021.00080",
  "DOI": "10.1109/sp40001.2021.00080"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp40001.2021.00080`, arXiv `2006.12031`, OpenAlex `W3036974636`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `121` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `753064` bytes, SHA-256 `64472044f748978266df3763c3c46537ca27c5f3fd7377556cc560e889e19be3`) and full registry metadata snapshot (SHA-256 `c3cd416ea15dcb2028640471c3f8f43a719b22f215fe66e554a6edc5d7c98ea7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `98/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Tsabary et al. S&P'21 MAD-HTLC miner-extractable bribery in Layer-2 settlement. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
