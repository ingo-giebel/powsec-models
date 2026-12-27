---
title: "ChaCha, a variant of Salsa20"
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
reference_key: "bernstein-2008-chacha-variant-salsa20"
---
# ChaCha, a variant of Salsa20

This record registers and evaluates *ChaCha, a variant of Salsa20* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bernstein, D. J. (2008). *ChaCha, a variant of Salsa20*. Workshop Record of SASC 2008: The State of the Art of Stream Ciphers. Retrieved December 7, 2026, from [primary source](https://cr.yp.to/chacha/chacha-20080128.pdf).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bernstein-2008-chacha-variant-salsa20",
  "type": "report",
  "title": "ChaCha, a variant of Salsa20",
  "author": [
    {
      "given": "Daniel J.",
      "family": "Bernstein"
    }
  ],
  "container-title": "Workshop Record of SASC 2008: The State of the Art of Stream Ciphers",
  "issued": {
    "date-parts": [
      [
        2008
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
  "URL": "https://cr.yp.to/chacha/chacha-20080128.pdf"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Cryptographic Specification` (canonical URL `https://cr.yp.to/chacha/chacha-20080128.pdf`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Cryptographic Specification; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`application/pdf`, `111295` bytes, SHA-256 `654280755b604667419f24d72047e3729655481d2569694125930070f87187f7`) and full registry metadata snapshot (SHA-256 `6b2dfa08fa13bdf8279c128cde0a45c0489a5b52f4a76d15305f6785f389b8e4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Original ChaCha stream-cipher specification defining the 64-bit block counter plus 64-bit stream ID state layout implemented by Rust's rand-chacha crate (distinct from RFC 8439's 32-bit block counter plus 96-bit IETF nonce); governs exact per-stream block and word ceiling calculations in Gate M2.1. Source-specific methodological boundary: Cryptographic stream-cipher specification defining the 256-bit key, 64-bit block counter, and 64-bit stream/nonce permutation state; governs deterministic counter-based PRNG stream capacity and independence rather than domain stochastic dynamics.
