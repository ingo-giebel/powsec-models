---
title: "Bitcoin's underlying incentives"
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
reference_key: "sompolinsky-2018-bitcoin-underlying"
---
# Bitcoin's underlying incentives

This record registers and evaluates *Bitcoin's underlying incentives* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sompolinsky, Y., & Zohar, A. (2018). *Bitcoin's underlying incentives*. Communications of the ACM. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3152481).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sompolinsky-2018-bitcoin-underlying",
  "type": "article-journal",
  "title": "Bitcoin's underlying incentives",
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
  "container-title": "Communications of the ACM",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1145/3152481",
  "DOI": "10.1145/3152481"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3152481`, OpenAlex `W2775988488`). Inspected abstract and bibliographic scope (60 characters of registry abstract text; `50` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `9d702d05eadd3a8bf521ef8db074ad9a91475f2f189a05fdf696825adafac7e7`) are staged outside version control under gitignored `literature/downloads/metadata/sompolinsky-2018-bitcoin-underlying.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Sompolinsky & Zohar CACM'18 Bitcoin's underlying incentive compatibility limits. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
