---
title: "Blockchain System Defensive Overview for Double-Spend and Selfish Mining Attacks: A Systematic Approach"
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
reference_key: "nicolas-2020-blockchain-system-defensive"
---
# Blockchain System Defensive Overview for Double-Spend and Selfish Mining Attacks: A Systematic Approach

This record registers and evaluates *Blockchain System Defensive Overview for Double-Spend and Selfish Mining Attacks: A Systematic Approach* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Nicolas, K., Wang, Y., Giakos, G. C., Wei, B., & Shen, H. (2020). *Blockchain System Defensive Overview for Double-Spend and Selfish Mining Attacks: A Systematic Approach*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2020.3047365).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "nicolas-2020-blockchain-system-defensive",
  "type": "article-journal",
  "title": "Blockchain System Defensive Overview for Double-Spend and Selfish Mining Attacks: A Systematic Approach",
  "author": [
    {
      "given": "Kervins",
      "family": "Nicolas"
    },
    {
      "given": "Yi",
      "family": "Wang"
    },
    {
      "given": "George C.",
      "family": "Giakos"
    },
    {
      "given": "Bingyang",
      "family": "Wei"
    },
    {
      "given": "Hongda",
      "family": "Shen"
    }
  ],
  "container-title": "IEEE Access",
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
  "URL": "https://doi.org/10.1109/access.2020.3047365",
  "DOI": "10.1109/access.2020.3047365"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2020.3047365`, OpenAlex `W3113673319`). Inspected abstract and bibliographic scope (1120 characters of registry abstract text; `78` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2418479` bytes, SHA-256 `557d247ba77d92b979c3ccdc5a16449bd9fbc360d91e88bb68921a967e383e36`) and full registry metadata snapshot (SHA-256 `d8fb5b9d5e57f15ee2da2a84440198d475969625461f8777d80f363ec09aaebb`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
