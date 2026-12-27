---
title: "Decentralized Mining in Centralized Pools"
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
reference_key: "cong-2020-decentralized-mining-centralized"
---
# Decentralized Mining in Centralized Pools

This record registers and evaluates *Decentralized Mining in Centralized Pools* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Cong, L. W., He, Z., & Li, J. (2021). *Decentralized Mining in Centralized Pools*. The Review of Financial Studies, *34*(3), 1191-1235. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rfs/hhaa040).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "cong-2020-decentralized-mining-centralized",
  "type": "article-journal",
  "title": "Decentralized Mining in Centralized Pools",
  "author": [
    {
      "given": "Lin William",
      "family": "Cong"
    },
    {
      "given": "Zhiguo",
      "family": "He"
    },
    {
      "given": "Jiasun",
      "family": "Li"
    }
  ],
  "container-title": "The Review of Financial Studies",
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
  "URL": "https://doi.org/10.1093/rfs/hhaa040",
  "DOI": "10.1093/rfs/hhaa040",
  "volume": "34",
  "issue": "3",
  "page": "1191-1235"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rfs/hhaa040`, OpenAlex `W3125698360`). Inspected abstract and bibliographic scope (777 characters of registry abstract text; `394` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `2c583b7e004770af781d7b4b8b814e462df7b225885c09a4ae6b4bec4ec990d4`) are staged outside version control under gitignored `literature/downloads/metadata/cong-2020-decentralized-mining-centralized.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Cong, He, & Li (2021, RFS) equilibrium risk-sharing and fee-setting dynamics of decentralized miners in centralized pools (distinct from ASIC hardware capex concentration). Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
