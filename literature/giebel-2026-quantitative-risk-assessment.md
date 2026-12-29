---
title: "Quantitative Risk Assessment of Bitcoin's Proof-of-Work Security Model"
document_type: "reference-record"
status: "current"
version: "0.1.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "giebel-2026-quantitative-risk-assessment"
---
# Quantitative Risk Assessment of Bitcoin's Proof-of-Work Security Model

This record registers and evaluates *Quantitative Risk Assessment of Bitcoin's Proof-of-Work Security Model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Giebel, I. (2026). *Quantitative Risk Assessment of Bitcoin's Proof-of-Work Security Model*. Zenodo. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5281/zenodo.18675186).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "giebel-2026-quantitative-risk-assessment",
  "type": "report",
  "title": "Quantitative Risk Assessment of Bitcoin's Proof-of-Work Security Model",
  "author": [
    {
      "given": "Ingo",
      "family": "Giebel"
    }
  ],
  "publisher": "Zenodo",
  "genre": "Preprint",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.5281/zenodo.18675186",
  "DOI": "10.5281/zenodo.18675186"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5281/zenodo.18675186`, OpenAlex `W7129361273`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `300612` bytes, SHA-256 `f37a241a39ca0865e8bb697405ff9d81b8465d8d3150651f4b3b1b6e0a7ff00c`) and full registry metadata snapshot (SHA-256 `74652cd3de4cd3537327f3562af44c743a8948c47c9d4ae2b40350d5f26dce16`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Frozen v1.2.0 February 2026 baseline preprint directly scored against v2.0.0 in M3. Source-specific methodological boundary: Frozen February 17, 2026 v1.2.0 ex-ante baseline specification and static stress-grid corpus; relies on decoupled Python sub-models and undated static stress curves that require historical-replay scoring against the coupled v2.0.0 Rust engine in Milestone M3.
