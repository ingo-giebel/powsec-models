---
title: "A Time Series is Worth 64 Words: Long-term Forecasting with Transformers"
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
reference_key: "nie-2023-time-series-64-words-patchtst"
---
# A Time Series is Worth 64 Words: Long-term Forecasting with Transformers

This record registers and evaluates *A Time Series is Worth 64 Words: Long-term Forecasting with Transformers* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Nie, Y., Nguyen, N. H., Sinthong, P., & Kalagnanam, J. (2023). *A Time Series is Worth 64 Words: Long-term Forecasting with Transformers*. International Conference on Learning Representations. Retrieved December 27, 2026, from [primary source](https://doi.org/10.48550/arxiv.2211.14730).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "nie-2023-time-series-64-words-patchtst",
  "type": "paper-conference",
  "title": "A Time Series is Worth 64 Words: Long-term Forecasting with Transformers",
  "author": [
    {
      "given": "Yuqi",
      "family": "Nie"
    },
    {
      "given": "Nam H.",
      "family": "Nguyen"
    },
    {
      "given": "Phanwadee",
      "family": "Sinthong"
    },
    {
      "given": "Jayant",
      "family": "Kalagnanam"
    }
  ],
  "container-title": "International Conference on Learning Representations",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.48550/arxiv.2211.14730",
  "DOI": "10.48550/arxiv.2211.14730"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex and arXiv` (DOI `10.48550/arxiv.2211.14730`, arXiv `2211.14730`, OpenAlex `W4310416691`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1237` characters of verbatim OpenAlex abstract text; `7567` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live OpenAlex and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `21/25`, citation authority `25/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Rounds 16 & 18 Patch-Based Multi-Horizon Time-Series Encoders (`#fig-atlas-97`, `#fig-atlas-113`..`114`) across **M3, M5**.

Segments univariate channels independently into contiguous multi-step patches (`subseries tokens`) before self-attention, restoring local temporal semantics and quadratically reducing attention complexity for long-horizon forecasting. Specific anchor note: Directly governs Round 16's `Patch-delay network` (`study-97-atlas.pdf`) and informs the channel-independent patch representations benchmarked in Round 18 (`study-113-atlas.pdf`, `study-114-atlas.pdf`). Source-specific methodological boundary: Subseries patching shines on strongly periodic physical benchmarks (electricity load, traffic, weather) where multi-step local shapes recur predictably, whereas on martingale-like daily financial log returns patched encoders fail to beat penalized linear projections on the known historical period.
