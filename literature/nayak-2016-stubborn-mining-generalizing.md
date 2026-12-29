---
title: "Stubborn Mining: Generalizing Selfish Mining and Combining with an Eclipse Attack"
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
reference_key: "nayak-2016-stubborn-mining-generalizing"
---
# Stubborn Mining: Generalizing Selfish Mining and Combining with an Eclipse Attack

This record registers and evaluates *Stubborn Mining: Generalizing Selfish Mining and Combining with an Eclipse Attack* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Nayak, K., Kumar, S., Miller, A. E., & Shi, E. (2016). *Stubborn Mining: Generalizing Selfish Mining and Combining with an Eclipse Attack*. IEEE European Symposium on Security and Privacy. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/eurosp.2016.32).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "nayak-2016-stubborn-mining-generalizing",
  "type": "paper-conference",
  "title": "Stubborn Mining: Generalizing Selfish Mining and Combining with an Eclipse Attack",
  "author": [
    {
      "given": "Kartik",
      "family": "Nayak"
    },
    {
      "given": "Srijan",
      "family": "Kumar"
    },
    {
      "given": "Andrew E.",
      "family": "Miller"
    },
    {
      "given": "Elaine",
      "family": "Shi"
    }
  ],
  "container-title": "IEEE European Symposium on Security and Privacy",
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
  "URL": "https://doi.org/10.1109/eurosp.2016.32",
  "DOI": "10.1109/eurosp.2016.32"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/eurosp.2016.32`, OpenAlex `W2295506186`). Inspected abstract and bibliographic scope (737 characters of registry abstract text; `582` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `1b14d5c4b4c253c8faf8ee11ca7bbdd14c6c24fb77c98c588e96ccfdb0e46847`) are staged outside version control under gitignored `literature/downloads/metadata/nayak-2016-stubborn-mining-generalizing.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Nayak et al. (2016) stubborn mining strategies generalized with network-layer eclipse attacks. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
