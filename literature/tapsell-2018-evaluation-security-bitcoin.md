---
title: "An Evaluation of the Security of the Bitcoin Peer-To-Peer Network"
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
reference_key: "tapsell-2018-evaluation-security-bitcoin"
---
# An Evaluation of the Security of the Bitcoin Peer-To-Peer Network

This record registers and evaluates *An Evaluation of the Security of the Bitcoin Peer-To-Peer Network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tapsell, J., Akram, R. N., & Markantonakis, K. (2018). *An Evaluation of the Security of the Bitcoin Peer-To-Peer Network*. IEEE International Conference on Internet of Things (iThings) and IEEE Green Computing and Communications (GreenCom) and IEEE Cyber, Physical and Social Computing (CPSCom) and IEEE Smart Data (SmartData). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/cybermatics_2018.2018.00195).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tapsell-2018-evaluation-security-bitcoin",
  "type": "paper-conference",
  "title": "An Evaluation of the Security of the Bitcoin Peer-To-Peer Network",
  "author": [
    {
      "given": "James",
      "family": "Tapsell"
    },
    {
      "given": "Raja Naeem",
      "family": "Akram"
    },
    {
      "given": "Konstantinos",
      "family": "Markantonakis"
    }
  ],
  "container-title": "IEEE International Conference on Internet of Things (iThings) and IEEE Green Computing and Communications (GreenCom) and IEEE Cyber, Physical and Social Computing (CPSCom) and IEEE Smart Data (SmartData)",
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
  "URL": "https://doi.org/10.1109/cybermatics_2018.2018.00195",
  "DOI": "10.1109/cybermatics_2018.2018.00195"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/cybermatics_2018.2018.00195`, arXiv `1805.10259`, OpenAlex `W2804996353`). Inspected abstract and bibliographic scope (894 characters of registry abstract text; `23` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `304949` bytes, SHA-256 `d05dcc88c05d78ac4c3ab15f4facca52071d6286b8cd54ff7f5cad249d23da6f`) and full registry metadata snapshot (SHA-256 `eac42975573aad85807f8799d86e9e4e892e29cbc8446263dfba54ee37ebc509`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
