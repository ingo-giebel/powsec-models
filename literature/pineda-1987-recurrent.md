---
title: "Generalization of back-propagation to recurrent neural networks"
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
reference_key: "pineda-1987-recurrent"
---
# Generalization of back-propagation to recurrent neural networks

This record registers and evaluates *Generalization of back-propagation to recurrent neural networks* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pineda, F. J. (1987). *Generalization of back-propagation to recurrent neural networks*. Physical Review Letters, *59*(19), 2229-2232. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1103/PhysRevLett.59.2229).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pineda-1987-recurrent",
  "type": "article-journal",
  "title": "Generalization of back-propagation to recurrent neural networks",
  "author": [
    {
      "given": "Fernando J.",
      "family": "Pineda"
    }
  ],
  "container-title": "Physical Review Letters",
  "volume": "59",
  "issue": "19",
  "page": "2229-2232",
  "issued": {
    "date-parts": [
      [
        1987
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
  "URL": "https://doi.org/10.1103/PhysRevLett.59.2229",
  "DOI": "10.1103/PhysRevLett.59.2229"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1103/PhysRevLett.59.2229`, OpenAlex `W2007431958`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`404` characters of verbatim OpenAlex abstract text; `1096` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `25/25`, coupled-model relevance `23/25`, citation authority `24/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Deterministic Parallel PRNG, Rare-Event Simulation, and Reproducible Systems*), supporting Round 20 Almeida-Pineda Adjoint Solver (`powsec-core::coupled_nn_graph`) & Second-Program Audit (`recalc20.py`) across **M2, M3, M5**.

Derives exact steady-state recurrent backpropagation for continuous cyclic networks by relaxing an associated linear adjoint dynamical system `(I - J^T) lambda = W_out^T e`, avoiding time-unrolled trajectory storage. Specific anchor note: Directly implemented as the scatter-add equilibrium gradient solver in `coupled_nn_graph.rs` and independently verified against dense matrix solves and central finite differences to `<= 2.35e-10` in `recalc20.py`. Source-specific methodological boundary: Steady-state adjoint differentiation requires the forward recurrent dynamics to converge to an isolated hyperbolic fixed point (`rho(J) < 1`); if the forward pass fails to settle or oscillates, the adjoint linear operator becomes singular.
