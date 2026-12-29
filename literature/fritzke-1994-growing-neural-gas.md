---
title: "A Growing Neural Gas Network Learns Topologies"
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
reference_key: "fritzke-1994-growing-neural-gas"
---
# A Growing Neural Gas Network Learns Topologies

This record registers and evaluates *A Growing Neural Gas Network Learns Topologies* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fritzke, B. (1994). *A Growing Neural Gas Network Learns Topologies*. Advances in Neural Information Processing Systems, *7*, 625-632. Retrieved December 27, 2026, from [primary source](https://proceedings.neurips.cc/paper_files/paper/1994/hash/d56b9fc4b0f1be8871f5e1c40c0067e7-Abstract.html).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fritzke-1994-growing-neural-gas",
  "type": "paper-conference",
  "title": "A Growing Neural Gas Network Learns Topologies",
  "author": [
    {
      "given": "Bernd",
      "family": "Fritzke"
    }
  ],
  "container-title": "Advances in Neural Information Processing Systems",
  "volume": "7",
  "page": "625-632",
  "issued": {
    "date-parts": [
      [
        1994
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
  "URL": "https://proceedings.neurips.cc/paper_files/paper/1994/hash/d56b9fc4b0f1be8871f5e1c40c0067e7-Abstract.html"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex` (OpenAlex `W2138754805`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1002` characters of verbatim OpenAlex abstract text; `2054` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `88/100`: methodological rigor `23/25`, coupled-model relevance `21/25`, citation authority `24/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Round 19 Self-Organizing Allocation Suite (`GROWING_NEURAL_GAS_POLICY`) and Round 20 Neurogenesis across **M3, M5**.

Introduces incremental competitive Hebbian topology learning that inserts new prototype units near maximum accumulated local error and prunes stale topological edges via an explicit edge-aging schedule. Specific anchor note: Directly governs the `GROWING_NEURAL_GAS_POLICY` architecture tested against its frozen-graph static twin in Round 19 (`study-116-atlas.pdf`) and informs constructive node-birth and synapse-pruning mechanics in Round 20. Source-specific methodological boundary: Online error-driven node insertion assumes a stationary underlying data manifold; on low-SNR financial feature spaces, accumulated error concentrates on transient tail outliers, causing prototype proliferation without timing gains on the known historical period (`p_Holm >= 0.701`).
