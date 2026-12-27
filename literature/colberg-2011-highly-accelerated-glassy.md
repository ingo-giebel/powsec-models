---
title: "Highly accelerated simulations of glassy dynamics using GPUs: Caveats on limited floating-point precision"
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
reference_key: "colberg-2011-highly-accelerated-glassy"
---
# Highly accelerated simulations of glassy dynamics using GPUs: Caveats on limited floating-point precision

This record registers and evaluates *Highly accelerated simulations of glassy dynamics using GPUs: Caveats on limited floating-point precision* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Colberg, P. H., & Höfling, F. (2011). *Highly accelerated simulations of glassy dynamics using GPUs: Caveats on limited floating-point precision*. Computer Physics Communications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.cpc.2011.01.009).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "colberg-2011-highly-accelerated-glassy",
  "type": "article-journal",
  "title": "Highly accelerated simulations of glassy dynamics using GPUs: Caveats on limited floating-point precision",
  "author": [
    {
      "given": "Peter H.",
      "family": "Colberg"
    },
    {
      "given": "Felix",
      "family": "H\u00f6fling"
    }
  ],
  "container-title": "Computer Physics Communications",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://doi.org/10.1016/j.cpc.2011.01.009",
  "DOI": "10.1016/j.cpc.2011.01.009"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.cpc.2011.01.009`, arXiv `0912.3824`, OpenAlex `W2030307856`). Inspected registry bibliographic record, venue classification, and citation metadata (`91` recorded citations at verification). A verified local artifact (`application/pdf`, `501893` bytes, SHA-256 `54e96fa9cac15932cc9053db4355f18273cf46e4b711183f09f1f3438c61e5e2`) and full registry metadata snapshot (SHA-256 `cffdd4acdde2a9359cd15a859b51849d611b44a0e14e1c6ad8ce0700efc2a434`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
