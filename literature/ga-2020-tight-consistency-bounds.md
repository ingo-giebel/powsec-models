---
title: "Tight Consistency Bounds for Bitcoin"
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
reference_key: "ga-2020-tight-consistency-bounds"
---
# Tight Consistency Bounds for Bitcoin

This record registers and evaluates *Tight Consistency Bounds for Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gaži, P., Kiayias, A., & Russell, A. C. (2020). *Tight Consistency Bounds for Bitcoin*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3372297.3423365).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ga-2020-tight-consistency-bounds",
  "type": "paper-conference",
  "title": "Tight Consistency Bounds for Bitcoin",
  "author": [
    {
      "given": "Peter",
      "family": "Ga\u017ei"
    },
    {
      "given": "Aggelos",
      "family": "Kiayias"
    },
    {
      "given": "Alexander C.",
      "family": "Russell"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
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
  "URL": "https://doi.org/10.1145/3372297.3423365",
  "DOI": "10.1145/3372297.3423365"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3372297.3423365`, OpenAlex `W3037168233`). Inspected abstract and bibliographic scope (834 characters of registry abstract text; `88` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f7956b3adbf5c00b18b3312f5dce0ed7e5931d791a51af5b2b44d0798b4bef79`) are staged outside version control under gitignored `literature/downloads/metadata/ga-2020-tight-consistency-bounds.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Gazi-Kiayias-Russell CCS'20 tight consistency bounds under bounded network delay. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
