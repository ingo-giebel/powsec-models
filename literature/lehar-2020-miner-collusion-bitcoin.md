---
title: "Miner Collusion and the BitCoin Protocol"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "lehar-2020-miner-collusion-bitcoin"
---
# Miner Collusion and the BitCoin Protocol

This record registers and evaluates *Miner Collusion and the BitCoin Protocol* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lehar, A., & Parlour, C. A. (2020). *Miner Collusion and the BitCoin Protocol*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.3559894).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lehar-2020-miner-collusion-bitcoin",
  "type": "report",
  "title": "Miner Collusion and the BitCoin Protocol",
  "author": [
    {
      "given": "Alfred",
      "family": "Lehar"
    },
    {
      "given": "Christine A.",
      "family": "Parlour"
    }
  ],
  "publisher": "SSRN",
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
  "URL": "https://doi.org/10.2139/ssrn.3559894",
  "DOI": "10.2139/ssrn.3559894"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.3559894`, OpenAlex `W4235325009`). Inspected registry bibliographic record, venue classification, and citation metadata (`41` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3a67c45771d0d7721dd62f3a62a22a71858563e6e83c0babbd6b7f43bee92a27`) are staged outside version control under gitignored `literature/downloads/metadata/lehar-2020-miner-collusion-bitcoin.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Lehar & Parlour (2020) miner collusion, fee extraction, and strategic capacity withholding in the Bitcoin protocol. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
