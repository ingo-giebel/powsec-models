---
title: "BIP 90: Buried Deployments"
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
reference_key: "bip-0090-buried-deployments"
---
# BIP 90: Buried Deployments

This record registers and evaluates *BIP 90: Buried Deployments* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Daftuar, S. (2016). *BIP 90: Buried Deployments*. Bitcoin Improvement Proposals (bitcoin/bips). Retrieved December 7, 2026, from [primary source](https://github.com/bitcoin/bips/blob/master/bip-0090.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0090-buried-deployments",
  "type": "standard",
  "title": "BIP 90: Buried Deployments",
  "author": [
    {
      "given": "Suhas",
      "family": "Daftuar"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals (bitcoin/bips)",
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
  "URL": "https://github.com/bitcoin/bips/blob/master/bip-0090.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Bitcoin BIPs` (canonical URL `https://github.com/bitcoin/bips/blob/master/bip-0090.mediawiki`). Inspected abstract and bibliographic scope (173 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `6318` bytes, SHA-256 `a281b5b059c6f9286f1ef83f698e38942bd4ad18651404f25da0ad440d9bbc80`) and full registry metadata snapshot (SHA-256 `bbe7d57681d4a8842f2ef0a8692a2b1ded3725f79cd930eb705a1cdb87c7c3e7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Specification replacing historical IsSuperMajority version checks (BIP-34/65/66) with fixed activation heights once consensus finality is buried deeply under cumulative PoW. Source-specific methodological boundary: Normative consensus-simplification specification replacing historical Supermajority version-check logic with fixed activation heights; applies only to buried mainnet soft forks rather than live contentious signaling episodes.
