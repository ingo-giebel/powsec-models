---
title: "A Survey on Ethereum Systems Security: Vulnerabilities, Attacks, and Defenses"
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
reference_key: "chen-2020-survey-ethereum-systems"
---
# A Survey on Ethereum Systems Security: Vulnerabilities, Attacks, and Defenses

This record registers and evaluates *A Survey on Ethereum Systems Security: Vulnerabilities, Attacks, and Defenses* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, H., Pendleton, M., Njilla, L., & Xu, S. (2020). *A Survey on Ethereum Systems Security: Vulnerabilities, Attacks, and Defenses*. ACM Computing Surveys. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3391195).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2020-survey-ethereum-systems",
  "type": "article-journal",
  "title": "A Survey on Ethereum Systems Security: Vulnerabilities, Attacks, and Defenses",
  "author": [
    {
      "given": "Huashan",
      "family": "Chen"
    },
    {
      "given": "Marcus",
      "family": "Pendleton"
    },
    {
      "given": "Laurent",
      "family": "Njilla"
    },
    {
      "given": "Shouhuai",
      "family": "Xu"
    }
  ],
  "container-title": "ACM Computing Surveys",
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
  "URL": "https://doi.org/10.1145/3391195",
  "DOI": "10.1145/3391195"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3391195`, arXiv `1908.04507`, OpenAlex `W3034459010`). Inspected abstract and bibliographic scope (1158 characters of registry abstract text; `759` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `038eed2bf545106177553a7d4823d8633122afa18de4cef1df4fdc0a8c8c6498`) are staged outside version control under gitignored `literature/downloads/metadata/chen-2020-survey-ethereum-systems.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
