---
title: "Feather-forks: enforcing a blacklist with sub-50% hash power"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "miller-2013-feather-forks-sub50-blacklist"
---
# Feather-forks: enforcing a blacklist with sub-50% hash power

This record registers and evaluates *Feather-forks: enforcing a blacklist with sub-50% hash power* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Miller, A. (2013). *Feather-forks: enforcing a blacklist with sub-50% hash power*. Bitcoin Forum Technical Analysis (Topic 312668). Retrieved December 7, 2026, from [primary source](https://bitcointalk.org/index.php?topic=312668.0).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "miller-2013-feather-forks-sub50-blacklist",
  "type": "report",
  "title": "Feather-forks: enforcing a blacklist with sub-50% hash power",
  "author": [
    {
      "given": "Andrew",
      "family": "Miller"
    }
  ],
  "container-title": "Bitcoin Forum Technical Analysis (Topic 312668)",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://bitcointalk.org/index.php?topic=312668.0"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Historical Security Disclosure` (canonical URL `https://bitcointalk.org/index.php?topic=312668.0`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Historical Security Disclosure; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/html`, `135930` bytes, SHA-256 `3b23304bb0dd132c0e4098a2c2649e3a13c4aa4045051b929fd8e9b82dae5877`) and full registry metadata snapshot (SHA-256 `fcd292f071c5fd2156171d13744f629fb6b11d77300755dc9e4405f794c437f5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `18/25`, coupled-model relevance `25/25`, citation authority `20/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Foundational sub-majority credible-threat retaliation game showing that a miner with hash share q < 0.5 committing to fork k blocks against blacklisted transactions induces rational pools to censor at cost q^2. Source-specific methodological boundary: Game-theoretic security disclosure of sub-majority retaliatory fork threats (feather-forking with success probability alpha^2); assumes credible public commitment by the attacker while holding spot BTC price and pool operator balance sheets exogenous.
