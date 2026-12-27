---
title: "Random synaptic feedback weights support error backpropagation for deep learning"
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
reference_key: "lillicrap-2016-feedback-alignment"
---
# Random synaptic feedback weights support error backpropagation for deep learning

This record registers and evaluates *Random synaptic feedback weights support error backpropagation for deep learning* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lillicrap, T. P., Cownden, D., Tweed, D. B., & Akerman, C. J. (2016). *Random synaptic feedback weights support error backpropagation for deep learning*. Nature Communications, *7*(1), 13276. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1038/ncomms13276).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lillicrap-2016-feedback-alignment",
  "type": "article-journal",
  "title": "Random synaptic feedback weights support error backpropagation for deep learning",
  "author": [
    {
      "given": "Timothy P.",
      "family": "Lillicrap"
    },
    {
      "given": "Daniel",
      "family": "Cownden"
    },
    {
      "given": "Douglas B.",
      "family": "Tweed"
    },
    {
      "given": "Colin J.",
      "family": "Akerman"
    }
  ],
  "container-title": "Nature Communications",
  "volume": "7",
  "issue": "1",
  "page": "13276",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1038/ncomms13276",
  "DOI": "10.1038/ncomms13276"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1038/ncomms13276`, OpenAlex `W2552737632`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1055` characters of verbatim OpenAlex abstract text; `1311` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `23/25`, coupled-model relevance `22/25`, citation authority `24/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Deterministic Parallel PRNG, Rare-Event Simulation, and Reproducible Systems*), supporting Round 20 Local Three-Factor Synaptic Update & Falsification Audit (`powsec-core::coupled_nn_graph`) across **M3, M5**.

Demonstrates that fixed random feedback matrices `B` can transmit output error signals into feedforward hidden layers without symmetric weight transport (`W^T`), nudging forward weights into partial alignment with backpropagation gradients on stationary vision tasks. Specific anchor note: Directly tested and falsified for sparse cyclic financial policies in Round 20, where our Almeida-Pineda equilibrium audit proved that `B e` yields near-zero (`+0.02` to `-0.11`) or negative (`-0.13` to `-0.27`) cosine alignment with true equilibrium gradients. Source-specific methodological boundary: Feedback alignment relies on forward weight matrices adapting across many high-SNR stationary epochs until `W` aligns with `B^T`; under sparse cyclic divisive settling and noisy daily return targets, alignment fails to emerge and motivates retiring `B` in redesign `R3`.
