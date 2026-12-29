---
title: "Human-level control through deep reinforcement learning"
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
reference_key: "mnih-2015-human-level-control-dqn"
---
# Human-level control through deep reinforcement learning

This record registers and evaluates *Human-level control through deep reinforcement learning* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mnih, V., Kavukcuoglu, K., Silver, D., Rusu, A. A., Veness, J., Bellemare, M. G., Graves, A., Riedmiller, M., Fidjeland, A. K., Ostrovski, G., Petersen, S., Beattie, C., Sadik, A., Antonoglou, I., King, H., Kumaran, D., Wierstra, D., Legg, S., & Hassabis, D. (2015). *Human-level control through deep reinforcement learning*. Nature, *518*(7540), 529-533. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1038/nature14236).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mnih-2015-human-level-control-dqn",
  "type": "article-journal",
  "title": "Human-level control through deep reinforcement learning",
  "author": [
    {
      "given": "Volodymyr",
      "family": "Mnih"
    },
    {
      "given": "Koray",
      "family": "Kavukcuoglu"
    },
    {
      "given": "David",
      "family": "Silver"
    },
    {
      "given": "Andrei A.",
      "family": "Rusu"
    },
    {
      "given": "Joel",
      "family": "Veness"
    },
    {
      "given": "Marc G.",
      "family": "Bellemare"
    },
    {
      "given": "Alex",
      "family": "Graves"
    },
    {
      "given": "Martin",
      "family": "Riedmiller"
    },
    {
      "given": "Andreas K.",
      "family": "Fidjeland"
    },
    {
      "given": "Georg",
      "family": "Ostrovski"
    },
    {
      "given": "Stig",
      "family": "Petersen"
    },
    {
      "given": "Charles",
      "family": "Beattie"
    },
    {
      "given": "Amir",
      "family": "Sadik"
    },
    {
      "given": "Ioannis",
      "family": "Antonoglou"
    },
    {
      "given": "Helen",
      "family": "King"
    },
    {
      "given": "Dharshan",
      "family": "Kumaran"
    },
    {
      "given": "Daan",
      "family": "Wierstra"
    },
    {
      "given": "Shane",
      "family": "Legg"
    },
    {
      "given": "Demis",
      "family": "Hassabis"
    }
  ],
  "container-title": "Nature",
  "volume": "518",
  "issue": "7540",
  "page": "529-533",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.1038/nature14236",
  "DOI": "10.1038/nature14236"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1038/nature14236`, OpenAlex `W2145339207`). Inspected bibliographic registry record, venue classification, and citation metadata (no verbatim registry abstract returned by Crossref or OpenAlex; `42313` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `24/25`, coupled-model relevance `20/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Portfolio Execution, and Fire-Sale Impact*), supporting Round 17 Cost-Aware Deep Q-Network Portfolio Policy (`#fig-atlas-102`) across **M3, M5**.

Stabilizes nonlinear neural Q-learning via experience replay buffers and periodically updated target networks to learn discrete control policies directly from high-dimensional state streams. Specific anchor note: Directly informs the replay- and target-stabilized `Cost-aware Q policy` evaluated on friction-penalized discrete asset switching (`BTC`/`MSCI`/`BIL`) in Round 17 (`study-102-atlas.pdf`). Source-specific methodological boundary: Deep Q-Networks require millions of stationary simulator transitions with deterministic reward rules; on `~2,000` non-stationary historical trading days, replay buffers mixed incompatible macro regimes and failed the timing tests planned before the run on the known 2020–2026 path (`0/9` Round 17 primaries passed).
