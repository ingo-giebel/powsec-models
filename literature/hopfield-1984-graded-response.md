---
title: "Neurons with graded response have collective computational properties like those of two-state neurons"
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
reference_key: "hopfield-1984-graded-response"
---
# Neurons with graded response have collective computational properties like those of two-state neurons

This record registers and evaluates *Neurons with graded response have collective computational properties like those of two-state neurons* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hopfield, J. J. (1984). *Neurons with graded response have collective computational properties like those of two-state neurons*. Proceedings of the National Academy of Sciences, *81*(10), 3088-3092. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1073/pnas.81.10.3088).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hopfield-1984-graded-response",
  "type": "article-journal",
  "title": "Neurons with graded response have collective computational properties like those of two-state neurons",
  "author": [
    {
      "given": "John J.",
      "family": "Hopfield"
    }
  ],
  "container-title": "Proceedings of the National Academy of Sciences",
  "volume": "81",
  "issue": "10",
  "page": "3088-3092",
  "issued": {
    "date-parts": [
      [
        1984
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
  "URL": "https://doi.org/10.1073/pnas.81.10.3088",
  "DOI": "10.1073/pnas.81.10.3088"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1073/pnas.81.10.3088`, OpenAlex `W2112246162`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`971` characters of verbatim OpenAlex abstract text; `7848` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `91/100`: methodological rigor `25/25`, coupled-model relevance `21/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Deterministic Parallel PRNG, Rare-Event Simulation, and Reproducible Systems*), supporting Round 20 Continuous-Valued Leaky Attractor Dynamics (`powsec-core::coupled_nn_graph`) across **M3, M5**.

Extends binary associative attractor networks to continuous-valued neurons with leaky RC state integration and bounded monotone input-output gain functions. Specific anchor note: Directly underpins the leaky continuous-valued pre-activation law `z_i^(k) = (1 - alpha) h_i^(k) + alpha (...)` iterated synchronously to equilibrium in `NN1` and `NN2` (`alpha = 0.7`, `epsilon_stab = 1e-4`). Source-specific methodological boundary: Continuous attractor basins faithfully retrieve stored prototypes under bounded additive noise, but when trained on `1,258` non-stationary financial sessions with `1,824` channels (`p > n`), attractors latch onto structural missingness masks rather than return drivers.
