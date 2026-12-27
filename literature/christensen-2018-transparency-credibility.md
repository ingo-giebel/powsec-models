---
title: "Transparency, Reproducibility, and the Credibility of Economics Research"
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
reference_key: "christensen-2018-transparency-credibility"
---
# Transparency, Reproducibility, and the Credibility of Economics Research

This record registers and evaluates *Transparency, Reproducibility, and the Credibility of Economics Research* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Christensen, G., & Miguel, E. A. (2018). *Transparency, Reproducibility, and the Credibility of Economics Research*. Journal of Economic Literature. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1257/jel.20171350).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "christensen-2018-transparency-credibility",
  "type": "article-journal",
  "title": "Transparency, Reproducibility, and the Credibility of Economics Research",
  "author": [
    {
      "given": "Garret",
      "family": "Christensen"
    },
    {
      "given": "Edward A.",
      "family": "Miguel"
    }
  ],
  "container-title": "Journal of Economic Literature",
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
  "URL": "https://doi.org/10.1257/jel.20171350",
  "DOI": "10.1257/jel.20171350"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1257/jel.20171350`, OpenAlex `W2561942675`). Inspected abstract and bibliographic scope (823 characters of registry abstract text; `594` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0615c0aa5d1e7319a718bcdca47aa8ebc7011ecf41549917cbc9d91382d79431`) are staged outside version control under gitignored `literature/downloads/metadata/christensen-2018-transparency-credibility.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
