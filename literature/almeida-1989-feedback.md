---
title: "Backpropagation in Perceptrons with Feedback"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "almeida-1989-feedback"
---
# Backpropagation in Perceptrons with Feedback

This record registers and evaluates *Backpropagation in Perceptrons with Feedback* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Almeida, L. B. (1989). *Backpropagation in Perceptrons with Feedback*. Neural Computers, 199-208. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1007/978-3-642-83740-1_22).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "almeida-1989-feedback",
  "type": "chapter",
  "title": "Backpropagation in Perceptrons with Feedback",
  "author": [
    {
      "given": "Lu\u00eds B.",
      "family": "Almeida"
    }
  ],
  "container-title": "Neural Computers",
  "publisher": "Springer Berlin Heidelberg",
  "page": "199-208",
  "issued": {
    "date-parts": [
      [
        1989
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
  "URL": "https://doi.org/10.1007/978-3-642-83740-1_22",
  "DOI": "10.1007/978-3-642-83740-1_22"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1007/978-3-642-83740-1_22`, OpenAlex `W2109530912`). Inspected bibliographic registry record, venue classification, and citation metadata (no verbatim registry abstract returned by Crossref or OpenAlex; `72` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `24/25`, coupled-model relevance `23/25`, citation authority `21/25`, openness and reproducibility `16/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Deterministic Parallel PRNG, Rare-Event Simulation, and Reproducible Systems*), supporting Round 20 Coupled Cyclic Dual-Network Engine (`powsec-core::coupled_nn_graph`) across **M2, M3, M5**.

Establishes the linearized transpose-network stability theorem and implicit fixed-point error backpropagation equation `(I - J^T) lambda = W_out^T e` for cyclic neural perceptrons with feedback. Specific anchor note: Governs the zero-transpose scatter-add Almeida-Pineda equilibrium gradient audit implemented in `coupled_nn_graph.rs` across `32` settled test sessions (`16` at `10k/1M` scale), exposing the near-zero or negative cosine alignment of fixed random feedback weights on sparse financial graphs. Source-specific methodological boundary: Local asymptotic stability of the transpose adjoint network holds only when the forward cyclic operator is strictly contractive around a settled fixed point and breaks down near non-Lipschitz gain singularities or limit-cycle oscillations.
