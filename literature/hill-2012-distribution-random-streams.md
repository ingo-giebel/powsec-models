---
title: "Distribution of random streams for simulation practitioners"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "hill-2012-distribution-random-streams"
---
# Distribution of random streams for simulation practitioners

This record registers and evaluates *Distribution of random streams for simulation practitioners* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hill, D. R., Mazel, C., Passerat‐Palmbach, J., & Traoré, M. K. (2012). *Distribution of random streams for simulation practitioners*. Concurrency and Computation Practice and Experience. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/cpe.2942).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hill-2012-distribution-random-streams",
  "type": "article-journal",
  "title": "Distribution of random streams for simulation practitioners",
  "author": [
    {
      "given": "David R.C.",
      "family": "Hill"
    },
    {
      "given": "Claude",
      "family": "Mazel"
    },
    {
      "given": "Jonathan",
      "family": "Passerat\u2010Palmbach"
    },
    {
      "given": "Mamadou Kaba",
      "family": "Traor\u00e9"
    }
  ],
  "container-title": "Concurrency and Computation Practice and Experience",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://doi.org/10.1002/cpe.2942",
  "DOI": "10.1002/cpe.2942"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/cpe.2942`, OpenAlex `W2149116239`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `49` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). Authoritative bibliographic metadata and abstract provenance (SHA-256 `cbfde846c573a8933b27bf791a8165098ac24b9c25daf2b1ffaa5306bb789269`) are staged outside version control under gitignored `literature/downloads/metadata/hill-2012-distribution-random-streams.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
