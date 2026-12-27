---
title: "Linearly Weighted Moving Average (LWMA) Difficulty Algorithms and Timestamp Manipulation Corpus"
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
reference_key: "zawy12-2018-lwma-difficulty-algorithms"
---
# Linearly Weighted Moving Average (LWMA) Difficulty Algorithms and Timestamp Manipulation Corpus

This record registers and evaluates *Linearly Weighted Moving Average (LWMA) Difficulty Algorithms and Timestamp Manipulation Corpus* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

zawy12 (2018). *Linearly Weighted Moving Average (LWMA) Difficulty Algorithms and Timestamp Manipulation Corpus*. zawy12/difficulty-algorithms Practitioner Research Corpus. Retrieved December 7, 2026, from [primary source](https://github.com/zawy12/difficulty-algorithms).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zawy12-2018-lwma-difficulty-algorithms",
  "type": "report",
  "title": "Linearly Weighted Moving Average (LWMA) Difficulty Algorithms and Timestamp Manipulation Corpus",
  "author": [
    {
      "literal": "zawy12"
    }
  ],
  "container-title": "zawy12/difficulty-algorithms Practitioner Research Corpus",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://github.com/zawy12/difficulty-algorithms"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Practitioner Corpus` (canonical URL `https://github.com/zawy12/difficulty-algorithms`). Inspected bibliographic registry record and project screening scope (no verbatim registry abstract returned by Practitioner Corpus; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). Authoritative bibliographic metadata provenance (SHA-256 `ee24837aaacaab874f883d6e6ba69a470726a65c63b128ebef4e4fdce59261e1`) is staged outside version control under gitignored `literature/downloads/metadata/zawy12-2018-lwma-difficulty-algorithms.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `14/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Practitioner corpus analyzing Linearly Weighted Moving Average (LWMA) retarget stability, solvetime clamping, and strategic timestamp-manipulation attacks across PoW cryptocurrencies. Source-specific methodological boundary: Practitioner specification corpus of Linearly Weighted Moving Average (LWMA) per-block difficulty filters and timestamp-exploit countermeasures; serves solely as an alternative-DAA design reference outside Bitcoin consensus.
