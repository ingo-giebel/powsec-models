---
title: "ChaCha20 and Poly1305 for IETF Protocols"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "nir-2018-chacha20-poly1305-ietf"
---
# ChaCha20 and Poly1305 for IETF Protocols

This record registers and evaluates *ChaCha20 and Poly1305 for IETF Protocols* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Nir, Y., & Langley, A. (2018). *ChaCha20 and Poly1305 for IETF Protocols*. Internet Engineering Task Force (IETF), RFC 8439. Retrieved December 7, 2026, from [primary source](https://doi.org/10.17487/rfc8439).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "nir-2018-chacha20-poly1305-ietf",
  "type": "standard",
  "title": "ChaCha20 and Poly1305 for IETF Protocols",
  "author": [
    {
      "given": "Y.",
      "family": "Nir"
    },
    {
      "given": "A.",
      "family": "Langley"
    }
  ],
  "container-title": "Internet Engineering Task Force (IETF), RFC 8439",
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
  "URL": "https://doi.org/10.17487/rfc8439",
  "DOI": "10.17487/rfc8439"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.17487/rfc8439`, OpenAlex `W2262479410`). Inspected abstract and bibliographic scope (514 characters of registry abstract text; `330` recorded scholarly citations at verification). A verified local artifact (`text/plain`, `88847` bytes, SHA-256 `25bef70fbf7a07ff45c2fe4cb7c6ce954eac687413d8610603268b4e4415324c`) and full registry metadata snapshot (SHA-256 `699b5f0104511187a63341669430e8fcf3f342f63b38881088556bf87c5c3f2e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `91/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Nir & Langley (2018) IETF RFC 8439 normative ChaCha20 cipher block function specification. Source-specific methodological boundary: Normative IETF RFC 8439 variant of ChaCha20 specifying a 32-bit block counter (256 GiB per stream) and 96-bit nonce; contrasts with Bernstein's original 64-bit counter + 64-bit stream layout used by Rust's rand_chacha crate.
