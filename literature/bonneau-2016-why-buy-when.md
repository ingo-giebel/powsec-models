---
title: "Why Buy When You Can Rent?"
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
reference_key: "bonneau-2016-why-buy-when"
---
# Why Buy When You Can Rent?

This record registers and evaluates *Why Buy When You Can Rent?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bonneau, J. (2016). *Why Buy When You Can Rent?*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-662-53357-4_2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bonneau-2016-why-buy-when",
  "type": "paper-conference",
  "title": "Why Buy When You Can Rent?",
  "author": [
    {
      "given": "Joseph",
      "family": "Bonneau"
    }
  ],
  "container-title": "Lecture notes in computer science",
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
  "URL": "https://doi.org/10.1007/978-3-662-53357-4_2",
  "DOI": "10.1007/978-3-662-53357-4_2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-662-53357-4_2`, OpenAlex `W2508339054`). Inspected registry bibliographic record, venue classification, and citation metadata (`149` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0935da6b8fceed7321134f35ec835e6c333e1c47d8874033dadcacaacf012c3a`) are staged outside version control under gitignored `literature/downloads/metadata/bonneau-2016-why-buy-when.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `23/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Bonneau FC'16 bribery and hashpower rental attacks against PoW consensus. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
