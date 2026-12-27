---
title: "Monotone operator equilibrium networks"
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
reference_key: "winston-2020-monotone-equilibrium"
---
# Monotone operator equilibrium networks

This record registers and evaluates *Monotone operator equilibrium networks* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Winston, E., & Kolter, J. Z. (2020). *Monotone operator equilibrium networks*. Advances in Neural Information Processing Systems, *33*, 10718-10728. Retrieved December 27, 2026, from [primary source](https://proceedings.neurips.cc/paper_files/paper/2020/hash/798d1c2813cbdf8bcdb388db0e32d496-Abstract.html).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "winston-2020-monotone-equilibrium",
  "type": "paper-conference",
  "title": "Monotone operator equilibrium networks",
  "author": [
    {
      "given": "Ezra",
      "family": "Winston"
    },
    {
      "given": "J. Zico",
      "family": "Kolter"
    }
  ],
  "container-title": "Advances in Neural Information Processing Systems",
  "volume": "33",
  "page": "10718-10728",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://proceedings.neurips.cc/paper_files/paper/2020/hash/798d1c2813cbdf8bcdb388db0e32d496-Abstract.html",
  "DOI": "10.48550/arxiv.2006.08591"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex and arXiv` (DOI `10.48550/arxiv.2006.08591`, arXiv `2006.08591`, OpenAlex `W3035194405`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1368` characters of verbatim OpenAlex abstract text; `192` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live OpenAlex and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `91/100`: methodological rigor `24/25`, coupled-model relevance `22/25`, citation authority `21/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Deterministic Parallel PRNG, Rare-Event Simulation, and Reproducible Systems*), supporting Round 20 Contraction Analysis & Closed-Loop Follow-Up Design (`R1` in Appendix F) across **M3, M5**.

Proves that parameterizing implicit equilibrium layers via strongly monotone operator splitting (`I - W` positive definite) guarantees existence and global uniqueness of the equilibrium state together with certified operator-splitting convergence and well-conditioned adjoints. Specific anchor note: Grounds Round 20's contraction benchmark (`row_l1_contraction`) and directly specifies redesign `R1` for certified closed-loop bidirectional settling (`NN1 <-> NN2`). Source-specific methodological boundary: Certified monotone-operator parameterizations constrain the recurrent weight spectrum, trading raw cyclic expressivity for guaranteed stability, and still require cross-market pretraining (`R2`) to avoid small-sample financial overfitting.
