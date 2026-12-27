---
title: "Predictors of citation rates and the problem of citation bias: a scoping review"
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
reference_key: "n-2025-predictors-citation-rates"
---
# Predictors of citation rates and the problem of citation bias: a scoping review

This record registers and evaluates *Predictors of citation rates and the problem of citation bias: a scoping review* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Nørgaard, B., Lie, K. E., & Lund, H. (2025). *Predictors of citation rates and the problem of citation bias: a scoping review*. Journal of Clinical Epidemiology. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jclinepi.2025.112057).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "n-2025-predictors-citation-rates",
  "type": "article-journal",
  "title": "Predictors of citation rates and the problem of citation bias: a scoping review",
  "author": [
    {
      "given": "Birgitte",
      "family": "N\u00f8rgaard"
    },
    {
      "given": "Karen E.",
      "family": "Lie"
    },
    {
      "given": "Hans",
      "family": "Lund"
    }
  ],
  "container-title": "Journal of Clinical Epidemiology",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1016/j.jclinepi.2025.112057",
  "DOI": "10.1016/j.jclinepi.2025.112057"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jclinepi.2025.112057`, OpenAlex `W4416416543`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `7` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d69cb66eba73f3032b330afbc06c0e9605480cc42e9951677a29e97d4420dd56`) are staged outside version control under gitignored `literature/downloads/metadata/n-2025-predictors-citation-rates.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
