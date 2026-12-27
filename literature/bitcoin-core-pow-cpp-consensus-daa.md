---
title: "Bitcoin Core Consensus Difficulty Adjustment Implementation (src/pow.cpp)"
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
reference_key: "bitcoin-core-pow-cpp-consensus-daa"
---
# Bitcoin Core Consensus Difficulty Adjustment Implementation (src/pow.cpp)

This record registers and evaluates *Bitcoin Core Consensus Difficulty Adjustment Implementation (src/pow.cpp)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bitcoin Core Developers (2024). *Bitcoin Core Consensus Difficulty Adjustment Implementation (src/pow.cpp)*. Bitcoin Core Reference Implementation (v28.0). Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/bitcoin/bitcoin/v28.0/src/pow.cpp).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bitcoin-core-pow-cpp-consensus-daa",
  "type": "standard",
  "title": "Bitcoin Core Consensus Difficulty Adjustment Implementation (src/pow.cpp)",
  "author": [
    {
      "literal": "Bitcoin Core Developers"
    }
  ],
  "container-title": "Bitcoin Core Reference Implementation (v28.0)",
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
  "URL": "https://raw.githubusercontent.com/bitcoin/bitcoin/v28.0/src/pow.cpp"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/bitcoin/bitcoin/v28.0/src/pow.cpp`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Protocol Specification; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `5935` bytes, SHA-256 `0431aede1a788821e9f67660b2928ed8408b5098d1300ef2a5c3204bcc0be7a8`) and full registry metadata snapshot (SHA-256 `7d2f1a1e63503d4ad92f38ec2623bc1826fda92952137a1b10491eff9239f373`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `98/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Normative C++ reference implementation of GetNextWorkRequired and CalculateNextWorkRequired: 2015-interval off-by-one span, x4 and /4 retarget clamps, powLimit ceiling, and compact nBits truncation. Source-specific methodological boundary: Authoritative C++ reference consensus implementation of CalculateNextWorkRequired and arith_uint256 SetCompact/GetCompact target arithmetic; defines exact integer consensus retarget transitions given realized header timestamps without modeling endogenous hashpower or price dynamics.
