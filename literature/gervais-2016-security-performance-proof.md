---
title: "On the Security and Performance of Proof of Work Blockchains"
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
reference_key: "gervais-2016-security-performance-proof"
---
# On the Security and Performance of Proof of Work Blockchains

This record registers and evaluates *On the Security and Performance of Proof of Work Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gervais, A., Karame, G., Wüst, K., Glykantzis, V., Ritzdorf, H., & Čapkun, S. (2016). *On the Security and Performance of Proof of Work Blockchains*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/2976749.2978341).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gervais-2016-security-performance-proof",
  "type": "paper-conference",
  "title": "On the Security and Performance of Proof of Work Blockchains",
  "author": [
    {
      "given": "Arthur",
      "family": "Gervais"
    },
    {
      "given": "Ghassan",
      "family": "Karame"
    },
    {
      "given": "Karl",
      "family": "W\u00fcst"
    },
    {
      "given": "Vasileios",
      "family": "Glykantzis"
    },
    {
      "given": "Hubert",
      "family": "Ritzdorf"
    },
    {
      "given": "Sr\u0111jan",
      "family": "\u010capkun"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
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
  "URL": "https://doi.org/10.1145/2976749.2978341",
  "DOI": "10.1145/2976749.2978341"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/2976749.2978341`, OpenAlex `W2536325433`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2133` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `92683` bytes, SHA-256 `56ab5d9280a77c9409d8a6e08e1dfe5bf539d9b7428a16c8171f584c03f5dbbf`, ETH Zurich Doctoral Dissertation `Diss. ETH No. 24057` official abstract and summary deposit, pp. i–vi) and full registry metadata snapshot (SHA-256 `55a135915f5aedc103b663660470ef69d73a6a5fec788d30c6beae8deb8c5d7e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Gervais et al. (2016) Markov quantitative framework for PoW block interval, propagation, and security. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
