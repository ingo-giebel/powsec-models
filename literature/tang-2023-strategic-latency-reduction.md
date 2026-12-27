---
title: "Strategic Latency Reduction in Blockchain Peer-to-Peer Networks"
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
reference_key: "tang-2023-strategic-latency-reduction"
---
# Strategic Latency Reduction in Blockchain Peer-to-Peer Networks

This record registers and evaluates *Strategic Latency Reduction in Blockchain Peer-to-Peer Networks* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tang, W., Kiffer, L., Fanti, G. C., & Juels, A. (2023). *Strategic Latency Reduction in Blockchain Peer-to-Peer Networks*. Proceedings of the ACM on Measurement and Analysis of Computing Systems. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3589976).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tang-2023-strategic-latency-reduction",
  "type": "article-journal",
  "title": "Strategic Latency Reduction in Blockchain Peer-to-Peer Networks",
  "author": [
    {
      "given": "Weizhao",
      "family": "Tang"
    },
    {
      "given": "Lucianna",
      "family": "Kiffer"
    },
    {
      "given": "Giulia C.",
      "family": "Fanti"
    },
    {
      "given": "Ari",
      "family": "Juels"
    }
  ],
  "container-title": "Proceedings of the ACM on Measurement and Analysis of Computing Systems",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1145/3589976",
  "DOI": "10.1145/3589976"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3589976`, arXiv `2205.06837`, OpenAlex `W4376163374`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `45` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f4c980dbcbcc4b2883a6bdf4a317edeedd013af580d82638c0e92bcff8e70573`) are staged outside version control under gitignored `literature/downloads/metadata/tang-2023-strategic-latency-reduction.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
