---
title: "Normalization as a canonical neural computation"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "carandini-2012-normalization"
---
# Normalization as a canonical neural computation

This record registers and evaluates *Normalization as a canonical neural computation* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Carandini, M., & Heeger, D. J. (2012). *Normalization as a canonical neural computation*. Nature Reviews Neuroscience, *13*(1), 51-62. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1038/nrn3136).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "carandini-2012-normalization",
  "type": "article-journal",
  "title": "Normalization as a canonical neural computation",
  "author": [
    {
      "given": "Matteo",
      "family": "Carandini"
    },
    {
      "given": "David J.",
      "family": "Heeger"
    }
  ],
  "container-title": "Nature Reviews Neuroscience",
  "volume": "13",
  "issue": "1",
  "page": "51-62",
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
        27
      ]
    ]
  },
  "URL": "https://doi.org/10.1038/nrn3136",
  "DOI": "10.1038/nrn3136"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1038/nrn3136`, OpenAlex `W1988013646`). Inspected bibliographic registry record, venue classification, and citation metadata (no verbatim registry abstract returned by Crossref or OpenAlex; `2253` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `24/25`, coupled-model relevance `22/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Deterministic Parallel PRNG, Rare-Event Simulation, and Reproducible Systems*), supporting Round 20 Saturating Divisive Gain Control (`powsec-core::coupled_nn_graph`) across **M3, M5**.

Synthesizes divisive normalization—dividing an excitatory neural response by an additive baseline constant plus pooled neighborhood activity—as a canonical gain-stabilizing computation across sensory and decision circuits. Specific anchor note: Supplies the saturating denominator `h_i = u_i / (1 + S / A)` used in Round 20. With the 32-tick cap, every tested variant settles on every test day. Among all four settling variants, including the one without normalization, saturating divisive normalization settles faster, because it needs the fewest ticks. Source-specific methodological boundary: Stabilizing internal population firing rates accelerates fixed-point relaxation across input contrast scales, but gain stabilization alone cannot separate true return premia from non-repeating historical regime artifacts.
