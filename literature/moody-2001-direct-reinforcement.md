---
title: "Learning to trade via direct reinforcement"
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
reference_key: "moody-2001-direct-reinforcement"
---
# Learning to trade via direct reinforcement

This record registers and evaluates *Learning to trade via direct reinforcement* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Moody, J., & Saffell, M. (2001). *Learning to trade via direct reinforcement*. IEEE Transactions on Neural Networks, *12*(4), 875-889. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1109/72.935097).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "moody-2001-direct-reinforcement",
  "type": "article-journal",
  "title": "Learning to trade via direct reinforcement",
  "author": [
    {
      "given": "John",
      "family": "Moody"
    },
    {
      "given": "Matthew",
      "family": "Saffell"
    }
  ],
  "container-title": "IEEE Transactions on Neural Networks",
  "volume": "12",
  "issue": "4",
  "page": "875-889",
  "issued": {
    "date-parts": [
      [
        2001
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
  "URL": "https://doi.org/10.1109/72.935097",
  "DOI": "10.1109/72.935097"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1109/72.935097`, OpenAlex `W2169015875`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1371` characters of verbatim OpenAlex abstract text; `806` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `87/100`: methodological rigor `23/25`, coupled-model relevance `24/25`, citation authority `23/25`, openness and reproducibility `17/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Portfolio Execution, and Fire-Sale Impact*), supporting Rounds 17-20 Direct Stateful Portfolio Policies (`STATEFUL_HYSTERESIS_NET`, `NN2`) across **M3, M5**.

Introduces recurrent direct reinforcement for financial trading, feeding the previous portfolio allocation back into a differentiable policy optimized directly on transaction-cost-adjusted wealth or differential Sharpe utility rather than point return forecasts. Specific anchor note: Forms the direct theoretical precursor to `STATEFUL_HYSTERESIS_NET` (`study-100-atlas.pdf`, cutting annual turnover from `12.4x` to `4.7x`) and to `NN2`'s holding-state inputs and cost-aware switching gate in Rounds 17-20. Source-specific methodological boundary: Direct utility optimization reliably suppresses costly whipsaw turnover, but on macro daily asset allocation (`BTC`/`MSCI`/`BIL`) hysteresis smoothing cannot create directional timing significance on the known historical period when underlying return predictability is weak (`p_Holm >= 0.1535`).
