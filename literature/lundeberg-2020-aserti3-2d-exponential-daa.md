---
title: "ASERT ('aserti3-2d') Exponentially Weighted Difficulty Adjustment Algorithm Specification"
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
reference_key: "lundeberg-2020-aserti3-2d-exponential-daa"
---
# ASERT ('aserti3-2d') Exponentially Weighted Difficulty Adjustment Algorithm Specification

This record registers and evaluates *ASERT ('aserti3-2d') Exponentially Weighted Difficulty Adjustment Algorithm Specification* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lundeberg, M. B., & Toomim, J. (2020). *ASERT ('aserti3-2d') Exponentially Weighted Difficulty Adjustment Algorithm Specification*. Bitcoin Cash Protocol Specification (2020-11-15-asert.md). Retrieved December 7, 2026, from [primary source](https://github.com/bitcoincashorg/bitcoincash.org/blob/master/spec/2020-11-15-asert.md).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lundeberg-2020-aserti3-2d-exponential-daa",
  "type": "standard",
  "title": "ASERT ('aserti3-2d') Exponentially Weighted Difficulty Adjustment Algorithm Specification",
  "author": [
    {
      "given": "Mark B.",
      "family": "Lundeberg"
    },
    {
      "given": "Jonathan",
      "family": "Toomim"
    }
  ],
  "container-title": "Bitcoin Cash Protocol Specification (2020-11-15-asert.md)",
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
  "URL": "https://github.com/bitcoincashorg/bitcoincash.org/blob/master/spec/2020-11-15-asert.md"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://github.com/bitcoincashorg/bitcoincash.org/blob/master/spec/2020-11-15-asert.md`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Protocol Specification; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `19425` bytes, SHA-256 `f8a62ac73b377b52409489f32b1e7c7f11a56c790a253ad84261b6c0487c064f`) and full registry metadata snapshot (SHA-256 `87d433dbe60d985aaa9ec073f8f7835d0651beb7eaff6b05d0f89e8731af9a8b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `22/25`, citation authority `18/25`, openness and reproducibility `21/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Per-block integer fixed-point exponential DAA comparator ('aserti3-2d') eliminating epoch-boundary retarget lag and coin-hopping oscillations; benchmark counterfactual against Bitcoin's discrete 2016-block DAA. Source-specific methodological boundary: Normative fixed-point integer specification of the ASERT (aserti3-2d) per-block exponential difficulty adjustment algorithm deployed on Bitcoin Cash; serves strictly as a continuous-response counterfactual comparator against Bitcoin's discrete 2016-block pow.cpp DAA.
