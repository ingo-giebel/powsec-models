---
title: "Incentivizing Blockchain Forks via Whale Transactions"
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
reference_key: "liao-2017-incentivizing-blockchain-forks"
---
# Incentivizing Blockchain Forks via Whale Transactions

This record registers and evaluates *Incentivizing Blockchain Forks via Whale Transactions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liao, K., & Katz, J. I. (2017). *Incentivizing Blockchain Forks via Whale Transactions*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-319-70278-0_17).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liao-2017-incentivizing-blockchain-forks",
  "type": "paper-conference",
  "title": "Incentivizing Blockchain Forks via Whale Transactions",
  "author": [
    {
      "given": "Kevin",
      "family": "Liao"
    },
    {
      "given": "Jonathan I.",
      "family": "Katz"
    }
  ],
  "container-title": "Lecture notes in computer science",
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
  "URL": "https://doi.org/10.1007/978-3-319-70278-0_17",
  "DOI": "10.1007/978-3-319-70278-0_17"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-319-70278-0_17`, OpenAlex `W2770587351`). Inspected registry bibliographic record, venue classification, and citation metadata (`128` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a0fc9559c27ce2f8ba2bb4589d86e2c4ca75cfe2680fa13f62a58496fb2fbd97`) are staged outside version control under gitignored `literature/downloads/metadata/liao-2017-incentivizing-blockchain-forks.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Liao & Katz FC'17 whale-transaction fee bribery inducing history-revision forks. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
