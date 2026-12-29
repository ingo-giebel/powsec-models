---
title: "A Stealthier Partitioning Attack against Bitcoin Peer-to-Peer Network"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "tran-2020-stealthier-partitioning-attack"
---
# A Stealthier Partitioning Attack against Bitcoin Peer-to-Peer Network

This record registers and evaluates *A Stealthier Partitioning Attack against Bitcoin Peer-to-Peer Network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tran, M., Choi, I., Moon, G. J., Vu, A. V., & Kang, M. S. (2020). *A Stealthier Partitioning Attack against Bitcoin Peer-to-Peer Network*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp40000.2020.00027).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tran-2020-stealthier-partitioning-attack",
  "type": "paper-conference",
  "title": "A Stealthier Partitioning Attack against Bitcoin Peer-to-Peer Network",
  "author": [
    {
      "given": "Muoi",
      "family": "Tran"
    },
    {
      "given": "Inho",
      "family": "Choi"
    },
    {
      "given": "Gi Jun",
      "family": "Moon"
    },
    {
      "given": "Anh V.",
      "family": "Vu"
    },
    {
      "given": "Min Suk",
      "family": "Kang"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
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
  "URL": "https://doi.org/10.1109/sp40000.2020.00027",
  "DOI": "10.1109/sp40000.2020.00027"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp40000.2020.00027`, OpenAlex `W2963264601`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `169` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `878402` bytes, SHA-256 `08e87d1651fc81519817a5ac0e2d3e92e45dca5e0552ce5e0552b977936c2736`) and full registry metadata snapshot (SHA-256 `eb5a3d786a1fec014b7df41d9f62d95e00625252a437531cc6485444ec1944b4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `98/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Tran et al. S&P'20 Erebus stealthier network-partition attack against Bitcoin peers. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
