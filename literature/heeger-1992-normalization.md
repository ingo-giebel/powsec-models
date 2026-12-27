---
title: "Normalization of cell responses in cat striate cortex"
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
reference_key: "heeger-1992-normalization"
---
# Normalization of cell responses in cat striate cortex

This record registers and evaluates *Normalization of cell responses in cat striate cortex* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Heeger, D. J. (1992). *Normalization of cell responses in cat striate cortex*. Visual Neuroscience, *9*(2), 181-197. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1017/S0952523800009640).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "heeger-1992-normalization",
  "type": "article-journal",
  "title": "Normalization of cell responses in cat striate cortex",
  "author": [
    {
      "given": "David J.",
      "family": "Heeger"
    }
  ],
  "container-title": "Visual Neuroscience",
  "volume": "9",
  "issue": "2",
  "page": "181-197",
  "issued": {
    "date-parts": [
      [
        1992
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
  "URL": "https://doi.org/10.1017/S0952523800009640",
  "DOI": "10.1017/S0952523800009640"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1017/S0952523800009640`, OpenAlex `W2170319235`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`699` characters of verbatim OpenAlex abstract text; `2047` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `86/100`: methodological rigor `24/25`, coupled-model relevance `21/25`, citation authority `24/25`, openness and reproducibility `17/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Deterministic Parallel PRNG, Rare-Event Simulation, and Reproducible Systems*), supporting Round 20 Saturating Divisive Settling Law (`powsec-core::coupled_nn_graph`) across **M3, M5**.

Establishes the quantitative half-squared rectification and pooled divisive-feedback model explaining response saturation and contrast invariance in primary visual cortex neurons. Specific anchor note: Anchors the mathematical derivation of `NN1` (`A_1 = 24`) and `NN2` (`A_2 = 6`) saturating divisive pool normalization in Appendix F (`study-105-coupled-settling.pdf`) and its transpose Jacobian operator `G(v)` in the Almeida-Pineda adjoint. Source-specific methodological boundary: Divisive feedback derived for stationary spatial-frequency receptive fields preserves relative channel competition under high-contrast sensory drive, whereas noisy financial predictors carry time-varying sign reversals that competitive gain alone cannot denoise.
