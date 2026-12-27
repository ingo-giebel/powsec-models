---
title: "The Security Reference Architecture for Blockchains: Toward a Standardized Model for Studying Vulnerabilities, Threats, and Defenses"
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
reference_key: "homoliak-2020-security-reference-toward"
---
# The Security Reference Architecture for Blockchains: Toward a Standardized Model for Studying Vulnerabilities, Threats, and Defenses

This record registers and evaluates *The Security Reference Architecture for Blockchains: Toward a Standardized Model for Studying Vulnerabilities, Threats, and Defenses* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Homoliak, I., Venugopalan, S., Reijsbergen, D., Hum, Q., Schumi, R., & Szałachowski, P. (2020). *The Security Reference Architecture for Blockchains: Toward a Standardized Model for Studying Vulnerabilities, Threats, and Defenses*. IEEE Communications Surveys & Tutorials. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/comst.2020.3033665).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "homoliak-2020-security-reference-toward",
  "type": "article-journal",
  "title": "The Security Reference Architecture for Blockchains: Toward a Standardized Model for Studying Vulnerabilities, Threats, and Defenses",
  "author": [
    {
      "given": "Ivan",
      "family": "Homoliak"
    },
    {
      "given": "Sarad",
      "family": "Venugopalan"
    },
    {
      "given": "Dani\u00ebl",
      "family": "Reijsbergen"
    },
    {
      "given": "Qingze",
      "family": "Hum"
    },
    {
      "given": "Richard",
      "family": "Schumi"
    },
    {
      "given": "Pawe\u0142",
      "family": "Sza\u0142achowski"
    }
  ],
  "container-title": "IEEE Communications Surveys & Tutorials",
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
  "URL": "https://doi.org/10.1109/comst.2020.3033665",
  "DOI": "10.1109/comst.2020.3033665"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/comst.2020.3033665`, arXiv `1910.09775`, OpenAlex `W2981495462`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `171` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `6218308` bytes, SHA-256 `c4d96636347d798f1e7e9525d1c5db1a6029d2483d4f5e26301e7689cbe73a82`) and full registry metadata snapshot (SHA-256 `7371acda225f6df5f64422c57c7723c591e1eaae3365a9162dddfba3103ef234`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
