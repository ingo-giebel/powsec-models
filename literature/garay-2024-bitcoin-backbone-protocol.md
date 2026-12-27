---
title: "The Bitcoin Backbone Protocol: Analysis and Applications"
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
reference_key: "garay-2024-bitcoin-backbone-protocol"
---
# The Bitcoin Backbone Protocol: Analysis and Applications

This record registers and evaluates *The Bitcoin Backbone Protocol: Analysis and Applications* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Garay, J. A., Kiayias, A., & Leonardos, N. (2024). *The Bitcoin Backbone Protocol: Analysis and Applications*. Journal of the ACM. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3653445).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "garay-2024-bitcoin-backbone-protocol",
  "type": "article-journal",
  "title": "The Bitcoin Backbone Protocol: Analysis and Applications",
  "author": [
    {
      "given": "Juan A.",
      "family": "Garay"
    },
    {
      "given": "Aggelos",
      "family": "Kiayias"
    },
    {
      "given": "Nikos",
      "family": "Leonardos"
    }
  ],
  "container-title": "Journal of the ACM",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1145/3653445",
  "DOI": "10.1145/3653445"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3653445`, OpenAlex `W3031066431`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `150` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `52d2e8ea24d07bc9bfb22869491cec471b1c550281448479d4f1a436c68399b0`) are staged outside version control under gitignored `literature/downloads/metadata/garay-2024-bitcoin-backbone-protocol.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Garay, Kiayias, & Leonardos (Journal of the ACM 2024, DOI 10.1145/3653445; original conference proof at EUROCRYPT 2015, DOI 10.1007/978-3-662-46803-6-10): formal common-prefix, chain-quality, and chain-growth security bounds for synchronous Nakamoto consensus. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
