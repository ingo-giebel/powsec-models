---
title: "Majority is not enough: bitcoin mining is vulnerable"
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
reference_key: "eyal-2018-majority-not-enough"
---
# Majority is not enough: bitcoin mining is vulnerable

This record registers and evaluates *Majority is not enough: bitcoin mining is vulnerable* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Eyal, I., & Sirer, E. G. (2018). *Majority is not enough: bitcoin mining is vulnerable*. Communications of the ACM. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3212998).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "eyal-2018-majority-not-enough",
  "type": "article-journal",
  "title": "Majority is not enough: bitcoin mining is vulnerable",
  "author": [
    {
      "given": "Ittay",
      "family": "Eyal"
    },
    {
      "given": "Emin G\u00fcn",
      "family": "Sirer"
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
  "URL": "https://doi.org/10.1145/3212998",
  "DOI": "10.1145/3212998"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3212998`, OpenAlex `W2103863878`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1021` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `44367699c0549d4b74bf369ef0077ed14384b707196f73d14bb21c7a88d3203e`) are staged outside version control under gitignored `literature/downloads/metadata/eyal-2018-majority-not-enough.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Eyal & Sirer (Communications of the ACM 2018, DOI 10.1145/3212998; original conference publication at Financial Cryptography 2014, DOI 10.1007/978-3-662-45472-5-28; arXiv:1311.0243): foundational selfish-mining block-withholding threshold showing sub-50% revenue amplification as a function of network propagation gamma. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
