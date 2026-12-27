---
title: "The Blockchain Folk Theorem"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "biais-2019-blockchain-folk-theorem"
---
# The Blockchain Folk Theorem

This record registers and evaluates *The Blockchain Folk Theorem* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Biais, B., Bisière, C., Bouvard, M., & Casamatta, C. (2019). *The Blockchain Folk Theorem*. Review of Financial Studies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rfs/hhy095).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "biais-2019-blockchain-folk-theorem",
  "type": "article-journal",
  "title": "The Blockchain Folk Theorem",
  "author": [
    {
      "given": "Bruno",
      "family": "Biais"
    },
    {
      "given": "Christophe",
      "family": "Bisi\u00e8re"
    },
    {
      "given": "Matthieu",
      "family": "Bouvard"
    },
    {
      "given": "Catherine",
      "family": "Casamatta"
    }
  ],
  "container-title": "Review of Financial Studies",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1093/rfs/hhy095",
  "DOI": "10.1093/rfs/hhy095"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rfs/hhy095`, OpenAlex `W2626692761`). Inspected abstract and bibliographic scope (785 characters of registry abstract text; `644` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0b84236d8be9e719d0131b6d53a3336867e958303fa658d312d306eaec438680`) are staged outside version control under gitignored `literature/downloads/metadata/biais-2019-blockchain-folk-theorem.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Biais et al. (2019) RFS Blockchain Folk Theorem characterizing fork equilibria and coordination. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
