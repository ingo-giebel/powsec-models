---
title: "Deep Equilibrium Models"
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
reference_key: "bai-2019-deep-equilibrium"
---
# Deep Equilibrium Models

This record registers and evaluates *Deep Equilibrium Models* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bai, S., Kolter, J. Z., & Koltun, V. (2019). *Deep Equilibrium Models*. Advances in Neural Information Processing Systems, *32*, 690-701. Retrieved December 27, 2026, from [primary source](https://proceedings.neurips.cc/paper_files/paper/2019/hash/01386bd6d8e091c2ab4c7c7de644d37b-Abstract.html).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bai-2019-deep-equilibrium",
  "type": "paper-conference",
  "title": "Deep Equilibrium Models",
  "author": [
    {
      "given": "Shaojie",
      "family": "Bai"
    },
    {
      "given": "J. Zico",
      "family": "Kolter"
    },
    {
      "given": "Vladlen",
      "family": "Koltun"
    }
  ],
  "container-title": "Advances in Neural Information Processing Systems",
  "volume": "32",
  "page": "690-701",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://proceedings.neurips.cc/paper_files/paper/2019/hash/01386bd6d8e091c2ab4c7c7de644d37b-Abstract.html",
  "DOI": "10.48550/arxiv.1909.01377"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex and arXiv` (DOI `10.48550/arxiv.1909.01377`, arXiv `1909.01377`, OpenAlex `W2970900903`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1281` characters of verbatim OpenAlex abstract text; `481` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live OpenAlex and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `22/25`, citation authority `23/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Deterministic Parallel PRNG, Rare-Event Simulation, and Reproducible Systems*), supporting Round 20 Coupled Cyclic Dual-Network Engine (`powsec-core::coupled_nn*`) across **M3, M5**.

Formulates infinite-depth implicit sequence models directly as root-finding fixed-point equations differentiated in constant memory via the implicit function theorem without storing intermediate forward unroll states. Specific anchor note: Motivates the constant-memory fixed-point settling architecture of `NN1` and `NN2` in Appendix F and specifies the `R3` follow-up redesign replacing random feedback alignment with exact implicit equilibrium differentiation. Source-specific methodological boundary: Unconstrained implicit equilibrium layers do not guarantee existence or uniqueness of a global fixed point and can suffer Jacobian ill-conditioning or slow solver convergence when driven by non-stationary, heavy-tailed daily return shocks.
