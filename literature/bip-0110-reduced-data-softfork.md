---
title: "BIP 110: Reduced Data Temporary Softfork"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bip-0110-reduced-data-softfork"
---
# BIP 110: Reduced Data Temporary Softfork

This record registers and evaluates *BIP 110: Reduced Data Temporary Softfork* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ohm, D. (2025). *BIP 110: Reduced Data Temporary Softfork*. Bitcoin Improvement Proposals Repository (Status: Closed 2026-08-10). Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/bitcoin/bips/master/bip-0110.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0110-reduced-data-softfork",
  "type": "standard",
  "title": "BIP 110: Reduced Data Temporary Softfork",
  "author": [
    {
      "given": "Dathon",
      "family": "Ohm"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals Repository (Status: Closed 2026-08-10)",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://raw.githubusercontent.com/bitcoin/bips/master/bip-0110.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/bitcoin/bips/master/bip-0110.mediawiki`). Inspected abstract and bibliographic scope (297 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `31589` bytes, SHA-256 `66f12366569ceae99f66b6be5c735f9b1ea67063ef8658f97a30ca705b5342a5`) and full registry metadata snapshot (SHA-256 `debb957f6e8d1f5d94f9d394b3557d5671cdc54e9abe375b5a20a369654ce87f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Modified BIP-9 temporary soft-fork specification (bit 4, starttime 1764547200, timeout NO_TIMEOUT making FAILED unreachable, 1109/2016 = 55.0099% optional lock-in threshold governing STARTED epochs 460-476, mandatory bit-4 block-validity signaling across heights 961632-963647 in epoch 477 where 0/2016 mainnet signaling invalidated the mainnet chain under BIP-110 rules, unconditional LOCKED_IN no later than height 963648 in epoch 478 on a BIP-110-valid branch, max_activation_height 965664, active_duration 52416 blocks, EXPIRED at 1018080, GBT token reduced_data); marked Status: Closed in bitcoin/bips on 2026-08-10, providing the exact deployment state machine for Engine 3 and the M1/M3 empirical dataset. Source-specific methodological boundary: Normative modified-BIP-9 temporary soft-fork specification with NO_TIMEOUT (unreachable FAILED), optional 1109/2016 lock-in across STARTED windows, and mandatory bit-4 block validity across heights 961632-963647; defines the deterministic validity fork point rather than endogenous pool adoption incentives.
