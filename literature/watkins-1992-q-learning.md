---
title: "Q-learning"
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
reference_key: "watkins-1992-q-learning"
---
# Q-learning

This record registers and evaluates *Q-learning* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Watkins, C. J. C. H., & Dayan, P. (1992). *Q-learning*. Machine Learning, *8*(3-4), 279-292. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1007/BF00992698).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "watkins-1992-q-learning",
  "type": "article-journal",
  "title": "Q-learning",
  "author": [
    {
      "given": "Christopher J. C. H.",
      "family": "Watkins"
    },
    {
      "given": "Peter",
      "family": "Dayan"
    }
  ],
  "container-title": "Machine Learning",
  "volume": "8",
  "issue": "3-4",
  "page": "279-292",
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
  "URL": "https://doi.org/10.1007/BF00992698",
  "DOI": "10.1007/BF00992698"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1007/BF00992698`, OpenAlex `W32403112`). Inspected bibliographic registry record, venue classification, and citation metadata (no verbatim registry abstract returned by Crossref or OpenAlex; `19744` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `25/25`, coupled-model relevance `20/25`, citation authority `25/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Portfolio Execution, and Fire-Sale Impact*), supporting Round 17 Cost-Aware Q Policy (`#fig-atlas-102`) & Round 20 Bellman DP Teacher (`bellman_dp`) across **M3, M5**.

Proves convergence of tabular off-policy temporal-difference action-value iteration `Q(s, a)` to the optimal discounted Bellman action-value function in finite stationary Markov decision processes. Specific anchor note: Provides the Bellman optimality foundation for Round 17's cost-aware Q-learning portfolio policy (`study-102-atlas.pdf`) and Round 20's 21-session discounted Bellman dynamic-programming teacher (`gamma = 0.95`). Source-specific methodological boundary: Bellman temporal-difference bootstrapping relies on stationary Markov transition kernels; when daily asset return drifts shift across macro eras, multi-step value targets amplify estimation noise and induce high-turnover overtrading (`511-743` switches in Round 20 `bellman_dp`).
